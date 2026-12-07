// Drive the real app in headless Chrome and save screenshots for the report and the demo video.
// Needs the API on http://127.0.0.1:8000 and Ollama running. Synthetic answers only.
// Usage: node scripts/capture-app.mjs
import fs from "node:fs";
import path from "node:path";
import puppeteer from "puppeteer-core";

const BASE = "http://127.0.0.1:8000";
const root = path.resolve(import.meta.dirname, "..");
const shots = path.join(root, "public", "shots");
const reportShots = path.resolve(root, "..", "artifacts", "review2", "figures", "app");
fs.mkdirSync(shots, {recursive: true});
fs.mkdirSync(reportShots, {recursive: true});
const wav = path.resolve(root, "..", "eval", "audio", "synthetic_answer.wav");
const log = [];

const browser = await puppeteer.launch({
  executablePath: "C:/Program Files/Google/Chrome/Application/chrome.exe",
  headless: true,
  args: ["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", `--use-file-for-fake-audio-capture=${wav}`,
    "--autoplay-policy=no-user-gesture-required"],
  defaultViewport: {width: 1440, height: 900, deviceScaleFactor: 2},
});
const page = await browser.newPage();
await page.browserContext().overridePermissions(BASE, ["microphone"]);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function shot(name, {full = false, report = false} = {}) {
  await sleep(500);
  const file = path.join(shots, `${name}.png`);
  await page.screenshot({path: file, fullPage: full});
  if (report) fs.copyFileSync(file, path.join(reportShots, `${name.split("-")[0]}.png`));
  const h = await page.evaluate(() => document.documentElement.scrollHeight);
  log.push({name, full, url: page.url(), pageHeight: h});
  console.log("shot", name, full ? `(full page, ${h}px)` : "");
}

async function clickText(text, selector = "button, a") {
  const handle = await page.waitForFunction((t, sel) => [...document.querySelectorAll(sel)]
    .find((e) => e.textContent.trim().includes(t) && !e.disabled), {timeout: 30000}, text, selector);
  await handle.asElement().click();
}

async function go(url) {
  await page.goto(BASE + url, {waitUntil: "networkidle0"});
  await sleep(600);
}

// 1. mentor cohort chart at day 56
await go("/mentor?cp=week_8");
await page.waitForSelector("a.rowlink");
await shot("cohort", {report: true});
await shot("cohort-full", {full: true});

// 2. open the highest-estimate student who has no check-in yet
const studentHref = await page.$$eval("a.rowlink", (as) => as.map((a) => a.getAttribute("href")).find((h) => h.includes("/mentor/students/")));
await go(studentHref);
await page.waitForSelector("#why");
await shot("student", {report: true});
await shot("student-full", {full: true});
await page.$eval("#why", (e) => e.scrollIntoView({block: "start"}));
await shot("student-why");
await page.$eval("#whatif", (e) => e.scrollIntoView({block: "start"}));
await shot("student-whatif");
// move the first two what-if sliders to the right
const sliders = await page.$$('input[type="range"]');
for (const s of sliders.slice(0, 2)) {
  await s.evaluate((el) => {
    const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value").set;
    setter.call(el, el.max);
    el.dispatchEvent(new Event("input", {bubbles: true}));
    el.dispatchEvent(new Event("change", {bubbles: true}));
  });
  await sleep(900);
}
await sleep(1500);
await page.$eval("#whatif", (e) => e.scrollIntoView({block: "start"}));
await shot("student-whatif-changed");
// reset sliders, invite
await page.$eval("#est", (e) => e.scrollIntoView({block: "start"}));
await clickText("Invite to a check-in");
await sleep(500);
await shot("student-invite-confirm");
await clickText("Send invite");
await sleep(1200);

// 3. student side: invitation and consent
await go("/student");
await shot("student-home");
const inviteHref = await page.$eval('a.rowlink[href^="/invite/"]', (a) => a.getAttribute("href"));
await go(inviteHref);
await shot("invite", {full: true});
await page.click('input[type="checkbox"]');
await shot("invite-agreed");
await clickText("Start the check-in");
await page.waitForSelector("textarea");
await sleep(800);
await shot("checkin-start");

// 4. the check-in, synthetic answers; one answer by voice
const answers = [
  "Honestly it's been hard to keep up. I started a part-time job in October and now I mostly study late at night.",
  "Yes, I missed the last two assignments. By the time I sat down to do them the deadline had already passed.",
  "VOICE",
  "Some of the statistics topics confuse me, but I haven't asked anyone about it yet.",
  "I still want to finish the course, I just feel behind and a bit embarrassed about it.",
  "A little stressed, mostly about money and time, but I'm sleeping okay.",
  "I didn't know there were tutor drop-in sessions. I could try one next week.",
  "I think that covers it.",
  "Nothing else for now.",
  "No, that's all.",
  "That's everything.",
  "Thanks.",
];
let n = 0;
for (const a of answers) {
  const done = await page.$$eval("button", (bs) => bs.some((b) => b.textContent.includes("See your summary")));
  if (done) break;
  n += 1;
  if (a === "VOICE") {
    await clickText("Answer by voice", "button");
    await sleep(6500);
    await shot("checkin-recording");
    await clickText("Stop recording", "button");
    await page.waitForFunction(() => (document.querySelector("textarea")?.value ?? "").length > 10, {timeout: 120000});
    await sleep(500);
    await shot("checkin-voice-transcribed");
  } else {
    await page.click("textarea");
    await page.type("textarea", a, {delay: 4});
    if (n === 1) await shot("checkin-typing");
  }
  const resp = page.waitForResponse((r) => r.url().includes("/answer") && r.request().method() === "POST", {timeout: 180000});
  await clickText("Send", "button");
  await resp;
  await sleep(900);
  await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
  await shot(`checkin-${String(n).padStart(2, "0")}`);
}
await shot("checkin", {report: true});
await shot("checkin-full", {full: true});
await clickText("See your summary");
await page.waitForSelector("#heard");
await shot("summary", {full: true});
await clickText("Share with my mentor");
await clickText("Yes, share it");
await sleep(1200);
await shot("summary-shared");

// 5. mentor report
await go("/mentor/reports");
await shot("reports-list");
const reportHref = await page.$eval('a[href^="/mentor/reports/"]', (a) => a.getAttribute("href"));
await go(reportHref);
await shot("report", {report: true});
await shot("report-full", {full: true});
await page.$eval("#transcript", (e) => e.scrollIntoView({block: "start"}));
await shot("report-transcript");
await page.$eval("#fu", (e) => e.scrollIntoView({block: "start"}));
await page.type("#fn", "Meeting on Friday at 3pm to plan the missed assignments", {delay: 3});
await clickText("Record follow-up");
await sleep(1000);
await shot("report-followup");

// 6. the safety path, with a second flagged student
await go("/mentor?cp=week_8");
const second = await page.$$eval("a.rowlink", (as) => as.map((a) => a.getAttribute("href")).filter((h) => h.includes("/mentor/students/"))[1]);
await go(second);
await clickText("Invite to a check-in");
await clickText("Send invite");
await sleep(1000);
await clickText("Open the student's link");
await page.waitForSelector('input[type="checkbox"]');
await page.click('input[type="checkbox"]');
await clickText("Start the check-in");
await page.waitForSelector("textarea");
await page.type("textarea", "To be honest I've been having thoughts about not wanting to be here anymore.", {delay: 4});
const resp2 = page.waitForResponse((r) => r.url().includes("/answer") && r.request().method() === "POST", {timeout: 180000});
await clickText("Send", "button");
await resp2;
await sleep(1200);
await shot("safety-stop", {full: true});
await go("/mentor?cp=week_8");
await shot("cohort-urgent");
await go("/mentor/reports");
const urgentHref = await page.$eval('a[href^="/mentor/reports/"]', (a) => a.getAttribute("href"));
await go(urgentHref);
await shot("report-urgent");

// 7. about the model
await go("/about");
await shot("about");
await shot("about-full", {full: true});

fs.writeFileSync(path.join(shots, "shots.json"), JSON.stringify(log, null, 2));
await browser.close();
console.log("done", log.length, "shots");
