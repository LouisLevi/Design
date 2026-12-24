// Bildschirmfotos für Instagram mit Chromium (aufgerufen von instagram/build.py)
// Aufruf: node render.js <job.json>
// job: { html, out_dir, scale, viewport?, shots: [{ selector, index, file, hide?, height_mm? }] }
const fs = require("fs");
const path = require("path");
let chromium;
try { ({ chromium } = require("playwright")); } catch { ({ chromium } = require("/opt/node-tools/node_modules/playwright")); }

(async () => {
  const job = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: job.viewport || { width: 1400, height: 1600 }, deviceScaleFactor: job.scale });
  await page.goto("file://" + path.resolve(job.html), { waitUntil: "networkidle" });
  await page.evaluate(() => document.fonts.ready);
  for (const s of job.shots) {
    if (s.hide) await page.addStyleTag({ content: `${s.hide} { display: none !important; }` });
    const el = (await page.$$(s.selector))[s.index || 0];
    await el.scrollIntoViewIfNeeded();
    const box = await el.boundingBox();
    const clip = { x: box.x, y: box.y, width: box.width, height: box.height };
    if (s.height_mm) clip.height = box.width * s.height_mm / 210;   // A4-Seite: Breite 210 mm
    await page.screenshot({ path: path.join(job.out_dir, s.file), clip, animations: "disabled" });
    console.log(s.file, Math.round(clip.width * job.scale), "×", Math.round(clip.height * job.scale));
  }
  await browser.close();
})();
