import { test, expect } from "@playwright/test";
test("演示、地图、标注、查证和回放控制", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  const button = (name: string) =>
    page.getByRole("button", { name, exact: true });
  await page.goto("/");
  await expect(page.getByText("双靶场接续出兵").first()).toBeVisible();
  await expect(page.getByText("封建时代").first()).toBeVisible();
  await expect
    .poll(() =>
      page
        .locator("canvas")
        .first()
        .evaluate((n: HTMLCanvasElement) => {
          const ctx = n.getContext("2d")!;
          const pixels = ctx.getImageData(0, 0, n.width, n.height).data;
          const colors = new Set<number>();
          for (let i = 0; i < pixels.length; i += 3200)
            colors.add(pixels[i] * 256 + pixels[i + 1]);
          return colors.size;
        }),
    )
    .toBeGreaterThan(60);
  await page.screenshot({ path: "../outputs/web-desktop.png" });
  await button("放大").click();
  await button("重置视角").click();
  await button("AR 标注").click();
  await expect(button("AR 标注")).toHaveAttribute("aria-pressed", "false");
  await button("AR 标注").click();
  await page
    .locator("canvas")
    .first()
    .click({ position: { x: 100, y: 123 } });
  await expect(page.getByText("个人标记")).toBeVisible();
  await button("清除标记").click();
  await button("下一条").click();
  await expect(page.getByRole("slider")).toHaveValue("1005000");
  await button("查看事件详情").click();
  await expect(button("回到事件")).toBeVisible();
  await button("返回战术事件").click();
  await page.getByRole("textbox").fill("双靶场");
  await expect(page.getByText(/排序 · 1 条/)).toBeVisible();
  await button("播放").click();
  await expect
    .poll(() => page.getByRole("slider").inputValue())
    .not.toBe("1005000");
  await button("暂停").click();
  await button("全局统计").click();
  await expect(page.getByText("教学脚本 · 各类事件数量").first()).toBeVisible();
  expect(errors).toEqual([]);
});
test("手机尺寸与触屏布局", async ({ browser }) => {
  const page = await browser.newPage({
    viewport: { width: 390, height: 844 },
    isMobile: true,
    hasTouch: true,
  });
  await page.goto("/");
  await page.getByRole("button", { name: "下一条" }).tap();
  await expect(page.getByRole("slider")).toHaveValue("1005000");
  await expect(page.getByText("封建时代").first()).toBeVisible();
  await page.screenshot({ path: "../outputs/web-mobile.png", fullPage: true });
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(
    390,
  );
  await page.close();
});
test("SAGE 全图双靶场在同一观测时刻标距", async ({ page }) => {
  test.skip(!process.env.AOE_PLAYBACK_KOTD4);
  await page.goto("http://127.0.0.1:18911");
  await page.getByRole("textbox").fill("双靶场");
  await page
    .getByRole("button", { name: /15:29 双靶场/ })
    .first()
    .click();
  await expect(page.getByText(/间距 5.8 格/)).toBeVisible();
  await expect(page.getByRole("slider")).toHaveValue("929995");
  await page.screenshot({ path: "../outputs/web-sage.png" });
  await page.getByRole("button", { name: "查看事件详情" }).click();
  await expect(page.getByText(/证据截止/)).toBeVisible();
});
test("普通录像 ZIP 显示开局地形与指令落点，不请求当前实体", async ({
  page,
}) => {
  test.skip(!process.env.ACADEMY_E2E_ZIP);
  const frames: string[] = [];
  page.on("request", (r) => {
    if (new URL(r.url()).pathname === "/api/frame") frames.push(r.url());
  });
  await page.goto("http://127.0.0.1:18912");
  await expect(page.getByText("指令坐标图")).toBeVisible();
  await expect(page.locator("canvas")).toHaveCount(0);
  await expect(page.getByRole("button", { name: "实时数据" })).toHaveCount(0);
  await expect(
    page.getByText(/开局 \d+ × \d+ · 仅下令，未确认执行/),
  ).toBeVisible();
  const layer = page.getByLabel("开局底图");
  const paths = page.locator('g[aria-label="开局静态地形"] path');
  await expect(layer).toHaveValue("base");
  await expect(paths.first()).toBeVisible();
  const firstPath = await paths.first().getAttribute("d");
  await layer.selectOption("height");
  await expect(paths.first()).toBeVisible();
  await layer.selectOption("plain");
  await expect(paths).toHaveCount(0);
  await layer.selectOption("base");
  await page.locator('svg[aria-label="建造指令落点"]').hover();
  await expect(page.getByText(/地形 ID \d+ · 高度 \d+/)).toBeVisible();
  await page.screenshot({ path: "../outputs/web-orders.png" });
  await page.getByRole("textbox").fill("建造指令");
  await page
    .getByRole("button", { name: /建造指令/ })
    .nth(4)
    .click();
  await expect(
    page.locator('svg[aria-label="建造指令落点"] circle').first(),
  ).toBeVisible();
  expect(await paths.first().getAttribute("d")).toBe(firstPath);
  expect(frames).toEqual([]);

  await page.getByRole("button", { name: "指令列表" }).click();
  await expect(page.getByText("指令轨道")).toBeVisible();
  await page.getByRole("button", { name: "全局统计" }).click();
  await expect(page.getByText("战术金字塔")).toBeVisible();
  await expect(page.getByText("部分可测").first()).toBeVisible();
});
