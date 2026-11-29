// Screenshot the real FirstBell build, step by step, on an iPhone 13 screen.
// Every Supabase/Turnstile request is answered locally from the repo's own
// e2e fixtures (a snapshot of public aggregates) -- nothing touches production
// and nothing is submitted anywhere.
//
//   node capture.mjs <firstbell repo> <out dir>
import { createRequire } from "node:module";
const { chromium, devices } = createRequire(import.meta.url)("playwright");
import { mkdirSync, readFileSync, existsSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const [repo, out] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
const { serve } = await import(join(repo, "apps/form/e2e/serve.mjs"));
const fx = join(repo, "apps/form/e2e/fixtures");
const SUPABASE = "https://aoouuarmgpsvmvmxkzxk.supabase.co";
const site = await serve(join(repo, "apps/form/dist"));
const browser = await chromium.launch();
const ctx = await browser.newContext({ ...devices["iPhone 13"], viewport: { width: 390, height: 844 } });
await ctx.route("**/*", async (route) => {
  const u = new URL(route.request().url());
  if (u.origin === site.url) return route.continue();
  if (u.href.startsWith("https://challenges.cloudflare.com/turnstile/"))
    return route.fulfill({ contentType: "text/javascript", body:
      `window.turnstile={render(el,o){el.textContent="";setTimeout(()=>o.callback("t"),30);return "w"},remove(){},reset(){}};` });
  const cors = { "access-control-allow-origin": "*", "access-control-allow-headers": "content-type", "access-control-allow-methods": "POST, OPTIONS" };
  if (u.origin === SUPABASE && u.pathname.startsWith("/rest/v1/")) {
    const f = join(fx, u.pathname.slice(9) + ".json");
    return route.fulfill({ contentType: "application/json", headers: cors, body: existsSync(f) ? readFileSync(f, "utf8") : "[]" });
  }
  if (u.origin === SUPABASE && u.pathname === "/functions/v1/submit") {
    if (route.request().method() === "OPTIONS") return route.fulfill({ status: 204, headers: cors });
    const bench = JSON.parse(readFileSync(join(fx, "fee_benchmark.json"), "utf8")).find((r) => r.grade === 1 && r.curriculum === "CBSE") ?? null;
    const cov = JSON.parse(readFileSync(join(fx, "coverage.json"), "utf8")).find((r) => r.school_id === "dps-khajaguda");
    return route.fulfill({ contentType: "application/json", headers: cors, body: JSON.stringify({ benchmark: bench, school_n: (cov?.responses ?? 0) + 1 }) });
  }
  return route.abort();
});
const page = await ctx.newPage();
const full = {};
// Prefer realistic answers where a question offers them; otherwise the 2nd option.
const PREFER = ["5% to 10%", "Close, from memory", "School bus", "Yes", "7:30 to 8:00", "4:00 to 4:30",
  "20 to 40 minutes", "30 to 60 minutes", "Good", "Twice a year", "Not at all", "Once", "Yes, clearly",
  "Probably yes", "First come, first served", "Got a seat", "21 to 30", "2 to 3"];
const NUMBERS = { fee_total_inr: "190000", fee_tuition_annual_inr: "150000", first_year_extra_inr: "50000",
  books_uniform_annual_inr: "12000", compulsory_extras_annual_inr: "8000", transport_fee_inr: "42000",
  meal_fee_inr: "18000", extracurricular_annual_inr: "10000" };

async function fillVisible() {
  for (let pass = 0; pass < 3; pass++) {          // branches reveal new questions
    for (const [id, v] of Object.entries(NUMBERS)) {
      const el = page.locator("#" + id);
      if (await el.count() && await el.isVisible() && !(await el.inputValue())) await el.fill(v);
    }
    const sets = page.locator("fieldset");
    const n = await sets.count();
    for (let i = 0; i < n; i++) {
      const fs = sets.nth(i);
      if (!(await fs.isVisible())) continue;
      const radios = fs.locator("input[type=radio]");
      if (await radios.count()) {
        if (await fs.locator("input[type=radio]:checked").count()) continue;
        const labels = await fs.locator("label").allInnerTexts();
        let pick = labels.findIndex((l) => PREFER.some((p) => l.trim().startsWith(p)));
        if (pick < 0) pick = Math.min(1, labels.length - 1);
        await fs.locator("label").nth(pick).click().catch(() => {});
        continue;
      }
      const boxes = fs.locator("input[type=checkbox]");
      if (await boxes.count() && !(await fs.locator("input[type=checkbox]:checked").count())) {
        const k = await boxes.count();
        const legend = (await fs.locator("legend").first().innerText().catch(() => "")) || "";
        const ticks = /seat/i.test(legend) ? [1] : [0, 1, 2, 3].slice(0, Math.min(k, 4));   // one admission route
        for (const j of ticks) await fs.locator("label").nth(j).click().catch(() => {});
        continue;
      }
      const sel = fs.locator("select");
      if (await sel.count() && (await sel.first().inputValue()) === "") {
        const opts = await sel.first().locator("option").allInnerTexts();
        let idx = opts.findIndex((o) => PREFER.some((p) => o.trim().startsWith(p)));
        if (idx < 1) idx = Math.min(2, opts.length - 1);
        await sel.first().selectOption({ index: idx }).catch(() => {});
      }
    }
    await page.waitForTimeout(250);
  }
}

async function snapPage(name) {
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.waitForTimeout(400);
  await page.screenshot({ path: join(out, `vp_${name}.png`) });       // with the sticky bar, as seen
  await page.evaluate(() => {                                             // hide fixed/sticky bars for the long shot
    window.__hidden = [...document.querySelectorAll("body *")].filter((e) => {
      const p = getComputedStyle(e).position; return p === "fixed" || p === "sticky";
    });
    window.__hidden.forEach((e) => e.style.setProperty("visibility", "hidden", "important"));
  });
  await page.screenshot({ path: join(out, `full_${name}.png`), fullPage: true });
  await page.evaluate(() => window.__hidden.forEach((e) => e.style.removeProperty("visibility")));
  full[name] = await page.evaluate(() => [...document.querySelectorAll("legend, h1, h2")]
    .filter((e) => e.offsetParent !== null)
    .map((e) => ({ t: e.innerText.replace(/\s+/g, " ").trim().slice(0, 90),
                   y: Math.round(e.getBoundingClientRect().top + window.scrollY),
                   h: Math.round(e.closest("fieldset")?.getBoundingClientRect().height || 40) })));
  console.log(name, full[name].length, "questions/headings");
}

await page.goto(site.url + "/", { waitUntil: "networkidle" });
await page.getByRole("button", { name: /Add your school/i }).first().click();
await page.fill("#school_search", "khajaguda");
await page.selectOption("#school_id", "dps-khajaguda");
await page.selectOption("#origin_locality", { label: "Kondapur" });
await page.getByText("2026-27 (current)").click();
await page.selectOption("#grade", { label: "Class 1" });
await page.getByText("CBSE", { exact: true }).click();
await page.getByText("My child studies there now").click();
await page.getByText("Two to five years").click();
await snapPage("s1_school");
await page.getByRole("button", { name: "Next" }).click();
await page.waitForTimeout(4500);                        // the "1 of 3 done" toast
await fillVisible();
await snapPage("s2_costs");
await page.getByRole("button", { name: /Answer more questions/ }).click();
await page.waitForTimeout(4500);
await fillVisible();
await snapPage("s3_getting_there");
for (let step = 4; step < 8; step++) {
  const nextBtn = page.getByRole("button", { name: /^(Next|Answer more questions)/ });
  if (!(await nextBtn.count())) break;
  await nextBtn.first().click();
  await page.waitForTimeout(4500);
  await fillVisible();
  await snapPage(`s${step}_page`);
}
const btns = await page.evaluate(() => [...document.querySelectorAll("button")].filter(b => b.offsetParent).map(b => b.innerText.trim()).filter(Boolean));
console.log("buttons now:", btns.join(" | "));
const toReview = page.getByRole("button", { name: /Check and send|Review|Send my|Finish|Done/ });
if (await toReview.count()) { await toReview.first().click(); await page.waitForTimeout(800); }
await page.getByRole("button", { name: "Send", exact: true }).waitFor({ timeout: 8000 });
await snapPage("s9_review");
await page.getByRole("button", { name: "Send", exact: true }).click();
await page.getByRole("heading", { name: /Thank you/ }).waitFor();
await snapPage("s10_thanks");
writeFileSync(join(out, "full_anchors.json"), JSON.stringify(full, null, 1));
await browser.close(); site.server.close();
