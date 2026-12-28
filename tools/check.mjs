// Checks the built site before every push. Run after `python3 tools/build.py`:
//   node tools/check.mjs            all checks, Lighthouse included
//   node tools/check.mjs --quick    skip Lighthouse
// Exits 1 if anything fails, so a push can be stopped. Warnings do not fail the run.
//
// What it checks, for every page in sitemap.xml plus /404.html:
// - loads at its clean URL with no JavaScript errors, at 390px and 1280px, with no sideways scroll on a phone
// - one h1, a title, a meta description, a canonical, robots max-image-preview, and no em or en dashes
// - every internal link and #anchor goes somewhere that exists
// - every shop link carries the affiliate tag and rel="sponsored nofollow noopener"
// - tool pages have their answers in the HTML itself (a <table>), so Google and AI tools can read them without JavaScript
// - images have width and height; form controls have labels; buttons and links have names
// - Lighthouse performance, accessibility, best practices and SEO scores (fetched with npx; a warning if it cannot run)
// Outbound links to other sites (sources) are fetched too, but only warn, because many sites block automated requests.

import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { execFileSync, execFile } from "node:child_process";
import { promisify } from "node:util";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const { chromium } = createRequire(import.meta.url)("playwright");

const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const SITE = "https://papertopearl.co.uk";
const AMAZON_TAG = "tag=lordlibidan-21";
const AWIN = "awinmid=18484&awinaffid=538429";
const RAKUTEN = { id: "mt7iQ2z6fN4", mid: "54054" }; // Etsy UK
const QUICK = process.argv.includes("--quick");
const MIN_SCORES = { performance: 0.9, accessibility: 0.95, "best-practices": 0.9, seo: 0.9 };
const TYPES = { ".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml",
  ".png": "image/png", ".woff2": "font/woff2", ".xml": "application/xml", ".txt": "text/plain", ".pdf": "application/pdf",
  ".ics": "text/calendar", ".json": "application/json" };

const failures = [];
const warnings = [];
const fail = (page, msg) => failures.push(`${page}: ${msg}`);
const warn = (page, msg) => warnings.push(`${page}: ${msg}`);

// Resolve a site path the way GitHub Pages does: /x serves x.html, /x/ serves x/index.html.
function resolve(urlPath) {
  const clean = decodeURIComponent(urlPath.split("?")[0].split("#")[0]);
  const candidates = clean.endsWith("/") ? [clean + "index.html"] : [clean, clean + ".html", clean + "/index.html"];
  for (const c of candidates) {
    const f = path.join(ROOT, c);
    if (f.startsWith(ROOT) && fs.existsSync(f) && fs.statSync(f).isFile()) return f;
  }
  return null;
}

function serve() {
  const server = http.createServer((req, res) => {
    const f = resolve(req.url);
    if (!f) {
      res.writeHead(404, { "content-type": TYPES[".html"] });
      return res.end(fs.readFileSync(path.join(ROOT, "404.html")));
    }
    res.writeHead(200, { "content-type": TYPES[path.extname(f)] || "application/octet-stream" });
    res.end(fs.readFileSync(f));
  });
  return new Promise((ok) => server.listen(0, "127.0.0.1", () => ok(server)));
}

function pagesFromSitemap() {
  const xml = fs.readFileSync(path.join(ROOT, "sitemap.xml"), "utf8");
  const paths = [...xml.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1].replace(SITE, "") || "/");
  return [...paths, "/404.html"];
}

// Tool pages: the "## Tools" section of llms.txt, which the build writes from TOOLS, so new tools are picked up automatically.
function toolPaths() {
  const llms = fs.readFileSync(path.join(ROOT, "llms.txt"), "utf8").split("## Tools")[1].split("\n## ")[0];
  const found = [...llms.matchAll(/\]\((https:\/\/papertopearl\.co\.uk[^)]*)\)/g)].map((m) => m[1].replace(SITE, "") || "/");
  return new Set(found.filter((p) => !["/about", "/privacy"].includes(p)));
}

function checkOutbound(urls) {
  // curl, because it honours proxy settings in cloud runs where Node's fetch does not.
  for (const url of urls) {
    let code = "000";
    try {
      code = execFileSync("curl", ["-sS", "-L", "-o", "/dev/null", "-w", "%{http_code}", "--max-time", "20",
        "-A", "Mozilla/5.0 (link check)", url], { stdio: ["ignore", "pipe", "ignore"] }).toString().trim();
    } catch (e) {
      code = e.stdout?.toString().trim() || "000";
    }
    if (code === "000") warn("outbound", `${url} could not be fetched`);
    else if (Number(code) >= 400) warn("outbound", `${url} returned ${code}`);
  }
}

async function lighthouse(base, pages) {
  // Async, so this process can keep serving pages to Lighthouse while it runs.
  const run = promisify(execFile);
  const chromePath = chromium.executablePath();
  for (const p of pages) {
    let report;
    try {
      const { stdout: out } = await run("npx", ["-y", "lighthouse@13", base + p, "--output=json", "--quiet",
        "--only-categories=performance,accessibility,best-practices,seo", "--form-factor=mobile",
        // GoatCounter would count the run as a visit, and a blocked request can stall Lighthouse for minutes.
        "--blocked-url-patterns=*gc.zgo.at*", "--blocked-url-patterns=*goatcounter.com*", "--max-wait-for-load=20000",
        `--chrome-flags=--headless=new --no-sandbox`],
        { env: { ...process.env, CHROME_PATH: chromePath }, maxBuffer: 64 * 1024 * 1024, timeout: 180000 });
      report = JSON.parse(out);
    } catch (e) {
      warn(p, "Lighthouse could not run, so speed and accessibility scores were not checked");
      continue;
    }
    // The local server is plain http, so "uses HTTPS" always fails here; list any other best-practice misses instead.
    for (const ref of report.categories["best-practices"]?.auditRefs || []) {
      const a = report.audits[ref.id];
      if (ref.weight > 0 && a.score !== null && a.score < 1 && ref.id !== "is-on-https") warn(p, `Lighthouse best practice: ${a.title}`);
    }
    for (const [cat, min] of Object.entries(MIN_SCORES)) {
      const score = report.categories[cat]?.score;
      if (score == null || cat === "best-practices") continue;
      // Local runs have no HTTPS and no real network, so performance and best practices only warn.
      const strict = cat === "accessibility" || cat === "seo";
      if (score < min) (strict ? fail : warn)(p, `Lighthouse ${cat} ${Math.round(score * 100)} (want ${min * 100}+)`);
    }
    if (report.categories.seo?.score < 1) {
      const bad = Object.values(report.audits).filter((a) => a.score === 0 && report.categories.seo.auditRefs.some((r) => r.id === a.id));
      // The local server is not the canonical host, so this one audit is expected to fail here.
      for (const a of bad) if (a.id !== "canonical") warn(p, `Lighthouse SEO: ${a.title}`);
    }
    console.log(`  Lighthouse ${p}: ` + Object.keys(MIN_SCORES).map((c) => `${c} ${Math.round((report.categories[c]?.score ?? 0) * 100)}`).join(", "));
  }
}

async function main() {
  const server = await serve();
  const base = `http://127.0.0.1:${server.address().port}`;
  const pages = pagesFromSitemap();
  const tools = toolPaths();
  const browser = await chromium.launch();
  const outbound = new Set();

  for (const p of pages) {
    const file = resolve(p);
    if (!file) { fail(p, "listed in sitemap.xml but no file exists"); continue; }
    const raw = fs.readFileSync(file, "utf8");

    if (/[–—]/.test(raw)) fail(p, "contains an em or en dash");
    if (tools.has(p) && !/<table[\s>]/.test(raw)) fail(p, "tool page has no <table> of answers in its HTML");

    for (const width of [390, 1280]) {
      const ctx = await browser.newContext({ viewport: { width, height: 900 } });
      const page = await ctx.newPage();
      const errors = [];
      page.on("pageerror", (e) => errors.push(e.message));
      // A failed load from another site (product photos, for example) is not our bug, and cloud runs may block those hosts.
      page.on("console", (m) => {
        if (m.type() !== "error") return;
        const from = m.location()?.url || "";
        if (/^Failed to load resource/.test(m.text()) && from && !from.startsWith(base)) return;
        errors.push(m.text());
      });
      page.on("requestfailed", (r) => { if (r.url().startsWith(base) && !/gc\.zgo|goatcounter/.test(r.url())) errors.push(`failed to load ${r.url()}`); });
      page.on("response", (r) => { if (r.url().startsWith(base) && r.status() >= 400 && r.url() !== base + p) errors.push(`${r.status()} for ${r.url()}`); });
      // GoatCounter is a third-party script; block it so test runs are not counted as visits.
      await page.route(/gc\.zgo\.at|goatcounter\.com/, (r) => r.abort());
      const resp = await page.goto(base + p, { waitUntil: "load" });
      if (!resp || resp.status() !== 200) fail(p, `returned ${resp?.status()}`);
      const real = errors.filter((e) => !/gc\.zgo\.at|goatcounter/.test(e));
      if (real.length) fail(p, `browser errors at ${width}px: ${real.join(" | ")}`);
      if (width === 390) {
        const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
        if (overflow > 1) fail(p, `scrolls sideways by ${overflow}px on a 390px phone`);
      } else {
        const r = await page.evaluate(() => {
          const q = (s) => document.querySelector(s);
          const named = (el) => (el.innerText || el.getAttribute("aria-label") || el.getAttribute("title") ||
            [...el.querySelectorAll("img[alt]")].map((i) => i.alt).join("")).trim().length > 0;
          return {
            h1: document.querySelectorAll("h1").length,
            title: document.title.trim(),
            description: q('meta[name="description"]')?.content?.trim() || "",
            canonical: q('link[rel="canonical"]')?.href || "",
            robots: q('meta[name="robots"]')?.content || "",
            ids: [...document.querySelectorAll("[id]")].map((e) => e.id),
            links: [...document.querySelectorAll("a[href]")].map((a) => ({ href: a.getAttribute("href"), rel: a.rel, named: named(a) })),
            imgsNoSize: [...document.querySelectorAll("img")].filter((i) => !i.getAttribute("width") || !i.getAttribute("height")).map((i) => i.src),
            imgsNoAlt: [...document.querySelectorAll("img")].filter((i) => !i.hasAttribute("alt")).map((i) => i.src),
            unlabelled: [...document.querySelectorAll("input, select, textarea")].filter((el) => el.type !== "hidden" &&
              !(el.labels && el.labels.length) && !el.getAttribute("aria-label") && !el.getAttribute("aria-labelledby")).map((el) => el.outerHTML.slice(0, 80)),
            unnamedButtons: [...document.querySelectorAll("button")].filter((b) => !named(b)).length,
          };
        });
        if (r.h1 !== 1) fail(p, `has ${r.h1} h1 headings (want 1)`);
        if (!r.title) fail(p, "has no title");
        if (!r.description) fail(p, "has no meta description");
        if (p === "/404.html") {
          if (!r.robots.includes("noindex")) fail(p, "404 page is not noindex");
        } else {
          if (!r.canonical) fail(p, "has no canonical link");
          if (!r.robots.includes("max-image-preview:large")) fail(p, "missing robots max-image-preview:large");
        }
        if (r.imgsNoSize.length) fail(p, `images without width and height: ${r.imgsNoSize.join(", ")}`);
        if (r.imgsNoAlt.length) fail(p, `images with no alt attribute: ${r.imgsNoAlt.join(", ")}`);
        if (r.unlabelled.length) fail(p, `form controls with no label: ${r.unlabelled.join(" | ")}`);
        if (r.unnamedButtons) fail(p, `${r.unnamedButtons} button(s) with no text or label`);
        for (const l of r.links) {
          const h = l.href;
          if (!l.named) fail(p, `link with no text: ${h}`);
          if (/^(mailto:|tel:|javascript:)/.test(h)) continue;
          if (h.startsWith("#")) {
            if (h.length > 1 && !r.ids.includes(decodeURIComponent(h.slice(1)))) fail(p, `link to missing anchor ${h}`);
            continue;
          }
          const u = new URL(h, base + p);
          const shop = /amazon\.co\.uk|notonthehighstreet\.com|awin1\.com|linksynergy\.com/.test(u.hostname);
          if (shop) {
            if (/amazon/.test(u.hostname) && !u.search.includes(AMAZON_TAG)) fail(p, `Amazon link without the tag: ${h}`);
            if (/notonthehighstreet/.test(u.hostname) && !u.search.includes(AWIN)) fail(p, `notonthehighstreet link without the Awin tag: ${h}`);
            if (/awin1/.test(u.hostname) && !(u.searchParams.get("a") === "538429" && u.searchParams.get("m") === "18484"))
              fail(p, `Awin product link without our publisher and merchant ids: ${h}`);
            if (/linksynergy/.test(u.hostname) && !(u.searchParams.get("id") === RAKUTEN.id && u.searchParams.get("mid") === RAKUTEN.mid))
              fail(p, `Etsy link without our Rakuten ids: ${h}`);
            if (/etsy\.com/.test(u.hostname)) fail(p, `Etsy link not through Rakuten: ${h}`);
            for (const word of ["sponsored", "nofollow", "noopener"]) if (!l.rel.includes(word)) fail(p, `shop link missing rel ${word}: ${h}`);
            continue;
          }
          const internal = u.origin === base || u.origin === SITE;
          if (internal) {
            const target = resolve(u.pathname);
            if (!target) { fail(p, `broken internal link ${h}`); continue; }
            if (u.hash && target.endsWith(".html")) {
              const html = fs.readFileSync(target, "utf8");
              const id = decodeURIComponent(u.hash.slice(1));
              if (!html.includes(`id="${id}"`)) fail(p, `link to missing anchor ${h}`);
            }
          } else if (/^https?:$/.test(u.protocol)) {
            outbound.add(u.href);
          }
        }
      }
      await ctx.close();
    }
    console.log(`  checked ${p}`);
  }
  // Countdown boxes for other sites (/embed/*): not in the sitemap, so they are checked here.
  const embedDir = path.join(ROOT, "embed");
  for (const f of fs.existsSync(embedDir) ? fs.readdirSync(embedDir).filter((n) => n.endsWith(".html")) : []) {
    const p = "/embed/" + f.replace(/\.html$/, "");
    const raw = fs.readFileSync(path.join(embedDir, f), "utf8");
    if (/[–—]/.test(raw)) fail(p, "contains an em or en dash");
    if (!/<meta name="robots" content="noindex">/.test(raw)) fail(p, "embed page is not noindex");
    if (/<script[^>]+src=/.test(raw)) fail(p, "embed page loads a script file");
    const page = await browser.newPage({ viewport: { width: 300, height: 190 } });
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("response", (r) => { if (r.status() >= 400 && !r.url().endsWith("/favicon.ico")) errors.push(`${r.status()} for ${r.url()}`); });
    await page.goto(base + p, { waitUntil: "load" });
    const r = await page.evaluate(() => ({ n: document.getElementById("n").textContent, rel: document.querySelector("a").rel,
      tall: document.documentElement.scrollHeight, wide: document.documentElement.scrollWidth }));
    if (!/^(Today|\d+ days?)$/.test(r.n)) fail(p, `countdown shows "${r.n}"`);
    if (!r.rel.includes("nofollow")) fail(p, "credit link is not nofollow");
    if (r.tall > 190 || r.wide > 300) fail(p, `does not fit its 300 by 190 box (${r.wide} by ${r.tall})`);
    if (errors.length) fail(p, `browser errors: ${errors.join(" | ")}`);
    await page.close();
    console.log(`  checked ${p}: ${r.n}`);
  }
  await browser.close();

  checkOutbound([...outbound]);
  if (!QUICK) await lighthouse(base, pages.filter((p) => p !== "/404.html"));
  server.close();

  for (const w of warnings) console.log("WARN  " + w);
  for (const f of failures) console.log("FAIL  " + f);
  console.log(failures.length ? `\n${failures.length} problem(s). Fix them before pushing.` : `\nAll checks passed (${warnings.length} warning(s)).`);
  process.exit(failures.length ? 1 : 0);
}

main().catch((e) => { console.error(e); process.exit(1); });
