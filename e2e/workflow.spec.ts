import { expect, test } from "@playwright/test";

test("records an under-limit approval and streams activity", async ({
  page,
}) => {
  await page.goto("/claims/CLM-1001");
  await expect(page.getByText("Waiting", { exact: true })).toBeVisible();
  await page.getByRole("button", { name: "Run agent" }).click();
  await expect(page.getByText("In progress", { exact: true })).toBeVisible();
  await expect(page.getByText(/Policy wording loaded/)).toBeVisible();
  await expect(page.getByText("Decided", { exact: true })).toBeVisible();
  await expect(page.getByText("Approved", { exact: true })).toBeVisible();
  await expect(page.getByText("Policy section 3")).toBeVisible();
  await expect(
    page.getByText("Payment: Simulated payment recorded"),
  ).toBeVisible();
});

test("requires explicit sign-off and records only one simulated payment", async ({
  page,
}) => {
  await page.goto("/claims/CLM-1002");
  await page.getByRole("button", { name: "Run agent" }).click();
  await expect(
    page.getByText("Waiting for sign-off", { exact: true }),
  ).toBeVisible();
  await expect(
    page.getByText("Confirm the simulated payout of $1,250.00."),
  ).toBeVisible();
  await expect(page.getByText("Payment: Not paid")).toBeVisible();
  const confirm = page.getByRole("button", { name: "Confirm sign-off" });
  await expect(confirm).toBeDisabled();
  await page.getByLabel("Handler").selectOption("HND-01");
  await confirm.click();
  await expect(
    page.getByText("Payment: Simulated payment recorded"),
  ).toBeVisible();
  await page.reload();
  await expect(page.getByText("Decided", { exact: true })).toBeVisible();
  await expect(page.getByText(/Signed off by HND-01/)).toBeVisible();
  await expect(
    page
      .getByRole("region", { name: "Agent activity" })
      .getByText(/Payment simulated/),
  ).toHaveCount(1);
});

for (const [id, label] of [
  ["CLM-1003", "Declined"],
  ["CLM-1004", "Referred for follow-up"],
]) {
  test(`shows ${label} without a payout`, async ({ page }) => {
    await page.goto(`/claims/${id}`);
    await page.getByRole("button", { name: "Run agent" }).click();
    await expect(page.getByRole("heading", { name: label })).toBeVisible();
    await expect(page.getByText(/Approved payout/)).toHaveCount(0);
    await expect(
      page.getByRole("button", { name: "Confirm sign-off" }),
    ).toHaveCount(0);
  });
}

test("returns a failed run to the queue for retry", async ({ page }) => {
  await page.goto("/claims/CLM-1005");
  await page.getByRole("button", { name: "Run agent" }).click();
  await expect(page.getByText(/Agent run failed/)).toBeVisible();
  await page.getByRole("button", { name: "Run agent" }).click();
  await expect(
    page.getByRole("heading", { name: "Referred for follow-up" }),
  ).toBeVisible();
});
