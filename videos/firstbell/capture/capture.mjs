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
const boxes = {};
const anchors = {};
const anchor = async (page_, name, text) => {
  anchors[name] = await page_.getByText(text).first().evaluate((el) => el.getBoundingClientRect().top + window.scrollY);
};
let n = 0;
// shot(name, taps): screenshot the viewport and record where each tap target
// sits on it (CSS px, iPhone 13 = 390x844), so the video taps the real button.
const shot = async (name, taps = []) => {
  await page.waitForTimeout(400);
  const key = `${String(++n).padStart(2, "0")}_${name}`;
  await page.screenshot({ path: join(out, key + ".png") });
  boxes[key] = [];
  for (const t of taps) {
    const b = await t.boundingBox();
    boxes[key].push(b && { x: b.x, y: b.y, w: b.width, h: b.height });
  }
  console.log(key, JSON.stringify(boxes[key]));
};
const center = (loc) => loc.evaluate((el) => el.scrollIntoView({ block: "center" }));
const top = () => page.evaluate(() => window.scrollTo(0, 0));

await page.goto(site.url + "/", { waitUntil: "networkidle" });
const add = page.getByRole("button", { name: /Add your school/i }).first();
await shot("home", [add]);
await add.click(); await top();
await shot("form_start", [page.locator("#school_search")]);
await page.fill("#school_search", "khajaguda");
await shot("school_search", [page.locator("#school_search"), page.locator("#school_id")]);
await page.selectOption("#school_id", "dps-khajaguda");
await page.selectOption("#origin_locality", { label: "Kondapur" });
await center(page.locator("#school_id"));
await shot("area", [page.locator("#school_id"), page.locator("#origin_locality")]);
await page.getByText("2026-27 (current)").click();
await page.selectOption("#grade", { label: "Class 1" });
await page.getByText("CBSE", { exact: true }).click();
await center(page.locator("#grade"));
await shot("year_class_board", [page.getByText("2026-27 (current)"), page.locator("#grade"), page.getByText("CBSE", { exact: true })]);
await page.getByText("My child studies there now").click();
await page.getByText("Two to five years").click();
await center(page.getByText("My child studies there now"));
const next = page.getByRole("button", { name: "Next" });
await shot("relationship", [page.getByText("My child studies there now"), page.getByText("Two to five years"), next]);
await next.click();
await page.waitForTimeout(4500);              // let the "1 of 3 done" toast go
await page.locator("#fee_total_inr").fill("190000");
await top();
await shot("fee_amount", [page.locator("#fee_total_inr")]);
await page.getByText("Close, from memory").click();
await center(page.getByText("Close, from memory"));
const sendNow = page.getByRole("button", { name: /Send my fee now/ });
await shot("fee_sure", [page.getByText("Close, from memory"), sendNow]);
await sendNow.click();
const send = page.getByRole("button", { name: "Send", exact: true });
await send.waitFor(); await top();
await shot("review", [send]);
await send.click();
await page.getByRole("heading", { name: /Thank you/ }).waitFor(); await top();
await shot("thanks", [page.getByText("That is about the middle."), page.getByText("Send to your class group")]);
const chan = page.getByText("Follow the updates channel");
await center(chan);
await shot("thanks_channel", [chan, page.getByText("Send to your class group")]);
page.on("dialog", (d) => d.accept());
await page.goto(site.url + "/results", { waitUntil: "networkidle" });
await shot("results");
await page.screenshot({ path: join(out, "full_results.png"), fullPage: true });
const tile = page.locator(".topictile").first();
await center(tile);
await shot("results_tiles", [tile]);
await tile.click();
await page.locator("#topicpanel").waitFor();
await center(page.locator("#topicpanel"));
await shot("results_panel", [page.locator("#topicpanel")]);
await page.screenshot({ path: join(out, "full_results_open.png"), fullPage: true });
for (const [k, t] of [["res_top", "What do parents pay?"], ["res_beyond", "Beyond the fee"], ["res_9in10", "9 in 10"],
                      ["res_explore", "Explore what parents shared"], ["res_feerise", "The rise parents saw this year"], ["res_bus", "When the bus picks up"]])
  await anchor(page, k, t);
await page.goto(site.url + "/schools", { waitUntil: "networkidle" });
await page.fill("#dir_search", "kondapur");
await page.waitForTimeout(500);
await shot("schools");
await page.screenshot({ path: join(out, "full_schools.png"), fullPage: true });
anchors.sch_search = await page.locator("#dir_search").evaluate((el) => el.getBoundingClientRect().top + window.scrollY);
for (const [k, t] of [["sch_publish", "Schools that publish their own fees"], ["sch_chirec", "CHIREC International School"],
                      ["sch_report", "2 so far; needs 3 from one"], ["sch_others", "All other schools"]])
  await anchor(page, k, t);
writeFileSync(join(out, "boxes.json"), JSON.stringify(boxes, null, 1));
writeFileSync(join(out, "anchors.json"), JSON.stringify(anchors, null, 1));
await browser.close(); site.server.close();
