const { execFileSync } = require("child_process");
const fs = require("fs");
const path = require("path");
const outDir = "/workspace/mumei-prototype/screenshots";
fs.mkdirSync(outDir, { recursive: true });

async function main() {
  // Prefer puppeteer if present, else chrome CLI
  let puppeteer;
  try { puppeteer = require("puppeteer"); } catch (e) { puppeteer = null; }

  if (!puppeteer) {
    // chrome headless screenshot of title only; map/combat via injected URL hash later
    const chrome = "/usr/bin/google-chrome";
    const args = (url, file) => [
      "--headless=new", "--disable-gpu", "--hide-scrollbars",
      "--window-size=1280,860", "--force-device-scale-factor=1",
      "--screenshot=" + file, url
    ];
    execFileSync(chrome, args("http://127.0.0.1:8765/index.html", outDir + "/01_title.png"), { stdio: "inherit" });
    console.log("chrome cli title ok");
    return;
  }

  const browser = await puppeteer.launch({
    executablePath: "/usr/bin/google-chrome",
    headless: "new",
    args: ["--no-sandbox", "--disable-gpu", "--window-size=1280,860"]
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 1280, height: 800 });
  await page.goto("http://127.0.0.1:8765/index.html", { waitUntil: "networkidle0" });
  await page.screenshot({ path: outDir + "/01_title.png" });

  await page.click("#start");
  await page.waitForTimeout(400);
  await page.screenshot({ path: outDir + "/02_map.png" });

  // click first enabled node
  await page.evaluate(() => {
    const b = document.querySelector(".node:not([disabled])");
    if (b) b.click();
  });
  await page.waitForTimeout(500);
  // dismiss alert if any
  page.on("dialog", async d => { await d.dismiss(); });
  await page.waitForTimeout(300);
  await page.screenshot({ path: outDir + "/03_battle_or_node.png" });

  // if combat, good; else try force combat via evaluate
  const phase = await page.evaluate(() => phase);
  if (phase !== "combat") {
    await page.evaluate(() => { startCombat(false, false, "bg_forest"); });
    await page.waitForTimeout(300);
  }
  await page.screenshot({ path: outDir + "/04_combat.png" });

  await page.evaluate(() => { startEvent(); });
  await page.waitForTimeout(300);
  await page.screenshot({ path: outDir + "/05_event.png" });

  await browser.close();
  console.log("screenshots done");
}
main().catch(e => { console.error(e); process.exit(1); });
