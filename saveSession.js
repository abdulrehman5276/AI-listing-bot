import { chromium } from "playwright";

(async () => {
  const browser = await chromium.launch({ headless: false });
  const context = await browser.newContext();
  const page = await context.newPage();

  await page.goto(
    "https://sellercenter.daraz.pk/apps/seller/login?login=1"
  );

  console.log("Login manually in the opened browser.");
  console.log("After login completes, press ENTER here...");

  process.stdin.once("data", async () => {
    await context.storageState({ path: "daraz-session.json" });
    console.log("Session saved successfully!");
    await browser.close();
    process.exit();
  });
})();