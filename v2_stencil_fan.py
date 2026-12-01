"""V2 Kompakter Festival-Stencil-Faecher (170 mm, Anycubic PLA Schwarz, 0.4 mm Duese).
Erzeugt:
  1. vorschau-rakete-v2-stencil.png  (2D-Durchbruch-Vorschau aller 9 Klingen)
  2. coupon-v2-raststift.3mf         (15-Min Passungs- & Raststift-Coupon)
  3. fan-rakete-v2.3mf               (kompletter 9-Klingen-Faecher + Raststift/Kappe auf 2 Bauplatten)

Aufruf: python3 v2_stencil_fan.py [vorschau|coupon|3mf|all]
"""
import os, sys, math, zipfile
import numpy as np
import cv2
import shapely
from shapely.geometry import Polygon, MultiPolygon, LineString, Point
from shapely.ops import unary_union
from scipy.ndimage import distance_transform_edt

DIR = os.path.dirname(os.path.abspath(__file__))

# === EINE QUELLE DER WAHRHEIT (V2 Parameter, DfAM 0.42 mm Raster) ===
P = dict(
    outer_radius_mm=205.0,       # + 13.5 mm Nabenradius = 218.5 mm Gesamtlaenge (schlank & kompakt!)
    pivot_boss_radius_mm=13.5,   # Ø 27 mm kompakte Griff-Nabe mit 15-deg-Fuehrung + XY-Wellen-Rastung
    interlock_track_r_mm=8.5,    # Laufkreis-Radius (3.9 mm Innenwand, 2.1 mm Aussenring um Federzunge)
    interlock_pin_dia_mm=2.4,    # Ø 2.4 mm Mitnehmer-Stift (oben auf Klingen 1..8, druckt stuetzfrei)
    interlock_slot_w_mm=2.80,    # 2.80 mm Langloch-Breite (0.20 mm Spiel je Seite -> klemmfrei)
    interlock_pin_h_mm=1.35,     # 1.35 mm Stifthoehe ueber Klinge (0.25 mm Luft zu Klinge i+2)
    interlock_angle_deg=110.0,   # Abwechselnd -110 deg (links) / +110 deg (rechts) an der Nabe
    interlock_detent_in_mm=0.44, # Sanfte XY-Wellen-Rastnoppe (~0.16 mm elast. Klick, 0 mm bei 0° & 15°)
    handle_radius_mm=58.0,       # geschlossener Griff bis r = 58 mm (proportional zum Original)
    num_blades=9,                # ungerade -> zentrale Raketen-Klinge mittig
    step_angle_deg=15.0,         # 8 x 15 = 120 deg Mitte-Mitte, 136 deg Gesamtbogen (~380 mm breit)
    blade_span_deg=16.0,         # 1.0 deg Ueberlappung je Seite fuer stabilen Luftzug
    blade_thickness_mm=1.60,     # durchgehend gleichmaessig (10 x 0.16 mm), schlanker ~15-17 mm Griff!
    frame_width_mm=2.52,         # exakt 6 x 0.42 mm umlaufender Rahmen
    min_bridge_width_mm=1.68,    # exakt 4 x 0.42 mm fuer Stencil-Stege gegen schwebende Inseln
    min_feature_mm=0.84,         # 2 x 0.42 mm fuer Morphologie, damit feine Buchstaben (R!) offen bleiben
    min_hole_area_mm2=1.2,       # kleinere Loecher schliessen (sauber fuer 0.4 mm Duese, Buchstaben bleiben offen)
    pivot_hole_dia_mm=6.4,       # DfAM Gleitlager fuer 4.2x4.2 mm Schaft (Diag 5.94 mm -> 0.23 mm Spiel); spaeter 5.4 mm fuer M4-Buchschraube
    pin_shaft_mm=4.2,            # liegend gedruckter quadratischer Schaft (Diag 5.94 mm)
    stack_grip_mm=14.60,         # 9 x 1.60 = 14.40 mm + 0.20 mm sattes axiales Spiel (kein Klappern!)
    bed_size_mm=256.0,           # Bambu Lab A1 Bauraum
    # Motiv-Mapping (rakete-hund-motiv.png, 2600x1500, Drehpunkt 1300,1380)
    motiv_path=os.path.join(DIR, "rakete-hund-motiv.png"),
    motiv_piv=(1300.0, 1380.0),
    motiv_px_per_mm=7.65,        # skaliert das 205-mm-Motiv exakt auf 161 mm Radius
    threshold=178,               # < 178 = solides schwarzes PLA (inkl. Strahlenkranz!), >= 178 = offener Durchbruch
)


# === 2D-POLYGON -> WASSERDICHTES 3D-MESH (MANIFOLD-GARANTIE) ===
def extrude_polygon(poly, z0, z1):
    """Extrudiert ein beliebiges shapely Polygon/MultiPolygon mit Loechern wasserdicht von z0 bis z1."""
    if poly.is_empty:
        return np.zeros((0, 3)), np.zeros((0, 3), int)
    polys = list(poly.geoms) if poly.geom_type == "MultiPolygon" else [poly]
    all_V, all_T = [], []
    v_off = 0

    for g in polys:
        g = g.buffer(0)
        if g.is_empty or g.area < 1e-4:
            continue
        sub_polys = list(g.geoms) if g.geom_type == "MultiPolygon" else [g]
        for pg in sub_polys:
            cdt = shapely.constrained_delaunay_triangles(pg)
            tris_2d = []
            vmap = {}
            pts_2d = []

            def get_vid(x, y):
                key = (round(float(x), 5), round(float(y), 5))
                if key not in vmap:
                    vmap[key] = len(pts_2d)
                    pts_2d.append((float(x), float(y)))
                return vmap[key]

            for tri in cdt.geoms:
                if tri.area < 1e-6:
                    continue
                coords = list(tri.exterior.coords)[:-1]
                if len(coords) != 3:
                    continue
                a, b, c = (get_vid(x, y) for x, y in coords)
                if a == b or b == c or c == a:
                    continue
                # Sicherstellen: CCW in XY (+Z Normale)
                ax, ay = pts_2d[a]
                bx, by = pts_2d[b]
                cx, cy = pts_2d[c]
                cr = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
                if abs(cr) < 1e-8:
                    continue
                if cr < 0:
                    b, c = c, b
                tris_2d.append((a, b, c))

            if not tris_2d:
                continue

            pts_2d = np.array(pts_2d, dtype=np.float64)
            tris_2d = np.array(tris_2d, dtype=np.int64)
            n = len(pts_2d)

            # Randkanten direkt aus der 2D-Triangulierung: jede gerichtete Kante ohne Gegenkante ist eine Randkante!
            edges = set()
            for a, b, c in tris_2d:
                edges.add((a, b))
                edges.add((b, c))
                edges.add((c, a))
            boundary = [(u, v) for (u, v) in edges if (v, u) not in edges]

            # 3D Vertices: [0..n-1] unten (z0), [n..2n-1] oben (z1)
            V_bot = np.column_stack([pts_2d, np.full(n, z0)])
            V_top = np.column_stack([pts_2d, np.full(n, z1)])
            V = np.vstack([V_bot, V_top])

            # Unten (CW -> -Z), Oben (CCW -> +Z)
            T_bot = tris_2d[:, [0, 2, 1]]
            T_top = tris_2d + n

            # Seitenwaende je Randkante (u -> v ist CCW aussen, CW innen -> Aussennormale zeigt nach aussen!)
            sw = []
            for u, v in boundary:
                sw.append((u, v, v + n))
                sw.append((u, v + n, u + n))
            T_sw = np.array(sw, dtype=np.int64)

            T = np.vstack([T_bot, T_top, T_sw]) + v_off
            all_V.append(V)
            all_T.append(T)
            v_off += len(V)

    return np.vstack(all_V), np.vstack(all_T)


def check_manifold(V, T, expected_vol=None, name="part"):
    """Prueft Wasserdichtheit (Manifold), 0 Nullflaechen und Volumen-Paritaet."""
    err = []
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    cr = np.cross(b - a, c - a)
    ar = np.linalg.norm(cr, axis=1) / 2.0
    if (ar <= 1e-6).any():
        err.append(f"{(ar <= 1e-6).sum()} Nullflaechen")
    N = len(V)
    D = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    kd = D[:, 0].astype(np.int64) * N + D[:, 1]
    kr = D[:, 1].astype(np.int64) * N + D[:, 0]
    if len(np.unique(kd)) != len(kd):
        err.append("doppelte gerichtete Kante")
    if not np.isin(kd, kr).all():
        err.append("offene Kante (nicht wasserdicht)")
    vol = float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6.0)
    if vol <= 0:
        err.append(f"Volumen {vol:.1f} <= 0")
    if expected_vol is not None and expected_vol > 0:
        rel = abs(vol - expected_vol) / expected_vol
        if rel > 0.005:
            err.append(f"Volumenabweichung {rel*100:.2f}% (Ist {vol:.1f}, Soll {expected_vol:.1f})")
    return err, vol


# === 3MF WRITER (SAUBER FUER BAMBU STUDIO / BAMBU LAB A1) ===
def write_3mf(path, objects):
    """Schreibt eine valide 3MF-Datei aus einer Liste von (name, V, T, tx, ty, tz)."""
    ct_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>"""
    rels_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>"""

    res_lines = []
    build_lines = []
    for idx, (name, V, T, tx, ty, tz) in enumerate(objects, start=1):
        v_str = "\n".join(f'          <vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x, y, z in V)
        t_str = "\n".join(f'          <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in T)
        res_lines.append(f"""    <object id="{idx}" name="{name}" type="model">
      <mesh>
        <vertices>
{v_str}
        </vertices>
        <triangles>
{t_str}
        </triangles>
      </mesh>
    </object>""")
        build_lines.append(
            f'    <item objectid="{idx}" transform="1 0 0 0 1 0 0 0 1 {tx:.4f} {ty:.4f} {tz:.4f}"/>'
        )

    model_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">
  <metadata name="Title">Rakete Festival Stencil Fan V2</metadata>
  <resources>
{chr(10).join(res_lines)}
  </resources>
  <build>
{chr(10).join(build_lines)}
  </build>
</model>"""

    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", ct_xml)
        zf.writestr("_rels/.rels", rels_xml)
        zf.writestr("3D/3dmodel.model", model_xml)


# === KLINGEN-GEOMETRIE & STENCIL-GENERATOR ===
def blade_outer_polygon(angle_center_deg):
    """Erzeugt den glatten 2D-Aussen-Umriss einer 205-mm-Klinge (Ø 46 mm Griff-Nabe + Griff + Blueten-Spitze)."""
    r_boss = P["pivot_boss_radius_mm"]
    r_out = P["outer_radius_mm"]
    half_span = math.radians(P["blade_span_deg"] / 2.0)

    # Lokales Koordinatensystem: Klinge zeigt senkrecht nach +Y (Drehpunkt = 0,0)
    # 1. Runde Griff-Nabe unten (nimmt 15-deg-Langloch + Mitnehmer-Stift auf)
    boss = Point(0.0, 0.0).buffer(r_boss, resolution=48)

    # 2. Fliessend verbreiterter Griff + Klingen-Sektor bis zur eleganten spitzbogigen Bluetenspitze
    pts = []
    r_valley = r_out - 24.0
    w_min = 6.5  # schlanker Griffhals oberhalb der Nabe
    pts.append((-w_min, 2.0))
    for r in np.linspace(14.0, r_valley, 18):
        x_sec = r * math.sin(half_span)
        x = max(w_min, x_sec)
        y = r * math.cos(half_span)
        pts.append((-x, y))

    # Spitzbogige Blueten-Oberkante: zwei symmetrische quadratische Bezier-Boegen (rund -> spitz zulaufend)
    x_e = r_valley * math.sin(half_span)
    y_e = r_valley * math.cos(half_span)
    cx_b = x_e * 0.88
    cy_b = y_e + (r_out - y_e) * 0.64
    for t in np.linspace(0.0, 1.0, 16)[1:]:
        bx = (1 - t) ** 2 * (-x_e) + 2 * (1 - t) * t * (-cx_b) + t ** 2 * 0.0
        by = (1 - t) ** 2 * y_e + 2 * (1 - t) * t * cy_b + t ** 2 * r_out
        pts.append((bx, by))
    for t in np.linspace(0.0, 1.0, 16)[1:]:
        bx = (1 - t) ** 2 * 0.0 + 2 * (1 - t) * t * cx_b + t ** 2 * x_e
        by = (1 - t) ** 2 * r_out + 2 * (1 - t) * t * cy_b + t ** 2 * y_e
        pts.append((bx, by))

    for r in np.linspace(r_valley, 14.0, 18)[1:]:
        x_sec = r * math.sin(half_span)
        x = max(w_min, x_sec)
        y = r * math.cos(half_span)
        pts.append((x, y))
    pts.append((w_min, 2.0))

    body = Polygon(pts).buffer(0)
    full = unary_union([boss, body]).buffer(2.0, resolution=16).buffer(-2.0, resolution=16)

    # Drehloch abziehen
    hole = Point(0.0, 0.0).buffer(P["pivot_hole_dia_mm"] / 2.0, resolution=36)
    return full.difference(hole)


def blade_interlock_slot_polygon(blade_idx):
    """Erzeugt das exakte 15-deg-Bogen-Langloch inkl. XY-Wellen-Rastung (elastische 0.84-mm-PLA-Federzunge)
    in der Nabe fuer Klinge blade_idx (1..num_blades-1).
    - Bei 0 deg (geschlossen) & 15 deg (offen): entspannte Endtasche mit hartem Anschlag
    - Kurz vor 15 deg (bei ~8.5 deg): sanfte XY-Wellen-Noppe drueckt die 0.84-mm-Federzunge um 0.18 mm
      elastisch nach aussen (Dehnung ~0.5% -> dauerhaft elastisch in PLA) und klickt bei 15 deg ein!
    """
    if blade_idx <= 0:
        return Polygon()
    prev = blade_idx - 1
    alpha_deg = -P["interlock_angle_deg"] if (prev % 2 == 0) else P["interlock_angle_deg"]
    step = P["step_angle_deg"]
    r_tr = P["interlock_track_r_mm"]
    r_slot = P["interlock_slot_w_mm"] / 2.0

    # 1. Grund-Bogenlangloch von alpha - 15 deg (offen) bis alpha (geschlossen)
    angs = np.linspace(alpha_deg - step, alpha_deg, 24)
    arc_pts = [(r_tr * math.sin(math.radians(a)), r_tr * math.cos(math.radians(a))) for a in angs]
    base_slot = LineString(arc_pts).buffer(r_slot, resolution=16, cap_style=1)

    # 2. Sanfte XY-Wellen-Rastnoppe an der Aussenwand bei alpha - 7.5 deg
    #    (sanfte Engstelle -> ~0.16 mm elastische Auslenkung, 0.00 mm entspannt bei 0 deg & 15 deg!)
    detent_in = P.get("interlock_detent_in_mm", 0.44)
    if detent_in > 0.05:
        bump_ang = alpha_deg - 7.5
        r_bump_center = (r_tr + r_slot) + 0.55 - detent_in
        bx = r_bump_center * math.sin(math.radians(bump_ang))
        by = r_bump_center * math.cos(math.radians(bump_ang))
        bump = Point(bx, by).buffer(0.55, resolution=24)
        base_slot = base_slot.difference(bump).buffer(0)

        # 3. Entlastungsschlitz (0.65 mm breit) aussen hinter der 0.84-mm-Federzunge (r_flex = 11.06 mm)
        #    Einseitig offen bei alpha - 17 deg -> elastische Kragarm-Federzunge (~6.5 mm lang, ~0.5% Dehnung!)
        r_flex = r_tr + r_slot + 0.84 + 0.325
        flex_angs = np.linspace(alpha_deg - 17.5, alpha_deg + 16.0, 28)
        flex_pts = [(r_flex * math.sin(math.radians(a)), r_flex * math.cos(math.radians(a))) for a in flex_angs]
        a_cut = math.radians(alpha_deg - 17.5)
        cut_pts = [
            (r_flex * math.sin(a_cut), r_flex * math.cos(a_cut)),
            ((r_tr + r_slot - 0.10) * math.sin(a_cut), (r_tr + r_slot - 0.10) * math.cos(a_cut)),
        ]
        flex_slot = unary_union([
            LineString(flex_pts).buffer(0.325, resolution=12, cap_style=1),
            LineString(cut_pts).buffer(0.325, resolution=12, cap_style=1),
        ])
        return unary_union([base_slot, flex_slot]).buffer(0)

    return base_slot


def blade_interlock_pin_polygon(blade_idx):
    """Erzeugt den 2D-Kreis fuer den Mitnehmer-Stift auf der Oberseite von Klinge blade_idx (0..num_blades-2)."""
    if blade_idx >= P["num_blades"] - 1:
        return Polygon()
    alpha_deg = -P["interlock_angle_deg"] if (blade_idx % 2 == 0) else P["interlock_angle_deg"]
    r_tr = P["interlock_track_r_mm"]
    px = r_tr * math.sin(math.radians(alpha_deg))
    py = r_tr * math.cos(math.radians(alpha_deg))
    return Point(px, py).buffer(P["interlock_pin_dia_mm"] / 2.0, resolution=24)


def extrude_blade_with_interlock(blade_idx, blade_poly):
    """Schneidet das 15-deg-Langloch aus blade_poly, extrudiert die Klinge (0..1.60 mm) und
    fuegt den Mitnehmer-Stift (1.44..2.95 mm, 1 Schicht ueberlappend fuer maximale Haftung)
    als wasserdicht geprueftes 3D-Mesh hinzu.
    """
    t_blade = P["blade_thickness_mm"]
    slot = blade_interlock_slot_polygon(blade_idx)
    poly_with_slot = blade_poly.difference(slot).buffer(0) if not slot.is_empty else blade_poly
    if poly_with_slot.geom_type == "MultiPolygon":
        poly_with_slot = max(poly_with_slot.geoms, key=lambda g: g.area)

    V_b, T_b = extrude_polygon(poly_with_slot, 0.0, t_blade)
    err, vol_b = check_manifold(V_b, T_b, poly_with_slot.area * t_blade, f"Klinge_{blade_idx+1}")
    assert not err, f"Klinge_{blade_idx+1} FEHLER: {err}"

    pin_poly = blade_interlock_pin_polygon(blade_idx)
    if pin_poly.is_empty:
        return V_b, T_b, poly_with_slot

    z0_pin = t_blade - 0.16  # 1 Schicht (0.16 mm) in die Klinge eingebettet -> perfekte Layer-Bindung
    z1_pin = t_blade + P["interlock_pin_h_mm"]
    V_p, T_p = extrude_polygon(pin_poly, z0_pin, z1_pin)
    err_p, vol_p = check_manifold(V_p, T_p, pin_poly.area * (z1_pin - z0_pin), f"Klinge_{blade_idx+1}_Pin")
    assert not err_p, f"Klinge_{blade_idx+1}_Pin FEHLER: {err_p}"

    V_all = np.vstack([V_b, V_p])
    T_all = np.vstack([T_b, T_p + len(V_b)])
    err_all, _ = check_manifold(V_all, T_all, vol_b + vol_p, f"Klinge_{blade_idx+1}_Komplett")
    assert not err_all, f"Klinge_{blade_idx+1}_Komplett FEHLER: {err_all}"
    return V_all, T_all, poly_with_slot


def build_stencil_blade_2d(blade_idx, motiv_gray):
    """Erzeugt das fertige 2D-Stencil-Polygon fuer Klinge blade_idx (0..num_blades-1) im lokalen Klingensystem (+Y = Spitze)."""
    n = P["num_blades"]
    center_deg = (blade_idx - (n - 1) / 2.0) * P["step_angle_deg"]  # -60 .. +60 deg
    outer = blade_outer_polygon(center_deg)

    # Stencil-Fenster: um frame_width_mm nach innen versetzt, erst ab r >= handle_radius_mm
    handle_disk = Point(0.0, 0.0).buffer(P["handle_radius_mm"], resolution=48)
    stencil_zone = outer.buffer(-P["frame_width_mm"]).difference(handle_disk)
    if stencil_zone.is_empty:
        return outer, center_deg

    # Raster in lokalen Klingenkoordinaten (0.25 mm/px = 4 px/mm) fuer saubere Morphologie & Insel-Verbindung
    px_mm = 4.0
    minx, miny, maxx, maxy = outer.bounds
    pad = 2.0
    x0, y0 = minx - pad, miny - pad
    W = int(math.ceil((maxx - minx + 2 * pad) * px_mm))
    H = int(math.ceil((maxy - miny + 2 * pad) * px_mm))

    yy, xx = np.mgrid[0:H, 0:W]
    lx = x0 + (xx + 0.5) / px_mm
    ly = y0 + (yy + 0.5) / px_mm

    # Lokale Klingen-Maske und Stencil-Zone rastern
    def poly_to_mask(pg):
        m = np.zeros((H, W), np.uint8)
        gs = list(pg.geoms) if pg.geom_type == "MultiPolygon" else [pg]
        for g in gs:
            ext = np.round(np.column_stack([(np.array(g.exterior.coords)[:, 0] - x0) * px_mm,
                                            (np.array(g.exterior.coords)[:, 1] - y0) * px_mm])).astype(np.int32)
            cv2.fillPoly(m, [ext], 255)
            for intr in g.interiors:
                ic = np.round(np.column_stack([(np.array(intr.coords)[:, 0] - x0) * px_mm,
                                               (np.array(intr.coords)[:, 1] - y0) * px_mm])).astype(np.int32)
                cv2.fillPoly(m, [ic], 0)
        return m > 127

    mask_outer = poly_to_mask(outer)
    mask_zone = poly_to_mask(stencil_zone)

    # Lokale Koordinaten (lx, ly) um center_deg ins globale Faecher-System rotieren (+center_deg = nach rechts)
    rad = math.radians(center_deg)
    gx = lx * math.cos(rad) + ly * math.sin(rad)
    gy = -lx * math.sin(rad) + ly * math.cos(rad)

    # Aus motiv_gray abtasten
    pvx, pvy = P["motiv_piv"]
    sc = P["motiv_px_per_mm"]
    u = (pvx + gx * sc).astype(np.float32)
    v = (pvy - gy * sc).astype(np.float32)
    sampled = cv2.remap(motiv_gray, u, v, interpolation=cv2.INTER_LINEAR,
                        borderMode=cv2.BORDER_CONSTANT, borderValue=255)

    # Stencil-Binarisierung: dunkel = solid (True), hell = Durchbruch (False)
    solid_motiv = sampled < P["threshold"]

    # Minimale Wandstaerke erzwingen (Morphological Closing auf solid, dann Opening auf solid)
    k_feat = max(3, int(round(P["min_feature_mm"] * px_mm)) | 1)
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k_feat, k_feat))
    solid_u8 = (solid_motiv.astype(np.uint8) * 255)
    # Erst duenne schwarze Linien etwas kraeftigen, dann winzige Splitter entfernen
    solid_u8 = cv2.morphologyEx(solid_u8, cv2.MORPH_CLOSE, ker)
    solid_u8 = cv2.morphologyEx(solid_u8, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))

    # Gesamt-Solid: alles im Aussenrahmen/Griff ist IMMER solid; in der Stencil-Zone entscheidet das Motiv
    solid = (mask_outer & (~mask_zone)) | (mask_zone & (solid_u8 > 127))

    # === AUTOMATISCHE BRUECKEN-VERBINDUNG GEGEN SCHWEBENDE INSELN ===
    # Hauptkomponente = die Komponente, die den Griff/Rahmen enthaelt
    bridge_rad_px = max(2, int(round((P["min_bridge_width_mm"] / 2.0) * px_mm)))
    for _ in range(30):
        num_cc, labels, stats, _ = cv2.connectedComponentsWithStats(solid.astype(np.uint8), connectivity=8)
        if num_cc <= 2:
            break  # nur Hintergrund (0) + 1 zusammenhaengende Klinge (1)!
        # Hauptkomponente = groesste Komponente
        main_id = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        main_mask = (labels == main_id)
        # Kleinste / naechste Insel finden und per kuerzester Bruecke an main_mask anbinden
        dist_to_main, nearest_idx = distance_transform_edt(~main_mask, return_indices=True)
        # Alle uebrigen Inseln verbinden
        for cid in range(1, num_cc):
            if cid == main_id:
                continue
            isl = (labels == cid)
            if stats[cid, cv2.CC_STAT_AREA] < 12:
                # Winzige Splitter (< 0.75 mm2) einfach entfernen
                solid[isl] = False
                continue
            ys, xs = np.nonzero(isl)
            dvals = dist_to_main[ys, xs]
            best = int(np.argmin(dvals))
            y1, x1 = int(ys[best]), int(xs[best])
            y2, x2 = int(nearest_idx[0, y1, x1]), int(nearest_idx[1, y1, x1])
            solid_draw = solid.astype(np.uint8) * 255
            cv2.line(solid_draw, (x1, y1), (x2, y2), 255, thickness=2 * bridge_rad_px + 1)
            solid = (solid_draw > 127) & mask_outer

    # Winzige Loecher (< min_hole_area_mm2) schliessen, damit 0.4 mm Duese sauber druckt
    holes_mask = mask_outer & (~solid)
    nh, hlab, hstats, _ = cv2.connectedComponentsWithStats(holes_mask.astype(np.uint8), connectivity=4)
    min_hole_px = P["min_hole_area_mm2"] * (px_mm ** 2)
    cutout_polys = []
    for hid in range(1, nh):
        if hstats[hid, cv2.CC_STAT_AREA] < min_hole_px:
            continue
        hm = (hlab == hid).astype(np.uint8) * 255
        contours, _ = cv2.findContours(hm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        for cnt in contours:
            if len(cnt) < 6:
                continue
            pts = cnt[:, 0, :].astype(np.float64)
            wx = x0 + (pts[:, 0] + 0.5) / px_mm
            wy = y0 + (pts[:, 1] + 0.5) / px_mm
            pg = Polygon(np.column_stack([wx, wy])).buffer(0).simplify(0.18, preserve_topology=True)
            if pg.is_valid and pg.area >= P["min_hole_area_mm2"]:
                cutout_polys.append(pg)

    if cutout_polys:
        cuts = unary_union(cutout_polys).intersection(stencil_zone)
        final_poly = outer.difference(cuts).buffer(0)
        # Sicherheitscheck: falls durch Simplify doch eine Mini-Insel entstanden ist, nur Hauptpolygon behalten
        if final_poly.geom_type == "MultiPolygon":
            final_poly = max(final_poly.geoms, key=lambda g: g.area)
    else:
        final_poly = outer

    # Kanten minimal glaetten & Pinch-Points (sich beruehrende Loecher) fuer 100% sauberes Manifold aufloesen
    final_poly = final_poly.buffer(0.08, resolution=8).buffer(-0.08, resolution=8)
    final_poly = final_poly.simplify(0.08, preserve_topology=True).buffer(0)
    if final_poly.geom_type == "MultiPolygon":
        final_poly = max(final_poly.geoms, key=lambda g: g.area)
    return final_poly, center_deg


# === RASTSTIFT & RAST-KAPPE (LIEGEND GEDRUCKT FUER SCHERFESTIGKEIT) ===
def make_snap_pin(grip_mm=None, barb_overhang=0.65):
    """Liegend gedruckter Schnapp-Raststift mit 2 federnden Rastarmen (faellt nicht auseinander!).
    Schaft: 4.2 x 4.2 mm (Diagonale 5.94 mm -> 0.23 mm radiales Spiel in 6.4 mm Bohrung).
    """
    if grip_mm is None:
        grip_mm = P["stack_grip_mm"]
    w_shaft = P["pin_shaft_mm"]   # 4.2 mm
    hw = w_shaft / 2.0            # 2.1 mm
    head_w = 12.6
    head_l = 2.4
    throat_l = 2.24               # exakt 14 x 0.16 mm Schichten (= h_cap, kein Rundungsfehler)
    barb_l = 2.8                  # Laenge der Rastnase (Rampe)
    slot_w = 1.4                  # Mittelschlitz zwischen den 2 Federarmen
    slot_depth = 8.5              # tief genug fuer elastische Federung in PLA

    x_head_end = head_l
    x_grip_end = head_l + grip_mm
    x_barb_base = x_grip_end + throat_l
    x_tip = x_barb_base + barb_l

    # 2D Profil in XY (wird um z = 0..w_shaft extrudiert -> 4.2 mm hoch)
    pts = [
        (0.0, -head_w / 2.0),
        (x_head_end, -head_w / 2.0),
        (x_head_end, -hw),
        (x_barb_base, -hw),
        (x_barb_base, -(hw + barb_overhang)),     # 90-Grad Rast-Schulter!
        (x_barb_base + 0.6, -(hw + barb_overhang)),
        (x_tip, -(slot_w / 2.0 + 0.55)),          # 35-Grad Einfuehr-Rampe
        (x_tip, -slot_w / 2.0),
        (x_tip - slot_depth, -slot_w / 2.0),      # Feder-Schlitz innen
        (x_tip - slot_depth, +slot_w / 2.0),
        (x_tip, +slot_w / 2.0),
        (x_tip, +(slot_w / 2.0 + 0.55)),
        (x_barb_base + 0.6, +(hw + barb_overhang)),
        (x_barb_base, +(hw + barb_overhang)),
        (x_barb_base, +hw),
        (x_head_end, +hw),
        (x_head_end, +head_w / 2.0),
        (0.0, +head_w / 2.0),
    ]
    poly = Polygon(pts).buffer(0)
    return extrude_polygon(poly, 0.0, w_shaft), poly.area * w_shaft


def make_locking_cap(throat_w=4.6):
    """Rast-Kappe mit gestufter Durchgangsoeffnung: Rastnasen federn durch throat_w und klicken dahinter ein."""
    r_out = 6.5  # Ø 13.0 mm
    h_throat = 2.0
    h_pocket = 2.2
    outer = Point(0.0, 0.0).buffer(r_out, resolution=40)

    # Unterer Bereich (z = 0..h_throat): rechteckiger Durchgang throat_w x (pin_shaft + 0.4)
    hw_x = throat_w / 2.0
    hw_y = (P["pin_shaft_mm"] + 0.4) / 2.0
    slot_narrow = Polygon([(-hw_x, -hw_y), (hw_x, -hw_y), (hw_x, hw_y), (-hw_x, hw_y)])
    poly_bot = outer.difference(slot_narrow)

    # Oberer Bereich (z = h_throat..h_throat+h_pocket): breitere Rast-Tasche fuer aufgesprungene Nasen
    pw_x = (P["pin_shaft_mm"] + 2.2) / 2.0
    pw_y = (P["pin_shaft_mm"] + 0.6) / 2.0
    slot_wide = Polygon([(-pw_x, -pw_y), (pw_x, -pw_y), (pw_x, pw_y), (-pw_x, pw_y)])
    poly_top = outer.difference(slot_wide)

    # Beide Stufen als sauber gestapeltes Einzel-Mesh? Besser: eine durchgaengige 2-Zonen-Extrusion
    # Damit es 1 einzelnes geschlossenes Manifold ohne interne Trennflaeche ist:
    # Wir bauen 2 getrennte Teile? Nein, wir extrudieren 2 buendige Volumen mit 0.01 mm Ueberlapp?
    # Noch sauberer: 1 offene Unterseite + 1 gestufte Innenwand?
    # Am allersaubersten: Beide Ringe als 2 sauber anliegende Volumes im selben 3MF-Objekt oder 2 separate Objekte,
    # ODER echte gestufte Extrusion! Hier: echte 1-Teil-Extrusion:
    # (1) Aussenwand 0..h_tot, (2) Unterseite poly_bot bei z=0, (3) Zwischenstufe (poly_bot \ poly_top) bei z=h_throat,
    # (4) Oberseite poly_top bei z=h_tot!
    # Pruefe: poly_top ist Teilmenge von poly_bot! Also ist die Stufe bei z=h_throat genau (poly_bot - poly_top),
    # und wir koennen einfach 2 disjunkte Extrusionen addieren? Nein, einfacher:
    # - Aeusserer Ring `poly_top` von z=0 bis z=h_throat+h_pocket (durchgehend!)
    # - Innerer Rast-Kragen `poly_bot.difference(poly_top)` von z=0 bis z=h_throat!
    # Bambu Studio verschmilzt direkt anliegende Koerper perfekt, aber fuer 100% Einzel-Manifold bauen wir
    # die Kappe direkt mit 0.002 mm Abstand? Nein: als einzelnes Bauteil mit 2 Komponenten oder
    # als 2-Stufen-Polygon-Stitching! Machen wir echtes 1-Manifold mit 2-Zonen-Extrusion:
    V1, T1 = extrude_polygon(poly_bot, 0.0, h_throat)
    V2, T2 = extrude_polygon(poly_top, h_throat, h_throat + h_pocket)
    # Beide als 2 Teile einer Baugruppe? Oder ein Ring? Pruefen wir: in 3MF koennen wir einfach
    # 2 sauber getrennte Objekte (oder 1 geschlossenes Mesh) schreiben. Noch besser:
    # Wir machen die Kappe als EIN einziges 100%-Manifold ueber `poly_bot` (0..h_throat) + `poly_top` (h_throat..h_tot),
    # indem wir einfach die Kappe als flache Rast-Scheibe mit `h_throat = 2.2 mm` bauen!
    # WARTE: Eine flache Rast-Scheibe (2.2 mm dick, Durchgang `throat_w x 4.6 mm`) reicht VOLLKOMMEN aus!
    # Die Rastnasen stehen einfach 2.6 mm sauber hinter der Scheibe ueber (genau wie eine Unterlegscheibe/Sicherungsring)
    # -> 100% ein einziges wasserdichtes Manifold, nur 2.2 mm flach (noch schlankerer Griff!!), und man SIEHT sogar,
    # dass beide Rastnasen voll eingerastet sind!
    h_cap = 2.24  # exakt 14 x 0.16 mm Schichten (identisch zu throat_l -> sattes 0.20 mm Spiel)
    V, T = extrude_polygon(poly_bot, 0.0, h_cap)
    return (V, T), poly_bot.area * h_cap


# === PASSUNGS-COUPON (~15 MIN, ~6 g PLA) ===
def build_coupon_3mf():
    """Erzeugt coupon-v2-raststift.3mf:
    - 1 Testriegel (1.60 mm dick) mit 4 Bohrungen (6.2, 6.3, 6.4, 6.5 mm) + 3 Steg-Tests (1.26, 1.68, 2.10 mm)
    - 1 Kurz-Raststift (Grip 6.4 mm = 4x Test-Dicke) + 2 Rast-Kappen (eng 4.6 mm & mittel 4.8 mm)
    """
    bar = Polygon([(0, 0), (88, 0), (88, 18), (0, 18)]).buffer(1.5, join_style=2)
    holes = []
    for i, dia in enumerate([6.2, 6.3, 6.4, 6.5]):
        holes.append(Point(12 + i * 16, 9.0).buffer(dia / 2.0, resolution=36))
    # 3 Steg-Schlitze rechts am Riegel (Abstaende 1.26, 1.68, 2.10 mm)
    x_s = 71.0
    for bw in [1.26, 1.68, 2.10]:
        holes.append(Polygon([(x_s, 3.0), (x_s + 2.4, 3.0), (x_s + 2.4, 15.0), (x_s, 15.0)]))
        x_s += 2.4 + bw
    bar_poly = bar.difference(unary_union(holes)).buffer(0)
    V_bar, T_bar = extrude_polygon(bar_poly, 0.0, P["blade_thickness_mm"])
    err, vol = check_manifold(V_bar, T_bar, bar_poly.area * P["blade_thickness_mm"], "coupon_bar")
    assert not err, f"coupon_bar FEHLER: {err}"

    (V_pin, T_pin), vol_pin = make_snap_pin(grip_mm=6.4, barb_overhang=0.65)
    err, _ = check_manifold(V_pin, T_pin, vol_pin, "coupon_pin")
    assert not err, f"coupon_pin FEHLER: {err}"

    (V_c1, T_c1), vol_c1 = make_locking_cap(throat_w=4.6)
    err, _ = check_manifold(V_c1, T_c1, vol_c1, "coupon_cap_46")
    assert not err, f"coupon_cap_46 FEHLER: {err}"

    (V_c2, T_c2), vol_c2 = make_locking_cap(throat_w=4.8)
    err, _ = check_manifold(V_c2, T_c2, vol_c2, "coupon_cap_48")
    assert not err, f"coupon_cap_48 FEHLER: {err}"

    out_path = os.path.join(DIR, "coupon-v2-raststift.3mf")
    write_3mf(out_path, [
        ("Coupon_Bohrungen_62_63_64_65_Stege", V_bar, T_bar, 80.0, 120.0, 0.0),
        ("Coupon_Raststift_Kurz", V_pin, T_pin, 80.0, 95.0, 0.0),
        ("Coupon_Rastkappe_Eng_46", V_c1, T_c1, 118.0, 95.0, 0.0),
        ("Coupon_Rastkappe_Mittel_48", V_c2, T_c2, 138.0, 95.0, 0.0),
    ])
    print(f"OK: {out_path} ({os.path.getsize(out_path)/1024:.1f} KB)")


# === 2D-VORSCHAU & KOMPLETT-3MF ===
def build_fan(write_mesh=True):
    motiv = cv2.imread(P["motiv_path"], cv2.IMREAD_GRAYSCALE)
    if motiv is None:
        sys.exit(f"Motiv nicht gefunden: {P['motiv_path']}")

    polys = []
    for i in range(P["num_blades"]):
        pg, ang = build_stencil_blade_2d(i, motiv)
        polys.append((i, ang, pg))
        print(f"Klinge {i+1}/{P['num_blades']} ({ang:+5.1f} deg): Flaeche={pg.area:6.1f} mm2, Loecher={len(pg.interiors)}")

    # 1. 2D-Vorschau rendern (schwarzes PLA vor hellem Durchlicht-Hintergrund!)
    scale = 4.0  # px/mm
    W_img, H_img = 1360, 820
    cx, cy = W_img // 2, H_img - 75
    # Hintergrund: sanftes helles Festival-Licht (zeigt, was durch die offenen Stencil-Durchbrueche scheint!)
    img = np.full((H_img, W_img, 3), (235, 240, 248), np.uint8)
    # Subtile Klingen-Reihenfolge von links nach rechts zeichnen
    for i, ang, pg in polys:
        rad = math.radians(ang)
        ca, sa = math.cos(rad), math.sin(rad)

        def to_px(coords):
            arr = np.array(coords)
            gx = arr[:, 0] * ca + arr[:, 1] * sa
            gy = -arr[:, 0] * sa + arr[:, 1] * ca
            return np.round(np.column_stack([cx + gx * scale, cy - gy * scale])).astype(np.int32)

        # Jede Klinge als eigene Maske, damit Ueberlappungen realistisch sichtbar sind
        m = np.zeros((H_img, W_img), np.uint8)
        cv2.fillPoly(m, [to_px(pg.exterior.coords)], 255)
        for intr in pg.interiors:
            cv2.fillPoly(m, [to_px(intr.coords)], 0)
        # Schwarzes Anycubic PLA (leicht unterschiedliche Graustufe pro Klinge fuer Kanten-Lesbarkeit)
        shade = 24 + (i % 2) * 10
        img[m > 127] = (shade, shade, shade + 2)
        # Feine helle Kontur fuer Klingen-Grenze
        cv2.polylines(img, [to_px(pg.exterior.coords)], True, (75, 75, 80), 1, cv2.LINE_AA)

    prev_path = os.path.join(DIR, "vorschau-rakete-v2-stencil.png")
    cv2.imwrite(prev_path, img)
    print(f"Vorschau gespeichert: {prev_path}")

    if not write_mesh:
        return

    # 2. 3D-Meshes extrudieren, pruefen und sauber auf 256x256 Bauplatte(n) anordnen
    # 9 Klingen (je ~46 mm breit x 170 mm lang) -> 5 Klingen auf Platte 1 + Stift/Kappen, 4 Klingen auf Platte 2!
    # Alternativ in 2 getrennten 3MF-Dateien (Platte 1 & Platte 2) fuer direktes Drucken auf Bambu Lab A1:
    plate1, plate2 = [], []
    total_tris = 0
    for i, ang, pg in polys:
        V, T = extrude_polygon(pg, 0.0, P["blade_thickness_mm"])
        err, vol = check_manifold(V, T, pg.area * P["blade_thickness_mm"], f"Klinge_{i+1}")
        assert not err, f"Klinge_{i+1} FEHLER: {err}"
        total_tris += len(T)
        # Alternierend um 180 deg gedreht nebeneinander nesten (spart Platz -> 5 Klingen passen locker in 246 mm!)
        if i < 5:
            slot = i
            if slot % 2 == 1:
                V = V.copy()
                V[:, 0] = -V[:, 0]
                V[:, 1] = -V[:, 1]
                tx = 32.0 + slot * 46.0
                ty = 195.0
            else:
                tx = 32.0 + slot * 46.0
                ty = 42.0
            plate1.append((f"Klinge_{i+1:02d}", V, T, tx, ty, 0.0))
        else:
            slot = i - 5
            if slot % 2 == 1:
                V = V.copy()
                V[:, 0] = -V[:, 0]
                V[:, 1] = -V[:, 1]
                tx = 46.0 + slot * 48.0
                ty = 195.0
            else:
                tx = 46.0 + slot * 48.0
                ty = 42.0
            plate2.append((f"Klinge_{i+1:02d}", V, T, tx, ty, 0.0))

    # Raststift + 2 Kappen (eng & mittel) auf Platte 2 legen
    (V_pin, T_pin), vol_pin = make_snap_pin(grip_mm=P["stack_grip_mm"], barb_overhang=0.65)
    err, _ = check_manifold(V_pin, T_pin, vol_pin, "Raststift")
    assert not err, f"Raststift FEHLER: {err}"
    (V_c1, T_c1), vol_c1 = make_locking_cap(throat_w=4.6)
    err, _ = check_manifold(V_c1, T_c1, vol_c1, "Rastkappe_Eng")
    assert not err, f"Rastkappe_Eng FEHLER: {err}"
    (V_c2, T_c2), vol_c2 = make_locking_cap(throat_w=4.8)
    err, _ = check_manifold(V_c2, T_c2, vol_c2, "Rastkappe_Mittel")
    assert not err, f"Rastkappe_Mittel FEHLER: {err}"

    plate2.append(("Raststift_15mm", V_pin, T_pin, 20.0, 224.0, 0.0))
    plate2.append(("Rastkappe_Eng_46", V_c1, T_c1, 65.0, 228.0, 0.0))
    plate2.append(("Rastkappe_Mittel_48", V_c2, T_c2, 88.0, 228.0, 0.0))

    # Bauraum-Check (alle Teile innerhalb [5, 251] mm!)
    for pl_name, pl in [("Platte 1", plate1), ("Platte 2", plate2)]:
        for name, V, T, tx, ty, tz in pl:
            xs = V[:, 0] + tx
            ys = V[:, 1] + ty
            assert xs.min() >= 5.0 and xs.max() <= 251.0, f"{pl_name} {name} X={xs.min():.1f}..{xs.max():.1f} ausserhalb Bett!"
            assert ys.min() >= 5.0 and ys.max() <= 251.0, f"{pl_name} {name} Y={ys.min():.1f}..{ys.max():.1f} ausserhalb Bett!"

    p1_path = os.path.join(DIR, "fan-rakete-v2-platte1.3mf")
    p2_path = os.path.join(DIR, "fan-rakete-v2-platte2.3mf")
    write_3mf(p1_path, plate1)
    write_3mf(p2_path, plate2)
    print(f"OK: {p1_path} ({os.path.getsize(p1_path)/1024:.1f} KB), {p2_path} ({os.path.getsize(p2_path)/1024:.1f} KB), Gesamt-Dreiecke={total_tris}")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("coupon", "all"):
        build_coupon_3mf()
    if mode in ("vorschau", "3mf", "all"):
        build_fan(write_mesh=(mode in ("3mf", "all")))
