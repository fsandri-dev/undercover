import { expect, test } from "@playwright/test";

test("the dashboard lists the queue and opens the claim evidence", async ({
  page,
}) => {
  await page.goto("/");
  await expect(
    page.getByRole("region", { name: "Queue" }).getByRole("link"),
  ).toHaveCount(25);
  await page.getByRole("link", { name: /CLM-1001/ }).click();
  await expect(
    page.getByRole("heading", { name: "Supporting documents" }),
  ).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "Claim history" }),
  ).toBeVisible();
  await expect(
    page.getByText("UnderCover Premium", { exact: true }),
  ).toBeVisible();
});
