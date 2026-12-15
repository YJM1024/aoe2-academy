import { expect, test } from "@playwright/test";
import { preciseClock } from "../src/data";
import { sourceRow, type ReviewPage, type ReviewQuery } from "../src/review";

test("普通 ZIP 的待查线索按原因分页，按原始行回到复盘", async ({ page }) => {
  test.skip(!process.env.ACADEMY_E2E_ZIP);
  const button = (name: string) =>
    page.getByRole("button", { name, exact: true });
  const filter = page.getByLabel("筛选待查原因");
  const readPage = async (
    reason: ReviewQuery["reason"],
    offset: number,
    action: () => Promise<unknown>,
  ) => {
    const response = page.waitForResponse((r) => {
      const url = new URL(r.url());
      return (
        url.pathname === "/api/review-queue" &&
        url.searchParams.get("reason") === reason &&
        url.searchParams.get("offset") === String(offset)
      );
    });
    await action();
    const data: ReviewPage = await (await response).json();
    await expect(filter).toHaveValue(reason);
    await expect(page.getByText("共 " + data.total + " 条")).toBeVisible();
    return data;
  };
  await page.goto("http://127.0.0.1:18912");
  await button("全局统计").click();
  const all = await readPage("all", 0, () => button("待查线索").click());
  await expect(page.getByText(/不代表战术漏检数/)).toBeVisible();
  expect(all.total).toBe(
    all.counts.UnlinkedActions + all.counts.UnresolvedPatterns,
  );
  if (all.total > all.limit) {
    const next = await readPage("all", all.limit, () =>
      button("下一页").click(),
    );
    expect(next.items[0].ID).not.toBe(all.items[0].ID);
    await expect(button("上一页")).toBeEnabled();
  }
  const unknown = await readPage("unknown_command", 0, () =>
    filter.selectOption("unknown_command"),
  );
  expect(unknown.total).toBe(all.counts.UnknownCommands);
  if (!unknown.total)
    await expect(page.getByText("当前条件下没有待查线索。")).toBeVisible();
  const reason = all.counts.UnresolvedPatterns ? "unresolved_pattern" : "all";
  const filtered = await readPage(reason, 0, () => filter.selectOption(reason));
  const entry = filtered.items[0];
  await expect(button("上一页")).toBeDisabled();
  await expect(
    page.getByText(entry.Kind, { exact: false }).first(),
  ).toBeVisible();
  const ref = entry.Evidence.at(-1)!;
  if (entry.Evidence.length > 1)
    await page
      .getByText(/其余证据/)
      .first()
      .click();
  await button("定位 " + sourceRow(ref))
    .first()
    .click();
  await expect(button("比赛复盘")).toHaveAttribute("aria-pressed", "true");
  await expect(page.getByRole("slider")).toHaveValue(String(ref.At));
  await expect(
    page.getByText(sourceRow(ref) + " · " + preciseClock(ref.At)),
  ).toBeVisible();
  await expect(page.getByText(/无实体观测/)).toBeVisible();
  await expect(page.getByText("已选中")).toHaveCount(0);
  await expect(
    page.locator("svg[aria-label='建造指令落点'] circle[stroke='white']"),
  ).toHaveCount(0);
  await readPage(reason, 0, () => button("返回待查线索").click());
  await button("待查线索").click();
  await expect(filter).toHaveCount(0);
});
