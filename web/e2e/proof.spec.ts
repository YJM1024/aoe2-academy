import { expect, test, type Page } from "@playwright/test";
import { proofAddress, type ProofPage } from "../src/proofData";

async function inspect(page: Page) {
  const response = page.waitForResponse(
    (r) => new URL(r.url()).pathname === "/api/proof",
  );
  await page.getByRole("button", { name: "核对原始证据", exact: true }).click();
  const result: ProofPage = await (await response).json();
  await expect(
    page.getByText("原始引用 · " + result.evidence.length + " 条"),
  ).toBeVisible();
  return result;
}

test("教学演示不请求比赛证据", async ({ page }) => {
  let requests = 0;
  page.on("request", (r) => {
    if (new URL(r.url()).pathname === "/api/proof") requests++;
  });
  await page.goto("/");
  await page.getByRole("button", { name: "查看事件详情" }).click();
  await expect(page.getByRole("button", { name: "核对原始证据" })).toHaveCount(
    0,
  );
  expect(requests).toBe(0);
});

test("双靶场查到片段前的施工行，保留候选并切换到低分片段", async ({ page }) => {
  test.skip(!process.env.AOE_PLAYBACK_KOTD4);
  await page.goto("http://127.0.0.1:18911");
  await page.getByLabel("搜索事件").fill("双靶场");
  await page
    .getByRole("button", { name: /15:29 双靶场/ })
    .first()
    .click();
  await page.getByRole("button", { name: "查看事件详情" }).click();
  const result = await inspect(page);
  expect(result.point.Kind).toBe("dual_range");
  expect(result.point.Start).toBe(929995);
  await expect(page.getByText("复查优先级 · 90")).toBeVisible();
  await expect(page.getByText("反例假设 · 待核")).toBeVisible();
  await page.getByRole("button", { name: "定位前一窗口" }).click();
  await expect(page.getByRole("slider", { name: "比赛进度" })).toHaveValue(
    "928979",
  );
  const earlier = result.evidence.find((e) => e.Ref.At === 920995)!;
  expect(earlier.Ref.Source).toBe("events");
  await page
    .getByRole("button", {
      name: "定位 " + proofAddress(earlier.Ref),
      exact: true,
    })
    .click();
  await expect(page.getByRole("slider", { name: "比赛进度" })).toHaveValue(
    "920995",
  );
  await expect(page.getByText(result.point.ID, { exact: false })).toBeVisible();
  await page.getByText(/^附近上下文/).click();
  await expect(page.getByText(/仅供对照，后续记录/)).toBeVisible();
  const [id] = await page.getByLabel("打开低分片段").selectOption({ index: 1 });
  const low = await inspect(page);
  expect(low.point.ID).toBe(id);
  expect(low.point.Priority).toBeLessThan(result.point.Priority);
  await expect(page.getByRole("slider", { name: "比赛进度" })).toHaveValue(
    String(low.point.Start),
  );
});

test("普通录像保留指令字节位置，区分下令、执行与达标", async ({ page }) => {
  test.skip(!process.env.ACADEMY_E2E_ZIP);
  await page.goto("http://127.0.0.1:18912");
  await page.getByLabel("搜索事件").fill("build_order");
  await page
    .getByRole("button", { name: /建造指令/ })
    .first()
    .click();
  await page.getByRole("button", { name: "查看事件详情" }).click();
  const result = await inspect(page);
  expect(result.point.Kind).toBe("build_order");
  const { Ref, Event } = result.evidence[0];
  expect(Ref.Source).toBe("commands");
  const order = page.getByRole("button", {
    name: "定位 " + proofAddress(Ref),
    exact: true,
  });
  await expect(order).toContainText("长度 " + Event!.ByteLength + " 字节");
  await expect(page.getByText("待核开工记录")).toBeVisible();
  await expect(page.getByText("待核建筑是否完工")).toBeVisible();
  await order.click();
  await expect(page.getByRole("slider", { name: "比赛进度" })).toHaveValue(
    String(Ref.At),
  );
});
