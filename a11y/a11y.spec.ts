// Barrierefreiheit der öffentlichen Seite (WCAG 2.2 AA). Was Maschinen nicht prüfen können, steht in ../docs/a11y-check.md.
import AxeBuilder from '@axe-core/playwright';
import { expect, test, type Page } from '@playwright/test';

const TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'];

async function open(page: Page) {
  await page.goto('/');
  await expect(page.locator('#sample-grid button').first()).toBeVisible({ timeout: 90_000 }); // Pyodide geladen
}

async function axe(page: Page) {
  const r = await new AxeBuilder({ page }).withTags(TAGS).analyze();
  return r.violations.filter((v) => v.impact === 'serious' || v.impact === 'critical')
    .map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(' ')).slice(0, 4).join(' | ')}`);
}

test.describe('axe', () => {
  test('Start, dunkel', async ({ page }) => { await open(page); expect(await axe(page)).toEqual([]); });
  test('hell', async ({ page }) => {
    await open(page); await page.locator('#theme-toggle').click();
    expect(await axe(page)).toEqual([]);
  });
  test('KI-Feld und Feintuning offen, Beispiel geladen', async ({ page }) => {
    await open(page);
    await page.locator('#sample-grid button').first().click();
    await page.locator('[data-style=cover_art_ai]').click();
    await page.locator('.expert-summary').click();
    await page.waitForTimeout(1500);
    expect(await axe(page)).toEqual([]);
  });
  test('Impressum und Datenschutz', async ({ page }) => {
    for (const p of ['/impressum.html', '/datenschutz.html']) { await page.goto(p); expect(await axe(page), p).toEqual([]); }
  });
});

test('Tastatur: Sprunglink zuerst, Fokus immer sichtbar, alle Bedienelemente erreichbar', async ({ page }) => {
  await open(page);
  const seen = new Set<string>();
  let first = '';
  for (let i = 0; i < 120; i++) {
    await page.keyboard.press('Tab');
    const info = await page.evaluate(() => {
      const a = document.activeElement as HTMLElement; if (!a || a === document.body) return null;
      const cs = getComputedStyle(a);
      const visible = (cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) > 0) || cs.boxShadow !== 'none';
      return { key: a.id || a.getAttribute('data-preset') || a.getAttribute('data-style') || a.getAttribute('data-filament') || a.getAttribute('data-blades') || a.getAttribute('data-thickness') || (a.textContent || a.tagName).trim().slice(0, 30), visible };
    });
    if (!info) continue;
    if (!first) first = info.key;
    expect(info.visible, `Fokus unsichtbar bei: ${info.key}`).toBe(true);
    seen.add(info.key);
  }
  expect(first).toMatch(/Fächer-Ausschnitt/);
  for (const id of ['theme-toggle', 'stage-canvas', 'btn-upload', 'ctrl-brightness', 'btn-export', 'Impressum', 'Datenschutz']) expect([...seen], id).toContain(id);
});

test('Bühne per Tastatur: Pfeiltaste verschiebt, Plus zoomt', async ({ page }) => {
  await open(page);
  await page.locator('#stage-canvas').focus();
  const before = await page.locator('#readout-zoom').textContent();
  await page.keyboard.press('+');
  await expect(page.locator('#readout-zoom')).not.toHaveText(before!);
});

test('Klickflächen: mindestens 24 px (WCAG 2.5.8)', async ({ page }) => {
  await open(page);
  const small = await page.evaluate(() => {
    const out: string[] = [];
    document.querySelectorAll<HTMLElement>('button, input, select, summary, a[href], label.toggle-chip').forEach((el) => {
      if (el.closest('.sr-only') || el.matches('.skip-link')) return;
      const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden' || el.closest('[hidden]')) return;
      if (el instanceof HTMLInputElement && (el.type === 'checkbox' || el.type === 'file')) return; // Etikett ist die Klickfläche
      const r = el.getBoundingClientRect();
      if (r.width && (r.height < 24 || r.width < 24)) out.push(`${el.tagName}#${el.id}.${el.className} ${Math.round(r.width)}×${Math.round(r.height)}`);
    });
    return out;
  });
  expect(small).toEqual([]);
});

test('Umbruch bei 320 px: kein waagrechtes Scrollen (WCAG 1.4.10)', async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 640 });
  await open(page);
  const over = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  expect(over).toBeLessThanOrEqual(1);
});

test('Keine Anfragen an fremde Server', async ({ page }) => {
  const foreign: string[] = [];
  page.on('request', (r) => { const u = new URL(r.url()); if (!['127.0.0.1', 'localhost'].includes(u.hostname) && u.protocol.startsWith('http')) foreign.push(r.url()); });
  await open(page);
  expect(foreign).toEqual([]);
});

test('Browser-Zoom 200 % (640×400): ganze Seite scrollt, keine feste Bühne mit Mini-Bedienfeld', async ({ page }) => {
  await page.setViewportSize({ width: 640, height: 400 });
  await open(page);
  const r = await page.evaluate(() => ({
    pageScrolls: document.documentElement.scrollHeight > innerHeight + 100,
    innerScroll: getComputedStyle(document.querySelector('.control-column')!).overflowY,
    topbar: getComputedStyle(document.querySelector('.topbar')!).position,
  }));
  expect(r).toEqual({ pageScrolls: true, innerScroll: 'visible', topbar: 'static' });
});

for (const [w, h] of [[880, 700], [375, 760], [1280, 800], [640, 400]]) {
  test(`Vorschau nicht gestaucht bei ${w}×${h}`, async ({ page }) => {
    await page.setViewportSize({ width: w, height: h });
    await open(page);
    const b = (await page.locator('#stage-canvas').boundingBox())!;
    expect(b.width / b.height).toBeCloseTo(1120 / 680, 1);
  });
}

test('Keine Scroll-Falle: Mausrad über der Bühne scrollt die Seite, Strg+Mausrad zoomt', async ({ page }) => {
  await page.setViewportSize({ width: 640, height: 400 });
  await open(page);
  const b = (await page.locator('#stage-canvas').boundingBox())!;
  await page.mouse.move(b.x + b.width / 2, b.y + b.height / 2);
  const zoom = await page.locator('#readout-zoom').textContent();
  await page.mouse.wheel(0, 300); await page.waitForTimeout(300);
  expect(await page.evaluate(() => scrollY)).toBeGreaterThan(100);
  await expect(page.locator('#readout-zoom')).toHaveText(zoom!);
  await page.evaluate(() => scrollTo(0, 0));
  await page.keyboard.down('Control'); await page.mouse.wheel(0, -100); await page.keyboard.up('Control');
  await expect(page.locator('#readout-zoom')).not.toHaveText(zoom!);
});

for (const [w, h] of [[375, 760], [432, 700], [390, 844]]) {
  test(`Handy ${w}×${h}: ganze Seite scrollt wie Tablet, keine feste Bühne, Miniatur erscheint`, async ({ page }) => {
    await page.setViewportSize({ width: w, height: h });
    await open(page);
    const r = await page.evaluate(() => ({
      body: getComputedStyle(document.body).overflow,
      panel: getComputedStyle(document.querySelector('.control-column')!).overflowY,
    }));
    expect(r.body).toBe('visible');
    expect(r.panel).not.toBe('auto');
    await page.locator('#ctrl-brightness').scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => scrollY)).toBeGreaterThan(100);
    await expect(page.locator('#mini-stage')).toBeVisible();
    // Miniatur verdeckt die Kopfzeile nicht (Farbschema-Knopf bleibt frei)
    const [m, t] = await page.evaluate(() => ['#mini-stage', '.topbar'].map((s) => document.querySelector(s)!.getBoundingClientRect().toJSON()));
    expect(m.top).toBeGreaterThanOrEqual(t.bottom);
  });
}

for (const [w, h] of [[996, 980], [860, 330], [1280, 800]]) {
  test(`Fenster ${w}×${h}: Seite scrollt, Bühne höchstens 65 % hoch`, async ({ page }) => {
    await page.setViewportSize({ width: w, height: h });
    await open(page);
    const r = await page.evaluate(() => ({ body: getComputedStyle(document.body).overflow, ch: document.getElementById('stage-canvas')!.getBoundingClientRect().height }));
    expect(r.body).toBe('visible');
    expect(r.ch).toBeLessThanOrEqual(h * 0.65 + 1);
  });
}
test('Einspaltig: Miniatur erscheint beim Scrollen, folgt den Einstellungen, springt zurück', async ({ page }) => {
  await page.setViewportSize({ width: 860, height: 500 });
  await open(page);
  const mini = page.locator('#mini-stage');
  await expect(mini).toBeHidden();
  await page.locator('#ctrl-brightness').scrollIntoViewIfNeeded();
  await expect(mini).toBeVisible();
  expect(await axe(page)).toEqual([]);
  const px = () => mini.locator('canvas').evaluate((c: HTMLCanvasElement) => c.toDataURL());
  const before = await px();
  await page.locator('#view-original').evaluate((b: HTMLElement) => b.click());
  await expect.poll(px).not.toBe(before);
  await mini.click();
  await expect(mini).toBeHidden();
});

test('Zweispaltig (1280×800): keine Miniatur', async ({ page }) => {
  await open(page);
  await page.mouse.wheel(0, 2000); await page.waitForTimeout(400);
  await expect(page.locator('#mini-stage')).toBeHidden();
});

test('Ansicht-Knöpfe: Beschreibung für Screenreader, Zustand gedrückt, sichtbarer Hinweis', async ({ page }) => {
  await open(page);
  const d = page.locator('#view-distance');
  await expect(d).toHaveAccessibleDescription(/1,5 m Entfernung/);
  await expect(page.locator('#view-original')).toHaveAccessibleDescription(/unverändert/);
  await d.click();
  await expect(d).toHaveAttribute('aria-checked', 'true');
  await expect(page.locator('#view-honeycomb')).toHaveAttribute('aria-checked', 'false');
  await expect(page.locator('#view-hint')).toHaveText(/1,5 m Entfernung/);
});

test('Tab-Nutzer hören den Kontext: Erklärtexte hängen an den Bedienelementen', async ({ page }) => {
  await open(page);
  await expect(page.locator('#btn-copy-prompt')).toHaveAccessibleDescription(/Poster-Look/);
  await expect(page.locator('#btn-upload')).toHaveAccessibleDescription(/Motiv wählen.*Beispiel testen/);
  await expect(page.locator('[data-preset=portrait]')).toHaveAccessibleDescription(/Abstand der Waben/);
  await expect(page.locator('[data-blades="9"]')).toHaveAccessibleDescription(/Fächer & Farbe/);
  await expect(page.locator('#btn-export')).toHaveAccessibleDescription(/Dateien zum Drucken.*Bambu Studio/);
  await expect(page.locator('#step-01-title')).toHaveCSS('text-transform', 'uppercase');
});

test('Einzelauswahl als Radiogruppe (APG): Name, genau eine gewählt, Pfeiltaste wählt', async ({ page }) => {
  await open(page);
  const groups = page.getByRole('radiogroup');
  await expect(groups).toHaveCount(6);
  for (const g of await groups.all()) {
    await expect(g).toHaveAccessibleName(/.+/);
    await expect(g.locator('[aria-checked="true"]')).toHaveCount(1);
  }
  const thick = page.getByRole('radiogroup', { name: /Klingendicke wählen/ });
  await expect(thick.getByRole('radio')).toHaveCount(3);
  await thick.getByRole('radio', { checked: true }).focus();
  await page.keyboard.press('ArrowRight');
  await expect(thick.getByRole('radio', { name: /1,60 mm/ })).toHaveAttribute('aria-checked', 'true');
  await expect(thick.getByRole('radio', { name: /1,60 mm/ })).toBeFocused();
  expect(await thick.getByRole('radio').evaluateAll((bs) => bs.map((b) => (b as HTMLElement).tabIndex))).toEqual([-1, -1, 0]);
});

test('Regler nennen Wert mit Einheit (aria-valuetext)', async ({ page }) => {
  await open(page);
  await expect(page.locator('#ctrl-brightness')).toHaveAttribute('aria-valuetext', /%/);
  const pitch = page.locator('#ctrl-pitch');
  await page.locator('.expert-summary').click();
  await pitch.focus();
  const before = await pitch.getAttribute('aria-valuetext');
  await page.keyboard.press('ArrowRight');
  await expect(pitch).toHaveAttribute('aria-valuetext', /^\d,\d\d mm$/);
  await expect(pitch).not.toHaveAttribute('aria-valuetext', before!);
});

// Grafik-Kontrast (WCAG 1.4.11): zweifarbiger Rand (dunkle Kontur + Bernstein-Kern).
// An jeder Randstelle muss einer der beiden Töne 3:1 gegen den Untergrund ohne Rand erreichen,
// und der Rand muss deckend gezeichnet sein (halbtransparent ergäbe 0 % reine Randpixel).
for (const view of ['original', 'honeycomb', 'distance'])
  for (const fil of ['dark', 'light'])
    test(`Klingenränder mind. 3:1 · ${view} · Filament ${fil}`, async ({ page }) => {
      await open(page);
      await page.click(`[data-filament=${fil}]`);
      await page.click(`[data-view=${view}]`);
      const r = await page.evaluate(async () => {
        const c = document.querySelector<HTMLCanvasElement>('#stage-canvas')!;
        const box = document.querySelector<HTMLInputElement>('#toggle-guides')!;
        const grab = async (on: boolean) => {
          if (box.checked !== on) box.click();
          await new Promise((res) => setTimeout(res, 600));
          return c.getContext('2d')!.getImageData(0, 0, c.width, c.height).data;
        };
        const off = await grab(false), on = await grab(true);
        const lum = (r: number, g: number, b: number) => [r, g, b].map((v) => {
          v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
        }).reduce((s, v, k) => s + v * [0.2126, 0.7152, 0.0722][k], 0);
        const cr = (a: number, b: number) => (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
        const halo = lum(0x14, 0x13, 0x11), core = lum(0xf2, 0xb7, 0x05);
        let changed = 0, solid = 0; const best: number[] = [];
        for (let i = 0; i < on.length; i += 4) {
          if (on[i] === off[i] && on[i + 1] === off[i + 1] && on[i + 2] === off[i + 2]) continue;
          changed++;
          const isHalo = on[i] === 0x14 && on[i + 1] === 0x13 && on[i + 2] === 0x11;
          const isCore = on[i] === 0xf2 && on[i + 1] === 0xb7 && on[i + 2] === 0x05;
          if (!isHalo && !isCore) continue;
          solid++;
          const bg = lum(off[i], off[i + 1], off[i + 2]);
          best.push(Math.max(cr(halo, bg), cr(core, bg)));
        }
        best.sort((a, b) => a - b);
        return { solidShare: solid / changed, p1: best[Math.floor(best.length * 0.01)] };
      });
      expect(r.solidShare).toBeGreaterThan(0.2); // Rest ist Kantenglättung
      expect(r.p1).toBeGreaterThanOrEqual(3);
    });

test('Touch: schnelles Tippen auf +/− löst keinen Browser-Zoom aus, Seiten-Zoom bleibt erlaubt', async ({ page }) => {
  await open(page);
  expect(await page.evaluate(() => getComputedStyle(document.documentElement).touchAction)).toBe('manipulation');
  const vp = await page.locator('meta[name=viewport]').getAttribute('content');
  expect(vp ?? '').not.toMatch(/user-scalable\s*=\s*no|maximum-scale\s*=\s*1(\.0)?\b/);
});

test('Verschieben ohne Ziehen (WCAG 2.5.7): Schiebe-Knöpfe bewegen das Bild', async ({ page }) => {
  await open(page);
  const px = () => page.locator('#stage-canvas').evaluate((c: HTMLCanvasElement) => c.toDataURL());
  for (const name of ['links', 'oben', 'unten', 'rechts']) {
    const before = await px();
    await page.getByRole('button', { name: `Bild nach ${name} schieben` }).click();
    await expect.poll(px).not.toBe(before);
  }
});

test.describe('Touch-Gerät (iPhone)', () => {
  test.use({ hasTouch: true, isMobile: true, viewport: { width: 390, height: 844 } });
  test('Hinweise für Finger statt Maus/Tastatur, keine Tastenkürzel angesagt', async ({ page }) => {
    await open(page);
    await expect(page.locator('#adaptive-hint')).toContainText('Finger');
    await expect(page.locator('#adaptive-hint')).not.toContainText('Maus');
    await expect(page.locator('#stage-canvas')).toHaveAttribute('aria-label', /Finger/);
    expect(await page.locator('[aria-keyshortcuts]').count()).toBe(0);
  });
});
