import { expect, test, type Page } from "@playwright/test";
import type { Match } from "../src/data";

function controls(page: Page) {
  const button = (name: string) =>
    page.getByRole("button", { name, exact: true });
  const dialog = page.getByRole("dialog", { name: "筛选战术事件" });
  return {
    button,
    dialog,
    field: (name: string) => dialog.getByLabel(name, { exact: true }),
    count: (n: number) =>
      page.getByText("按时间排序 · " + n + " 条", { exact: true }),
  };
}

test("窄侧栏组合筛选，按事件区间匹配并保留玩家和搜索条件", async ({ page }) => {
  await page.setViewportSize({ width: 900, height: 760 });
  const { button, dialog, field, count } = controls(page);
  await page.goto("/");
  await page.getByLabel("筛选玩家").selectOption("1");
  await page.getByLabel("搜索事件").fill("靶场");
  await expect(count(3)).toBeVisible();
  await button("高级筛选").click();
  await field("起始时刻").fill("14:42.000");
  await field("结束时刻").fill("14:41.999");
  await expect(button("应用筛选")).toBeDisabled();
  await expect(dialog.getByText("起始时刻不能晚于结束时刻。")).toBeVisible();
  await field("结束时刻").fill("882000");
  await field("位置来源").selectOption({ label: "合成坐标" });
  await field("地图区域").selectOption({ label: "X < 40 · Y < 40" });
  await field("证据来源").selectOption({ label: "合成演示" });
  await field("事件类型").selectOption("build_order");
  await field("最低分").selectOption("75");
  await field("最高分").selectOption("62");
  await expect(button("应用筛选")).toBeDisabled();
  await field("最高分").selectOption("75");
  await button("应用筛选").click();
  await expect(dialog).toHaveCount(0);
  await expect(count(1)).toBeVisible();
  await expect(button("清除高级筛选")).toBeInViewport({ ratio: 1 });
  const hit = button("14:30 第二座靶场开工");
  await expect(hit).toBeInViewport();
  await hit.click();
  await expect(page.getByRole("slider")).toHaveValue("870000");
  await button("高级筛选").click();
  await button("重置条件").click();
  await page.keyboard.press("Escape");
  await expect(count(1)).toBeVisible();
  await button("清除高级筛选").click();
  await expect(count(3)).toBeVisible();
  await expect(page.getByLabel("筛选玩家")).toHaveValue("1");
  await expect(page.getByLabel("搜索事件")).toHaveValue("靶场");
});

test("手机上区分命令目标、无位置和行为模式，切换无位置时撤销区域限制", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 760 });
  const { button, dialog, field, count } = controls(page);
  const data: Match = {
    id: "fixture",
    title: "合成目录用例",
    subtitle: "",
    source: "commands",
    firstMs: 0,
    lastMs: 4000,
    players: [{ id: 1, name: "玩家 1" }],
    limits: [],
    map: null,
    initialTerrain: {
      width: 4,
      height: 2,
      elevation: Array(8).fill(0),
      terrain: Array(8).fill(0),
    },
    events: [
      {
        id: "a",
        title: "建造指令 · 建筑类型 2",
        note: "",
        side: 1,
        kind: "build_order",
        report: true,
        priority: 45,
        atMs: 1000,
        endMs: 1000,
        orderX: 2,
        orderY: 0,
      },
      {
        id: "b",
        title: "待分类指令",
        note: "",
        side: -1,
        kind: "unclassified",
        report: true,
        priority: 10,
        atMs: 2000,
        endMs: 2000,
      },
      {
        id: "c",
        title: "连续建造指令",
        note: "",
        side: 1,
        kind: "repeat_build",
        report: false,
        priority: 65,
        atMs: 3000,
        endMs: 4000,
      },
    ],
  };
  await page.route("**/api/match", (route) => route.fulfill({ json: data }));
  await page.route("**/api/features?*", (route) =>
    route.fulfill({ json: { Definitions: [], Points: [] } }),
  );
  await page.goto("/");
  await button("高级筛选").click();
  await expect(dialog.getByText(/执行情况未知/)).toBeVisible();
  expect(await dialog.evaluate((el) => el.scrollWidth <= el.clientWidth)).toBe(
    true,
  );
  await field("位置来源").selectOption({ label: "玩家命令目标" });
  await field("证据来源").selectOption({ label: "报告候选" });
  await field("地图区域").selectOption({ label: "X ≥ 2 · Y < 1" });
  await button("应用筛选").click();
  await expect(count(1)).toBeVisible();
  await expect(button("00:01 建造指令 · 建筑类型 2")).toBeVisible();
  await button("高级筛选").click();
  await field("位置来源").selectOption({ label: "无位置" });
  await expect(field("地图区域")).toHaveCount(0);
  await field("事件类型").selectOption("unclassified");
  await button("应用筛选").click();
  await expect(button("00:02 待分类指令")).toBeVisible();
  await button("高级筛选").click();
  await field("证据来源").selectOption({ label: "行为模式" });
  await button("应用筛选").click();
  await expect(count(0)).toBeVisible();
  await button("高级筛选").click();
  await field("事件类型").selectOption("");
  await button("应用筛选").click();
  await expect(count(1)).toBeVisible();
  await expect(button("00:03 连续建造指令")).toBeVisible();
});
