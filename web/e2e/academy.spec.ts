import { test, expect } from "@playwright/test";
test("词条到两局盲答、关闭保存和删除记录", async ({ page }) => {
  const button = (name: string) =>
    page.getByRole("button", { name, exact: true });
  await page.goto("/");
  await button("知识学院").click();
  await expect(page.getByText("反例", { exact: true })).toBeVisible();
  await button("在此设备记住进度").click();
  await button("开始异局练习").click();
  const first = page.getByRole("button", { name: "选项 A" });
  await expect(first).toBeVisible();
  const before = await first.textContent();
  await expect(page.getByText(/参考选择/)).toHaveCount(0);
  await expect(page.getByText("反例", { exact: true })).toHaveCount(0);
  await first.click();
  await button("提交判断").click();
  await expect(page.getByText(/参考选择/)).toBeVisible();
  await button("换一局练习").click();
  await expect(first).not.toHaveText(before!);
  await first.click();
  await button("提交判断").click();
  await button("换一局练习").click();
  await expect(page.getByText("已完成全部异局练习")).toBeVisible();
  await page.reload();
  await button("知识学院").click();
  await expect(page.getByText(/本版已练 2/)).toBeVisible();
  await button("学习记录").click();
  await button("清空进度并关闭保存").click();
  await expect(page.getByText(/本版已练 0/)).toBeVisible();
  await expect
    .poll(() =>
      page.evaluate(() => localStorage.getItem("academy/learning/history/1")),
    )
    .toBeNull();
  await button("回到本局建造指令").click();
  await expect(page.getByRole("slider")).toHaveValue("45000");
});
