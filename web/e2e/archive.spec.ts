import { expect, test } from "@playwright/test";
import { preciseClock, type Frame, type Match } from "../src/data";

test("观测包精确定位，读取失败时清除旧实体并允许恢复", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  const match: Match = {
    id: "read-only",
    title: "全图观测回放",
    subtitle: "独立观测包 · 2 个观测时刻",
    source: "archive",
    firstMs: 4946,
    lastMs: 15123,
    map: {
      width: 32,
      height: 32,
      terrain: Array(1024).fill(0),
      elevation: Array(1024).fill(0),
    },
    events: [],
    players: [],
    limits: ["没有指令和经济读数。"],
  };
  let damaged = false;
  const unexpected: string[] = [];
  await page.route("**/api/**", async (route) => {
    const url = new URL(route.request().url());
    if (url.pathname === "/api/match") return route.fulfill({ json: match });
    if (url.pathname !== "/api/frame") {
      unexpected.push(url.pathname);
      return route.abort();
    }
    if (damaged) return route.fulfill({ status: 500 });
    const ms = Number(url.searchParams.get("ms"));
    const frame: Frame = {
      atMs: ms === match.lastMs ? match.lastMs : match.firstMs,
      players: [],
      entities: [
        {
          id: 42,
          ownerId: 1,
          masterId: 109,
          model: "BuildingEntity",
          state: 2,
          x: 16,
          y: 16,
        },
      ],
    };
    return route.fulfill({ json: frame });
  });
  const button = (name: string) =>
    page.getByRole("button", { name, exact: true });
  const slider = page.getByRole("slider");
  const input = page.getByLabel("定位时间");
  const board = page.getByLabel("全图观测地图");
  // This fixture has one blue building on green land. Check its team
  // colour directly. Resizing and antialiasing can change the RGB sum
  // of the same frame, even when the building is drawn correctly.
  const bluePixels = () =>
    board.evaluate((c: HTMLCanvasElement) => {
      const ctx = c.getContext("2d")!;
      const pixels = ctx.getImageData(
        c.width / 4,
        0,
        Math.floor(c.width / 2),
        Math.floor(c.height / 2),
      ).data;
      let count = 0;
      for (let i = 0; i < pixels.length; i += 4) {
        const blue = pixels[i + 2];
        if (blue > pixels[i] + 60 && blue > pixels[i + 1] + 35) count++;
      }
      return count;
    });
  await page.goto("/");
  await expect(page.getByText("SAGE 观测包")).toBeVisible();
  await expect(page.getByText("实际观测 00:04.946")).toBeVisible();
  await expect(page.getByText("没有指令和经济读数。")).toBeVisible();
  await expect(page.getByText("归属 ID 1")).toBeVisible();
  await expect(
    page.getByRole("button", {
      name: /全局统计|知识学院|备战沙盘|战术事件|实时数据|上一条|下一条|AR 标注/,
    }),
  ).toHaveCount(0);
  await expect(slider).toHaveValue("4946");
  await input.fill("4945");
  await expect(button("定位")).toBeDisabled();
  await input.fill("00:05.123");
  await input.press("Enter");
  await expect(page.getByText("请求 00:05.123")).toBeVisible();
  await expect(page.getByText("沿用 177 毫秒前的位置")).toBeVisible();
  await expect(page.getByText("实际观测 00:04.946")).toBeVisible();

  await expect.poll(bluePixels).toBeGreaterThan(100);
  damaged = true;
  await button("播放").click();
  await expect(page.getByText(/观测读取失败/)).toBeVisible();
  await expect(button("播放")).toBeVisible();
  await expect(page.getByText(/实际观测|本帧实体记录|沿用/)).toHaveCount(0);
  await expect.poll(bluePixels).toBe(0);
  const atFailure = await slider.inputValue();
  damaged = false;
  await button("重试").click();
  await expect(page.getByText("实际观测 00:04.946")).toBeVisible();
  await expect(slider).toHaveValue(atFailure);
  await expect.poll(bluePixels).toBeGreaterThan(100);
  await button("末帧").click();
  await expect(page.getByText("实际观测 00:15.123")).toBeVisible();
  await slider.press("Home");
  await expect(page.getByText("实际观测 00:04.946")).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  await button("专注模式").click();
  await expect(input).toHaveCount(0);
  await expect(board).toBeVisible();
  await expect(page.getByText("实际观测 00:04.946")).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(
    390,
  );
  expect(errors).toEqual([]);
  expect(unexpected).toEqual([]);
});

test("独立观测包根据实际接口校验首末帧和中间时刻", async ({ page }) => {
  test.skip(!process.env.ACADEMY_OBS);
  const base = "http://127.0.0.1:18913";
  const match: Match = await (
    await page.request.get(base + "/api/match")
  ).json();
  expect(match.source).toBe("archive");
  await page.goto(base);
  const slider = page.getByRole("slider");
  await expect(slider).toHaveValue(String(match.firstMs));
  await expect(
    page.getByText("实际观测 " + preciseClock(match.firstMs)),
  ).toBeVisible();
  await expect(page.getByLabel("全图观测地图")).toBeVisible();
  if (match.firstMs < match.lastMs) {
    await page.getByRole("button", { name: "末帧" }).click();
    await expect(
      page.getByText("实际观测 " + preciseClock(match.lastMs)),
    ).toBeVisible();
    const target = Math.floor((match.firstMs + match.lastMs) / 2);
    const frame: Frame = await (
      await page.request.get(base + "/api/frame?ms=" + target)
    ).json();
    expect(frame.atMs).toBeLessThanOrEqual(target);
    await page.getByLabel("定位时间").fill(String(target));
    await page.getByRole("button", { name: "定位", exact: true }).click();
    await expect(slider).toHaveValue(String(target));
    await expect(
      page.getByText("实际观测 " + preciseClock(frame.atMs)),
    ).toBeVisible();
    if (target > frame.atMs)
      await expect(
        page.getByText("沿用 " + (target - frame.atMs) + " 毫秒前的位置"),
      ).toBeVisible();
  }
  await page.screenshot({ path: "../outputs/web-archive.png" });
});
