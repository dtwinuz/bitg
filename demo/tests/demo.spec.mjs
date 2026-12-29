// SPDX-FileCopyrightText: 2026 dtwinuz and bitg contributors
//
// SPDX-License-Identifier: MIT OR Apache-2.0

import { expect, test } from "@playwright/test";

const PAGES = {
  home: "#todayN", try: "#result .w", text: "#convOut", keys: "#hk-old", rules: '.sw[data-k="english_guard"]', kb: "#p-kb",
  apps: "#apps li", ex: "#rulesList li", news: "#timeline .ver", fb: "#fbForm", about: "#ver",
};

// namuna matnlar yadro yuklangach yoziladi: sinovdagi kiritish ulardan keyin bo'lsin
const ready = (page) => page.waitForFunction(() => document.querySelector("#convOut").value && document.querySelector("#result .w"));

let errors;
test.beforeEach(async ({ page }) => {
  errors = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(String(e)));
});
test.afterEach(() => expect(errors).toEqual([]));

for (const [p, sel] of Object.entries(PAGES)) {
  test(`#/${p} ochiladi va to'la`, async ({ page }) => {
    await page.goto(`./#/${p}`);
    await expect(page.locator(`#p-${p}`)).toHaveClass(/\bon\b/);
    await expect(page.locator(sel).first()).toBeVisible();
    await expect(page.locator(".demo-pill")).toContainText("Demo");
  });
}

test("haqiqiy yadro: eski yozuv yangi alifboga, inglizcha tegilmaydi", async ({ page }) => {
  await page.goto("./#/try");
  await ready(page);
  await page.fill("#input", "O'zbekiston shaharlari: Toshkent. Please check the schedule, keyin choy ichamiz");
  await expect(page.locator("#result")).toHaveText("Özbekiston şaharlari: Toşkent. Please check the schedule, keyin çoy içamiz");
});

test("lug'at: qo'shish xotirada ishlaydi va qayta yuklanganda tiklanadi", async ({ page }) => {
  await page.goto("./#/ex");
  await ready(page);
  const n = await page.locator("#rulesList li").count();
  await page.fill("#exInput", "Shahrisabz");
  await page.dispatchEvent("#exInput", "input");
  await page.click("#exAdd");
  await expect(page.locator("#rulesList li")).toHaveCount(n + 1);
  await page.reload();
  await ready(page);
  await expect(page.locator("#rulesList li")).toHaveCount(n);
});

test("matn: yangi -> eski va kirill", async ({ page }) => {
  await page.goto("./#/text");
  await ready(page);
  await page.fill("#convIn", "Шаҳар чиройли");
  await expect(page.locator("#convOut")).toHaveValue("Şahar çiroyli");
  await page.click('#dir [data-v="old"]');
  await page.fill("#convIn", "Özbekiston");
  await expect(page.locator("#convOut")).toHaveValue("Oʻzbekiston");
});

test("belgilab o'girish: ikkala tugma ko'rinadi, o'zi tanlagan birikma yoziladi", async ({ page }) => {
  await page.goto("./#/keys");
  await ready(page);
  await expect(page.locator("#hk-new .flow > b")).toHaveText("şahar");
  await expect(page.locator("#hk-old .flow > b")).toHaveText("shahar");
  await expect(page.locator("#hkState")).toHaveText("Ishlaydi");
  await expect(page.locator("#hkOldState")).toHaveText("Ishlaydi");
  await page.click("#hotkeyOldKeys [data-rec]");
  await page.keyboard.press("q");
  await expect(page.locator("#hotkeyOldKeys [data-rec]")).toHaveText("Tugmalarni bosing…");
  await page.keyboard.press("Control+Alt+K");
  await expect(page.locator("#caps-old kbd")).toHaveText(["Ctrl", "Alt", "K"]);
  // bitta birikma ikkala tugmaga berilmaydi
  await page.click("#hotkeyKeys [data-rec]");
  await page.keyboard.press("Control+Alt+K");
  await expect(page.locator("#caps-new kbd")).toHaveText(["Ctrl", "Shift", "Y"]);
  await page.click("#hotkeyKeys [data-rec]");
  await page.keyboard.press("Escape");
  await expect(page.locator("#hotkeyKeys [data-rec]")).toHaveText("Boshqa…");
  await page.click('#hotkeyOldKeys [data-v=""]');
  await expect(page.locator("#hkOldState")).toHaveText("O'chiq");
});

test("izoh tugmasi batafsil matnni ochadi va yopadi", async ({ page }) => {
  await page.goto("./#/rules");
  await ready(page);
  const b = page.locator('[aria-controls="l-ra-m"]');
  await expect(page.locator("#l-ra-m")).toBeHidden();
  await b.click();
  await expect(page.locator("#l-ra-m")).toBeVisible();
  await expect(b).toHaveAttribute("aria-expanded", "true");
  await b.click();
  await expect(page.locator("#l-ra-m")).toBeHidden();
});

test("yangilanish: eng yangisi birdaniga taklif qilinadi, versiyani tanlasa bo'ladi", async ({ page }) => {
  await page.goto("./#/news");
  await ready(page);
  await page.evaluate(() => {
    const v = (version) => ({ version, date: "2026-12-29", notes: ["Qayd " + version], size: 6451200, page: "" });
    window.__sent = [];
    const post = window.ipc.postMessage;
    window.ipc.postMessage = (b) => { window.__sent.push(JSON.parse(b)); post(b); };
    window.bitg.recv({ kind: "update", state: "available", update: { ...v("9.2.0"), versions: [v("9.2.0"), v("9.1.0"), v("9.0.0")] } });
  });
  await expect(page.locator("#updBtn")).toHaveText("v9.2.0 ga o'tish");
  await expect(page.locator("#updVers button")).toHaveCount(3);
  await page.click('#updVers [data-v="9.1.0"]');
  await expect(page.locator("#updBtn")).toHaveText("v9.1.0 ga o'tish");
  await expect(page.locator("#updNotes")).toHaveText("Qayd 9.1.0");
  await page.click("#updBtn");
  const sent = await page.evaluate(() => window.__sent.filter((m) => m.cmd === "install_update"));
  expect(sent).toEqual([{ cmd: "install_update", version: "9.1.0" }]);
});

test("xabar berish: yuboriladi va chipta raqami chiqadi", async ({ page }) => {
  await page.goto("./#/fb");
  await ready(page);
  await page.click('#fbType [data-v="idea"]');
  await page.fill("#fbText", "Mac uchun ham shunday oyna bo'lsa yaxshi bo'lardi.");
  await page.click("#fbSend");
  await expect(page.locator("#fbTicket")).toHaveText(/^DM-/);
});

test("hash havola menyu bilan sinxron", async ({ page }) => {
  await page.goto("./#/home");
  await page.click('nav button[data-page="news"]');
  await expect(page).toHaveURL(/#\/news$/);
  await page.goto("./#/kb");
  await expect(page.locator("#p-kb")).toHaveClass(/\bon\b/);
});
