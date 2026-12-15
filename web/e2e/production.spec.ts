import { test, expect, type Page } from "@playwright/test";
import { preciseClock } from "../src/data";
import type { ProductionPage } from "../src/productionData";
import { sourceRow } from "../src/review";

const entry = (page: Page) =>
  page.getByRole("button", { name: "生产记录", exact: true });
const slider = (page: Page) => page.getByRole("slider", { name: "比赛进度" });

test("演示局不开放生产观测", async ({ page }) => {
  await page.goto("/");
  await expect(
    page.getByRole("button", { name: "查看事件详情" }),
  ).toBeVisible();
  await expect(entry(page)).toHaveCount(0);
});

test("全图观测按玩家查进度、倒查完工，核对失败可重试", async ({ page }) => {
  test.skip(!process.env.AOE_PLAYBACK_KOTD4);
  await page.goto("http://127.0.0.1:18911");
  await page.getByLabel("搜索事件").fill("双靶场");
  await page
    .getByRole("button", { name: /15:29 双靶场/ })
    .first()
    .click();
  await expect(slider(page)).toHaveValue("929995");
  const kind = page.getByLabel("筛选生产类型");
  const side = page.getByLabel("筛选生产玩家");
  await expect(kind).toHaveCount(0);
  await page.route(
    "**/api/production?*",
    (route) => route.fulfill({ status: 503 }),
    { times: 1 },
  );
  await entry(page).click();
  await expect(side).toBeVisible();
  await expect(page.getByText("无法核对本局生产记录。")).toBeVisible();
  await page.getByRole("button", { name: "重试", exact: true }).click();
  await expect(page.getByText("截至 15:29.995")).toBeVisible();
  await side.selectOption("2");
  await kind.selectOption("progress");
  await expect(page.getByText("最新在前 · 1052 条")).toBeVisible();
  await expect(
    page.getByText(/对象 2737 · 建筑类型 87 · 任务 4 · 读数/).first(),
  ).toBeVisible();
  await expect(page.getByText("entities 第 1623311 行")).toBeVisible();
  await expect(page.getByText("entities 第 1625149 行")).toHaveCount(0);
  await page.getByRole("button", { name: "下一页", exact: true }).click();
  await expect(page.getByText("21–40", { exact: true })).toBeVisible();
  await kind.selectOption("building");
  await page
    .getByRole("button", { name: "定位生产记录 events 第 1468 行 15:20.995" })
    .click();
  await expect(slider(page)).toHaveValue("920995");
  await expect(page.getByText("截至 15:20.995")).toBeVisible();
  await expect(page.getByText("events 第 1521 行")).toHaveCount(0);
  await expect(side).toHaveValue("2");
  await kind.selectOption("queue");
  await expect(page.getByText("截至此刻没有符合条件的记录。")).toBeVisible();
  await side.selectOption("unknown");
  await expect(page.getByText("批量排队指令").first()).toBeVisible();
});

test("普通录像只给下令，窄屏仍可定位原始行", async ({ page }) => {
  test.skip(!process.env.ACADEMY_E2E_ZIP);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("http://127.0.0.1:18912");
  await slider(page).press("End");
  const response = page.waitForResponse(
    (r) => new URL(r.url()).pathname === "/api/production",
  );
  await entry(page).click();
  const records: ProductionPage = await (await response).json();
  expect(records.source).toBe("commands");
  expect(records.items.length).toBeGreaterThan(1);
  expect(
    records.items.every(
      (r) => r.Source === "commands" && r.Kind.endsWith("_order"),
    ),
  ).toBe(true);
  await expect(
    page.getByText("仅有下令记录，执行结果与队列内容未知。"),
  ).toBeVisible();
  await expect(
    page.getByLabel("筛选生产类型").locator("option[value=progress]"),
  ).toHaveCount(0);
  const r = records.items.at(-1)!;
  await page
    .getByRole("button", {
      name: "定位生产记录 " + sourceRow(r) + " " + preciseClock(r.At),
    })
    .click();
  await expect(slider(page)).toHaveValue(String(r.At));
  await expect(page.getByText("截至 " + preciseClock(r.At))).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(
    390,
  );
});
