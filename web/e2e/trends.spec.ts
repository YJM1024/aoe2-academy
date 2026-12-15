import { test, expect, type Page } from "@playwright/test";

const controls = (page: Page) => ({
  button: (name: string) => page.getByRole("button", { name, exact: true }),
  chart: page.getByRole("slider", { name: "按曲线定位" }),
  slider: page.getByRole("slider", { name: "比赛进度" }),
});

test("教学曲线可定位和放大，跨过 B 时从 A 继续", async ({ page }) => {
  const { button, chart, slider } = controls(page);
  await page.goto("/");
  await button("趋势与片段").click();
  await page.getByLabel("曲线指标").selectOption("food");
  await chart.press("Home");
  await expect(slider).toHaveValue("0");
  await button("设为起点").click();
  await button("下一观测").click();
  await expect(slider).toHaveValue("1000");
  await button("设为终点").click();
  await button("放大片段").click();
  await expect(chart).toHaveAttribute("max", "1000");
  await button("循环片段").click();
  await expect(button("暂停")).toBeVisible();
  await expect
    .poll(async () => +(await slider.inputValue()))
    .toBeLessThan(1000);
  let high = 0;
  await expect
    .poll(
      async () => {
        const ms = +(await slider.inputValue());
        if (ms >= 1000) throw new Error("loop outside clip");
        const wrapped = high > ms;
        high = Math.max(ms, high);
        return wrapped;
      },
      { intervals: [80, 100, 120] },
    )
    .toBe(true);
  await button("循环片段").click();
  await expect(button("播放")).toBeVisible();
  await button("清除片段").click();
  await expect(button("放大片段")).toHaveCount(0);
  await expect(chart).toHaveAttribute("max", "1620000");
});

test("真实观测曲线校验比赛、失败恢复，联动地图与生产", async ({ page }) => {
  test.skip(!process.env.AOE_PLAYBACK_KOTD4);
  const { button, slider, chart } = controls(page);
  const base = "http://127.0.0.1:18911";
  await page.goto(base);
  await page.route(
    "**/api/trends",
    (route) => route.fulfill({ json: { match: "wrong" } }),
    { times: 1 },
  );
  await button("趋势与片段").click();
  await button("重新读取曲线").click();
  await expect(chart).toBeVisible();
  await button("生产记录").click();
  await page.getByLabel("曲线指标").selectOption("wood");
  const rows = (await (await page.request.get(base + "/api/trends")).json())
    .rows;
  const point = rows.find((v: { atMs: number }) => v.atMs === 929995);
  expect(point.players).toEqual(
    (await (await page.request.get(base + "/api/frame?ms=929995")).json())
      .players,
  );
  await chart.fill("929995");
  await expect(slider).toHaveValue("929995");
  await expect(page.getByText("截至 15:29.995")).toBeVisible();
  await button("下一观测").click();
  await expect(slider).toHaveValue("930997");
  await expect(page.getByText("截至 15:30.997")).toBeVisible();
  await page.screenshot({
    path: "../outputs/center-trends.png",
    fullPage: true,
  });
  await chart.press("Home");
  await expect(slider).toHaveValue(String(rows[0].atMs));
  await chart.press("End");
  await expect(slider).toHaveValue(String(rows[rows.length - 1].atMs));
});

for (const [name, port, key] of [
  ["普通录像", 18912, "ACADEMY_E2E_ZIP"],
  ["归档", 18913, "ACADEMY_OBS"],
] as const) {
  test(name + "可以设定片段且不读取经济曲线", async ({ page }) => {
    test.skip(!process.env[key]);
    const { button, slider, chart } = controls(page);
    let queries = 0;
    page.on("request", (r) => {
      if (r.url().endsWith("/api/trends")) queries++;
    });
    await page.goto("http://127.0.0.1:" + port);
    await button("片段回看").click();
    await slider.press("Home");
    await expect(slider).toHaveValue((await slider.getAttribute("min"))!);
    await button("设为起点").click();
    await slider.press("End");
    await expect(slider).toHaveValue((await slider.getAttribute("max"))!);
    await button("设为终点").click();
    await expect(button("循环片段")).toBeVisible();
    await expect(chart).toHaveCount(0);
    expect(queries).toBe(0);
  });
}
