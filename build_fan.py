# SPDX-License-Identifier: GPL-3.0-or-later
"""Faecher-Relief aus eigenem Foto. Aufruf: python3 build_fan.py [vorschau|3mf]
Liest fan01.3mf + settings.json + blades.json, schreibt vorschau-relief.png bzw. fan-eigen.3mf."""
import re, json, sys, zipfile, numpy as np, cv2, numba as nb, shapely
from scipy.ndimage import map_coordinates, distance_transform_edt, maximum_filter, minimum_filter, binary_dilation
from scipy.spatial import Delaunay
B = json.load(open('blades.json'))
DEF = dict(helligkeit=0., kontrast=1., gamma=.75, tiefen=0., schaerfe=.3, details=.8, entrauschen=.4, glaettung=0.,
           auto=True, negativ=False, hintergrund='hell', rand_px=5, rand_weich=3, kennlinie='log')
LMIN = .06  # dunkelste Durchlicht-Helligkeit bei tmax (weisses PLA laesst bei 2,8 mm noch wenige Prozent durch)
_img = {}

def configure(cfg):  # setzt Einstellungen (settings.json oder Tool); Werte aus 'bearbeitung' ueberschreiben DEF
    global S, A, s, th, pvx, pvy, TMIN, TMAX, R0
    S = cfg; A = {**DEF, **cfg.get('bearbeitung', {})}
    s = S['px_pro_mm']; th = np.radians(S['drehung_grad']); pvx, pvy = S['drehpunkt_px']
    TMIN, TMAX, R0 = S['tmin'], S['tmax'], S['relief_ab_r']

def tone():  # bearbeitetes Bild, 1 = hell (duenn), 0 = dunkel (dick)
    f = S['bild']
    if f not in _img: _img[f] = cv2.imread(f, cv2.IMREAD_UNCHANGED)
    im = _img[f]
    if im.dtype == np.uint16: im = (im / 257).astype(np.uint8)
    if im.ndim == 2: im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)  # 2D-Graustufenbild
    a = im[..., 3] / 255. if im.shape[2] == 4 else np.ones(im.shape[:2])
    k = 2 * int(A['rand_px']) + 1; m = (a > .5).astype(np.uint8) * 255
    if k > 1: m = cv2.erode(m, np.ones((k, k), np.uint8))
    a = m.astype(float) / 255
    if A['rand_weich'] > 0: a = cv2.GaussianBlur(a, (0, 0), A['rand_weich'])
    g = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2GRAY)
    if A['entrauschen'] > 0:  # kantenerhaltend: Haut/Rauschen glatt, Konturen (Augen, Haare) bleiben
        g = cv2.bilateralFilter(g, 9, 8 + 40 * A['entrauschen'], max(2.0, .35 * s))
    if A['details'] > 0:  # lokaler Kontrast, weich zugemischt (zu hart = Hautporen und Rauschen werden Relief)
        w = min(1., A['details'] / 2.); g = cv2.addWeighted(g, 1 - w, cv2.createCLAHE(2.0, (6, 6)).apply(g), w, 0)
    g = g / 255.
    if A['schaerfe'] > 0: g = g + A['schaerfe'] * (g - cv2.GaussianBlur(g, (0, 0), 3))
    g = np.clip(g, 0, 1)
    if A['auto'] and (a > .9).any(): lo, hi = np.percentile(g[a > .9], [0.5, 99.5]); g = np.clip((g - lo) / max(hi - lo, 1e-3), 0, 1)
    g = np.clip(g + A['tiefen'] * (1 - g) ** 2, 0, 1)  # Tiefen aufhellen
    g = np.clip((g - .5) * A['kontrast'] + .5 + A['helligkeit'], 0, 1) ** A['gamma']
    if A['negativ']: g = 1 - g
    return g * a + (1.0 if A['hintergrund'] == 'hell' else 0.0) * (1 - a)

def prep():  # fuer das Relief: leicht geglaettet (Netz ist ca. 1 mm fein)
    return cv2.GaussianBlur(tone(), (0, 0), (0.45 * S.get('raster_mm', .5) + A['glaettung']) * s)


def auto_tone():  # Hautton-Erkennung im sichtbaren Faecherbereich -> Tonwerte so, dass Gesichter in den Mitten liegen
    im = _img[S['bild']] if S['bild'] in _img else cv2.imread(S['bild'], cv2.IMREAD_UNCHANGED)
    keep = dict(A); A.update(gamma=1., tiefen=0., kontrast=1., helligkeit=0., details=0., schaerfe=0., entrauschen=0., negativ=False, auto=True)
    L0 = tone(); A.clear(); A.update(keep)
    Himg, Wimg = im.shape[:2]
    m = M = None; roi = np.zeros((Himg, Wimg), bool)  # sichtbarer Bereich: Abbildung Foto -> Faecher
    mask = cv2.imread('faecher-maske.png', cv2.IMREAD_UNCHANGED)[..., 3]; vv, uu = np.mgrid[0:Himg:4, 0:Wimg:4]
    X = np.cos(th) * (uu - pvx) + np.sin(th) * (vv - pvy); Y = -np.sin(th) * (uu - pvx) + np.cos(th) * (vv - pvy)
    mi = (520 + X / s * 2).astype(int); mj = (520 + Y / s * 2).astype(int); okk = (mi >= 0) & (mi < 1040) & (mj >= 0) & (mj < 1040)
    vis = np.zeros(uu.shape, bool); vis[okk] = mask[mj[okk], mi[okk]] > 127
    roi[::4, ::4] = vis[:roi[::4, ::4].shape[0], :roi[::4, ::4].shape[1]]; roi = cv2.dilate(roi.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    bgr = im[..., :3] if im.ndim == 3 else cv2.cvtColor(im, cv2.COLOR_GRAY2BGR); yc = cv2.cvtColor(bgr, cv2.COLOR_BGR2YCrCb)  # Hauttoene (Cr/Cb) = Gesichter und Haende
    sel = (yc[..., 1] > 135) & (yc[..., 1] < 178) & (yc[..., 2] > 80) & (yc[..., 2] < 135) & roi & (L0 < .999)
    sel = cv2.morphologyEx(sel.astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)); nc, lab, stt, _ = cv2.connectedComponentsWithStats(sel)
    big = [i for i in range(1, nc) if stt[i, 4] > .004 * roi.sum()]; sel = np.isin(lab, big); nfaces = len(big)
    if sel.sum() < 2000: sel = roi & (L0 < .999); nfaces = 0  # keine Haut gefunden: gesamtes sichtbares Motiv
    f = L0[sel]; med = float(np.clip(np.median(f), .05, .95)); gam = float(np.clip(np.log(.58) / np.log(med), .45, 1.2))
    p = L0 ** gam; fr = float((p[roi & (L0 < .999)] < .15).mean()); p5, p95 = np.percentile(p[sel], [5, 95])
    return dict(gamma=round(gam, 2), tiefen=round(float(np.clip((fr - .2) * 1.5, 0, .7)), 2), kontrast=round(float(np.clip(.6 / max(p95 - p5, .25), 1., 1.5)), 2),
                details=.8, schaerfe=.3, entrauschen=.4, auto=True), nfaces

def sample(L, x, y):  # x,y = mm relativ zum Drehpunkt (y oben) -> Helligkeit 0..1, ausserhalb weiss
    X, Y = s * x, -s * y
    u = pvx + np.cos(th) * X - np.sin(th) * Y; v = pvy + np.sin(th) * X + np.cos(th) * Y
    return map_coordinates(L, [v, u], order=1, mode='constant', cval=1.0)

def thickness(Lv):  # Helligkeit 0..1 -> Dicke. log: Durchlicht-Helligkeit ist exp(-k*Dicke), so wirken Schatten und Mitten wie im Bild
    if A['kennlinie'] == 'linear': return TMIN + (TMAX - TMIN) * (1 - Lv)
    return TMIN + np.log(1 / (LMIN + (1 - LMIN) * Lv)) / np.log(1 / LMIN) * (TMAX - TMIN)

def durchlicht(t): return np.exp(-np.log(1 / LMIN) / (TMAX - TMIN) * (t - TMIN))  # Helligkeit hinter dem PLA

H = 0.25  # Raster fuer die Abtastung des Originals (mm)

@nb.njit(cache=True)
def cast(V, T, x0, y0, h, nx, ny):  # senkrechte Strahlen durch das Original: hoechste Oberseite / tiefste Unterseite je Zelle
    zt = np.full((ny, nx), -1e9); zb = np.full((ny, nx), 1e9); ct = np.zeros((ny, nx), np.int32); cb = np.zeros((ny, nx), np.int32)
    for i in range(T.shape[0]):
        a = V[T[i, 0]]; b = V[T[i, 1]]; c = V[T[i, 2]]
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-12: continue
        i0 = max(0, int((min(a[0], b[0], c[0]) - x0) / h)); i1 = min(nx - 1, int((max(a[0], b[0], c[0]) - x0) / h) + 1)
        j0 = max(0, int((min(a[1], b[1], c[1]) - y0) / h)); j1 = min(ny - 1, int((max(a[1], b[1], c[1]) - y0) / h) + 1)
        for j in range(j0, j1 + 1):
            py = y0 + (j + .5) * h
            for k in range(i0, i1 + 1):
                px = x0 + (k + .5) * h
                w1 = ((px - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (py - a[1])) / d
                w2 = ((b[0] - a[0]) * (py - a[1]) - (px - a[0]) * (b[1] - a[1])) / d
                w0 = 1 - w1 - w2
                if w0 >= 0 and w1 >= 0 and w2 >= 0:
                    z = w0 * a[2] + w1 * b[2] + w2 * c[2]
                    if d > 0:
                        ct[j, k] += 1
                        if z > zt[j, k]: zt[j, k] = z
                    else:
                        cb[j, k] += 1
                        if z < zb[j, k]: zb[j, k] = z
    return zt, zb, ct, cb

def parse(txt):
    V = np.array(re.findall(r'<vertex x="([-\d.e]+)" y="([-\d.e]+)" z="([-\d.e]+)"', txt), float)
    T = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', txt), int)
    return V, T

def outline(V, T):  # 2D-Umriss der Klinge (Aussenring + echte Loecher > 1 mm2) aus den Oberseiten-Dreiecken des Originals
    a, b, c = V[T[:, 0], :2], V[T[:, 1], :2], V[T[:, 2], :2]
    up = ((b - a)[:, 0] * (c - a)[:, 1] - (c - a)[:, 0] * (b - a)[:, 1]) > 1e-9
    P = shapely.polygons(np.stack([a, b, c, a], 1)[up])
    U = shapely.union_all(shapely.buffer(P, 1e-3)).buffer(-1e-3).simplify(.005)
    if U.geom_type == 'MultiPolygon': U = max(U.geoms, key=lambda g: g.area)
    U = shapely.Polygon(U.exterior, [i for i in U.interiors if shapely.Polygon(i).area > 1.0])
    return shapely.geometry.polygon.orient(U, 1.0)

def rings_of(U, seg=H):
    out = []
    for r in [U.exterior] + list(U.interiors):
        p = np.array(shapely.segmentize(shapely.LineString(r.coords), seg).coords)[:-1]
        keep = np.r_[True, np.hypot(*np.diff(p, axis=0).T) > 1e-6]; out.append(p[keep])
    return out

def triangulate(rings, inner, U):  # Delaunay + Filter auf den Umriss; fehlende Randkanten werden durch Randpunkte repariert
    Ub = U.buffer(1e-6); rings = [r.copy() for r in rings]
    for _ in range(8):
        off = np.cumsum([0] + [len(r) for r in rings]); P = np.vstack(rings + [inner])
        tri = Delaunay(P).simplices; ctr = P[tri].mean(1)
        tri = tri[shapely.contains_xy(Ub, ctr[:, 0], ctr[:, 1])]
        A = P[tri]; sa = (A[:, 1, 0] - A[:, 0, 0]) * (A[:, 2, 1] - A[:, 0, 1]) - (A[:, 2, 0] - A[:, 0, 0]) * (A[:, 1, 1] - A[:, 0, 1])
        tri = np.where((sa > 0)[:, None], tri, tri[:, [0, 2, 1]]); tri = tri[np.abs(sa) > 1e-10]
        N = len(P); E = np.sort(np.r_[tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]], 1); k, cnt = np.unique(E[:, 0] * N + E[:, 1], return_counts=True)
        have = set(k[cnt == 1].tolist()); bad = False; new = []
        for ri, r in enumerate(rings):
            idx = off[ri] + np.arange(len(r)); nxt = off[ri] + (np.arange(len(r)) + 1) % len(r)
            lo, hi = np.minimum(idx, nxt), np.maximum(idx, nxt); miss = np.array([(l * N + h) not in have for l, h in zip(lo, hi)])
            if miss.any():
                bad = True; q = np.empty((len(r) + miss.sum(), 2)); w = 0
                for i in range(len(r)):
                    q[w] = r[i]; w += 1
                    if miss[i]: q[w] = (r[i] + r[(i + 1) % len(r)]) / 2; w += 1
                new.append(q)
            else: new.append(r)
        if not bad: return rings, P, tri
        rings = new
    raise RuntimeError('Randkanten nicht herstellbar')

def blade(txt, n, L):
    V, T = parse(txt); hole = np.array(B[str(n)]['hole']); U = outline(V, T)
    x0, y0, x1, y1 = U.bounds; x0 -= 1; y0 -= 1; nx = int((x1 - x0) / H) + 3; ny = int((y1 - y0) / H) + 3
    zt, zb, ct, cb = cast(V, T, x0, y0, H, nx, ny)
    jj, ii = np.mgrid[0:ny, 0:nx]; X = x0 + (ii + .5) * H; Y = y0 + (jj + .5) * H; r = np.hypot(X - hole[0], Y - hole[1])
    ins = shapely.contains_xy(U, X, Y); valid = (ct > 0) & (cb > 0)
    ix = distance_transform_edt(~valid, return_distances=False, return_indices=True)  # fehlende Zellen: naechster Treffer
    zt_f, zb_f = zt[ix[0], ix[1]], zb[ix[0], ix[1]]
    flat = valid & (r >= 50) & (r < R0); plat, z0b = np.median(zt[flat]), np.median(zb[flat])  # Platte und Ruecken im ebenen Teil
    dist = distance_transform_edt(ins) * H
    feat = (r < R0) & ((maximum_filter(zt_f, 3) - minimum_filter(zt_f, 3) > .02) | (maximum_filter(zb_f, 3) - minimum_filter(zb_f, 3) > .02))
    featB = (r < R0) & (maximum_filter(zb_f, 3) - minimum_filter(zb_f, 3) > .02)
    c4 = (ii % 4 == 0) & (jj % 4 == 0); st = max(1, int(round(S['raster_mm'] / H))); cs = (ii % st == 0) & (jj % st == 0)
    okay = ins & (dist >= .3)
    nT = okay & np.where(r < R0 - 4, c4 | binary_dilation(feat, iterations=2), cs)
    nB = okay & (c4 | binary_dilation(featB, iterations=2))
    rings = rings_of(U); rng = np.random.default_rng(1)
    jit = lambda m: np.c_[X[m], Y[m]] + rng.uniform(-1e-4, 1e-4, (m.sum(), 2))
    for _ in range(5):
        rT, PT, TT = triangulate(rings, jit(nT), U); rB, PB, TB = triangulate(rT, jit(nB), U)
        if sum(map(len, rB)) == sum(map(len, rT)): break
        rings = rB
    def z(P, top):
        cj = np.clip(((P[:, 1] - y0) / H).astype(int), 0, ny - 1); ci = np.clip(((P[:, 0] - x0) / H).astype(int), 0, nx - 1); rr = np.hypot(*(P - hole).T)
        if not top: return np.where(rr < R0, zb_f[cj, ci], z0b)
        p = P - hole; w = np.clip((rr - R0) / 6, 0, 1); w = w * w * (3 - 2 * w)
        return np.where(rr < R0, zt_f[cj, ci], (1 - w) * plat + w * (z0b + thickness(sample(L, p[:, 0], p[:, 1]))))
    VT = np.c_[PT, z(PT, True)]; VB = np.c_[PB, z(PB, False)]; nt = len(VT)
    tris = [TT, TB[:, [0, 2, 1]] + nt]; ot = ob = 0
    for rg in rT:  # Seitenwand je Randkante (Aussenring gegen den Uhrzeigersinn, Loecher im Uhrzeigersinn)
        m = len(rg); i = np.arange(m); j = (i + 1) % m; tp, tq, bp, bq = ot + i, ot + j, ob + i + nt, ob + j + nt
        tris += [np.c_[bp, bq, tq], np.c_[bp, tq, tp]]; ot += m; ob += m
    return np.vstack([VT, VB]), np.vstack(tris), z0b, plat

def check(V, T, z0, hole, name):  # Selbsttest: gibt Liste der Fehler zurueck
    err = []; a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; cr = np.cross(b - a, c - a); ar = np.linalg.norm(cr, axis=1) / 2
    N = len(V); D = np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]; kd = D[:, 0] * N + D[:, 1]; kr = D[:, 1] * N + D[:, 0]
    if len(np.unique(kd)) != len(kd): err.append('gerichtete Kante doppelt (nicht orientierbar)')
    if not np.isin(kd, kr).all(): err.append('Kante ohne Gegenkante (nicht wasserdicht)')
    if (ar <= 1e-6).any(): err.append(f'{(ar <= 1e-6).sum()} Nullflaechen')
    cen = (a + b + c) / 3; rr = np.hypot(*(cen[:, :2] - hole).T); nz = cr[:, 2] / np.maximum(2 * ar, 1e-12)
    inv = ((rr >= R0) & (cen[:, 2] > z0 + .3) & (nz < -.5)).sum()
    if inv: err.append(f'{inv} invertierte Oberseiten-Dreiecke im Reliefbereich')
    vol = np.einsum('ij,ij->i', a, np.cross(b, c)).sum() / 6
    if vol <= 0: err.append(f'Volumen {vol:.0f} <= 0')
    return err, vol

def write(txt, V, T):
    vs = ''.join(f'     <vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>\n' for x, y, z in V)
    ts = ''.join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a, b, c in T)
    txt = re.sub(r'<vertices>.*</vertices>', lambda m: '<vertices>\n' + vs + '    </vertices>', txt, flags=re.S)
    return re.sub(r'<triangles>.*</triangles>', lambda m: '<triangles>\n' + ts + '    </triangles>', txt, flags=re.S)

def fan_preview(L, mode='licht'):  # 3 px/mm, ohne Klingenueberlappung. licht = Durchlicht, relief = Schattierung von links oben
    M = cv2.imread('faecher-maske.png', cv2.IMREAD_UNCHANGED)[..., 3]; M = cv2.resize(M, None, fx=1.5, fy=1.5); c = M.shape[0] // 2
    yy, xx = np.mgrid[0:M.shape[0], 0:M.shape[1]]; x, y = (xx - c) / 3, -(yy - c) / 3; w = np.clip((np.hypot(x, y) - R0) / 6, 0, 1); t = TMAX + w * (thickness(sample(L, x, y)) - TMAX)  # unter R0 bleibt die Nabe/Platte wie im Original
    if mode == 'licht': v = durchlicht(t)
    else:
        h = cv2.GaussianBlur(t, (0, 0), 1.2); gy, gx = np.gradient(h); gx, gy = gx * 3 * 1.5, gy * 3 * 1.5  # mm/mm, Relief 1,5x ueberhoeht
        v = np.clip((.5 * gx + .5 * gy + .7) / (np.sqrt(gx ** 2 + gy ** 2 + 1) * .99) * 1.35, 0, 1) * (.92 - .1 * (t - TMIN) / (TMAX - TMIN))
    img = (np.clip(v, 0, 1) * 255 * (M > 127) + 18 * (M <= 127)).astype(np.uint8)
    ys, xs = np.nonzero(M > 127); return img[ys.min() - 10:ys.max() + 10, xs.min() - 10:xs.max() + 10]

def vorschau(L, prefix='vorschau-relief'):
    cv2.imwrite(prefix + '.png', fan_preview(L, 'licht')); cv2.imwrite(prefix + '-schatten.png', fan_preview(L, 'relief'))

if __name__ == '__main__':  # python3 build_fan.py 3mf | vorschau [settings.json [ausgabe-praefix]]
    configure(json.load(open(sys.argv[2] if len(sys.argv) > 2 else 'settings.json'))); L = prep()
    if sys.argv[1] == 'vorschau': vorschau(L, *sys.argv[3:4]); sys.exit()
    zin = zipfile.ZipFile('fan01.3mf'); parts = {}; fails = 0
    for it in zin.infolist():
        m = re.match(r'3D/Objects/object_(\d+)\.model', it.filename)
        if m and m.group(1) in B:
            txt = zin.read(it.filename).decode(); V, T, z0, plat = blade(txt, m.group(1), L)
            err, vol = check(V, T, z0, np.array(B[m.group(1)]['hole']), m.group(1)); fails += len(err)
            print(f"object_{m.group(1)}: {len(V)} Punkte, {len(T)} Dreiecke, Volumen {vol:.0f} mm3, z0 {z0:.3f}, Platte {plat - z0:.2f} mm", 'OK' if not err else 'FEHLER ' + '; '.join(err), flush=True)
            parts[it.filename] = write(txt, V, T).encode()
    if fails: sys.exit('Mesh-Check fehlgeschlagen, keine 3MF geschrieben')
    out = S.get('ausgabe', 'fan-eigen.3mf'); zout = zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED)
    for it in zin.infolist(): zout.writestr(it, parts.get(it.filename, zin.read(it.filename)))
    zout.close(); print(out, 'geschrieben')
