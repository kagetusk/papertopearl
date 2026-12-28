// Draws share images (1200x630), Pinterest pins (1000x1500) and printable PDFs.
// Run by tools/build.py after it writes tools/_out/cards.json. Needs Node and Playwright.
import { createRequire } from "module";
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const root = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const out = path.join(root, "tools", "_out");
const job = JSON.parse(fs.readFileSync(path.join(out, "cards.json"), "utf8"));
const fonts = "file://" + path.join(root, "fonts");
const logo = fs.readFileSync(path.join(root, "favicon.svg"), "utf8");

const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");

function html(c, w, h) {
  const tall = h > w;
  return `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:"Source Serif 4";font-weight:600;src:url(${fonts}/source-serif-4-latin-600-normal.woff2)}
@font-face{font-family:"Public Sans";font-weight:600;src:url(${fonts}/public-sans-latin-600-normal.woff2)}
body{margin:0;width:${w}px;height:${h}px;background:#FFFFFF;font-family:"Public Sans",sans-serif;color:#1F2A44;overflow:hidden}
.frame{position:absolute;inset:${tall ? 48 : 36}px;border:2px solid #E6E1D8;border-radius:10px;background:#fff;display:flex;
  ${tall ? "flex-direction:column;justify-content:space-between;padding:72px 64px" : "align-items:center;gap:48px;padding:0 64px"}}
.art{flex:none;width:${tall ? 520 : 360}px;height:${tall ? 520 : 360}px;background:#fff;border-radius:0;display:flex;align-items:center;justify-content:center;${tall ? "align-self:center" : ""}}
.art svg{width:86%;height:86%}
h1{font-family:"Source Serif 4",serif;font-weight:600;font-size:${tall ? 76 : 56}px;line-height:1.12;margin:0}
.brand{display:flex;align-items:center;gap:14px;font-family:"Source Serif 4",serif;font-weight:600;font-size:${tall ? 44 : 34}px;margin-top:${tall ? 0 : 28}px}
.brand svg{width:${tall ? 60 : 48}px;height:${tall ? 60 : 48}px}
</style></head><body><div class="frame">
${tall ? "" : `<div class="art">${c.svg}</div>`}
<div><h1>${esc(c.title)}</h1>${tall ? "" : `<div class="brand">${logo}<span>Paper to Pearl</span></div>`}</div>
${tall ? `<div class="art">${c.svg}</div><div class="brand">${logo}<span>Paper to Pearl</span></div>` : ""}
</div></body></html>`;
}

const browser = await chromium.launch();
const page = await browser.newPage({ deviceScaleFactor: 1 });
for (const dir of ["img/share", "img/pins", "printables"]) fs.mkdirSync(path.join(root, dir), { recursive: true });

for (const c of job.cards) {
  for (const [dir, w, h] of [["img/share", 1200, 630], ["img/pins", 1000, 1500]]) {
    const file = path.join(out, `${c.key}-${w}.html`);
    fs.writeFileSync(file, html(c, w, h));
    await page.setViewportSize({ width: w, height: h });
    await page.goto("file://" + file);
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: path.join(root, dir, `${c.key}.png`) });
  }
}
for (const name of job.printables) {
  await page.goto("file://" + path.join(out, `${name}.html`));
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({ path: path.join(root, "printables", `${name}.pdf`), format: "A4", margin: { top: "14mm", bottom: "14mm", left: "14mm", right: "14mm" } });
}
// Calendars: landscape A4 with narrow margins.
for (const name of job.landscape || []) {
  await page.goto("file://" + path.join(out, `${name}.html`));
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({ path: path.join(root, "printables", `${name}.pdf`), format: "A4", landscape: true, printBackground: true, margin: { top: "9mm", bottom: "9mm", left: "10mm", right: "10mm" } });
}
await browser.close();
console.log("drew", job.cards.length * 2, "images and", job.printables.length + (job.landscape || []).length, "PDFs");
