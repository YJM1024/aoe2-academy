import { test, expect } from "@playwright/test";
test("路线、预算、局间调整、终局与撤销", async ({ page }) => {
  const button = (name: string) =>
    page.getByRole("button", { name, exact: true });
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto("/");
  await button("备战沙盘").click();
  await expect(button("3v3")).toHaveAttribute("aria-pressed", "true");
  await button("4v4").click();
  await button("确认新建").click();
  await expect(button("4v4")).toHaveAttribute("aria-pressed", "true");
  await button("对方前压").click();
  await expect(page.getByLabel("对方动向")).toHaveValue("pressure");
  await button("我方4").click();
  const map = page.getByRole("img", { name: "分工路线示意图" });
  const marker = map.locator("circle").nth(6);
  const old = await marker.getAttribute("cx");
  await map.click({ position: { x: 100, y: 95 } });
  await expect(marker).not.toHaveAttribute("cx", old!);
  await button("比赛复盘").click();
  await button("备战沙盘").click();
  await expect(marker).not.toHaveAttribute("cx", old!);
  await page.getByText("双方阵容、文明、职责与资源预算").click();
  await page.getByLabel("我方1投入").fill("101");
  await button("校验预案").click();
  await expect(page.getByText(/不能超过本人的有效预算/)).toBeVisible();
  await expect(button("记录我方胜")).toHaveCount(0);
  await button("放弃更改").click();
  await page.getByText("双方阵容、文明、职责与资源预算").click();
  await page.screenshot({ path: "../outputs/web-prep.png", fullPage: true });
  await button("记录我方胜").click();
  await expect(page.getByText("第 2 局", { exact: true })).toBeVisible();
  await expect(page.getByLabel("对方动向")).toHaveValue("unknown");
  await button("记录我方胜").click();
  await expect(page.getByText(/系列赛已结束 · 我方/)).toBeVisible();
  await button("撤销上一局").click();
  await expect(page.getByText("第 2 局", { exact: true })).toBeVisible();
  await button("记录对方胜").click();
  await expect(page.getByText("第 3 局", { exact: true })).toBeVisible();
  expect(errors).toEqual([]);
});
test("小屏 1v1 与 BO1 的终局限制", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  const button = (name: string) =>
    page.getByRole("button", { name, exact: true });
  await button("备战沙盘").click();
  await button("1v1").click();
  await button("确认新建").click();
  await expect(button("1v1")).toHaveAttribute("aria-pressed", "true");
  await page.getByLabel("系列赛局制").selectOption("1");
  await expect(page.getByText("BO1", { exact: true }).first()).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(
    390,
  );
  await button("记录对方胜").click();
  await expect(page.getByText(/系列赛已结束 · 对方/)).toBeVisible();
  await expect(button("记录我方胜")).toHaveCount(0);
});
