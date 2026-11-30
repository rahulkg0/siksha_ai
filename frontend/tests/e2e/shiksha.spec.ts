import { expect, test } from "@playwright/test";

test("dynamic Aurora AI visual teacher flow across desktop and mobile", async ({
  page,
  isMobile,
}) => {
  await page.goto("/");
  await expect(page.getByText("NCERT CLASSES 6–8 · VOICE AI TUTOR")).toBeVisible();
  await expect(page.getByRole("heading", { name: /ASK\./i })).toBeVisible();
  await expect(
    page.getByText("Your personal AI teacher. Speak naturally and watch knowledge come alive.")
  ).toBeVisible();
  await expect(page.getByRole("button", { name: "Tap to Speak" })).toBeVisible();

  // Verify zero horizontal overflow on desktop and mobile
  const hasOverflow = await page.evaluate(
    () => document.documentElement.scrollWidth > window.innerWidth
  );
  expect(hasOverflow).toBe(false);

  // Verify popular topics section
  await expect(page.getByText("Explore something interesting")).toBeVisible();
  if (!isMobile) {
    await expect(page.getByText("Explore something interesting")).toBeInViewport();
  }
  for (const topicName of ["Photosynthesis", "Water Cycle", "Fractions", "Solar System"]) {
    await expect(page.getByRole("link", { name: new RegExp(topicName, "i") })).toBeVisible();
  }

  // Open Student Profile preferences popover cleanly
  await page.getByRole("button", { name: "Student Profile" }).click();
  await expect(page.getByText("Student Preferences")).toBeVisible();
  await page.getByRole("button", { name: "Save Preferences" }).click();
  await page.getByRole("button", { name: "Student Profile" }).click();

  // Ask an UNSEEN open-ended question in Hindi from homepage -> enters AI Classroom
  await page.getByRole("button", { name: /Type a question instead/i }).click();
  await page
    .getByLabel("Type your question")
    .fill("Explain how the human heart works in Hindi");
  await page.getByRole("button", { name: "Ask Teacher" }).click();

  await expect(page).toHaveURL(/\/classroom/, { timeout: 15000 });
  await expect(page.getByTestId("visual-stage-canvas")).toBeVisible({ timeout: 15000 });
  await expect(page.getByRole("heading", { name: /Human Heart/i })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Did you understand?" })).toBeVisible();

  // Trigger adaptive "I don't understand" re-teaching (switches teaching approach & visual)
  await page.getByRole("button", { name: "I don't understand" }).click();
  await expect(page.getByText("Right Side (O₂-Poor Blood)")).toBeVisible({ timeout: 15000 });

  // Submit conceptual answer
  await page
    .getByLabel("Answer the AI teacher question by speaking or typing")
    .fill("Lungs give fresh oxygen to blood");
  await page.getByRole("button", { name: "Check Answer" }).click();
  await expect(page.getByTestId("evaluation-feedback-card")).toBeVisible({ timeout: 15000 });

  // Test dynamic math equation visualization inside Classroom
  await page
    .getByLabel("Type your educational question in Hindi, English, or Hinglish")
    .fill("Solve 2x + 3 = 11 step by step");
  await page.getByRole("button", { name: "Ask", exact: true }).click();
  await expect(page.getByText("x = 4").first()).toBeVisible({ timeout: 15000 });

  // Navigate to Practice Quiz
  if (isMobile) {
    await page.getByRole("button", { name: "Open menu" }).click();
  }
  await page.getByRole("link", { name: "Practice", exact: true }).click();
  await expect(page).toHaveURL(/\/quiz/, { timeout: 15000 });

  for (let i = 0; i < 4; i++) {
    await page.locator("form label").first().click();
    if (i < 3) {
      await page.getByRole("button", { name: "Next", exact: true }).click();
    }
  }
  await page.getByRole("button", { name: "Submit Quiz" }).click();
  await expect(page.getByTestId("quiz-result-card")).toBeVisible({ timeout: 15000 });

  // Navigate to Progress Dashboard
  if (isMobile) {
    await page.getByRole("button", { name: "Open menu" }).click();
  }
  await page.getByRole("link", { name: "Progress", exact: true }).click();
  await expect(page).toHaveURL(/\/dashboard/, { timeout: 15000 });
  await expect(page.getByText("Learning Streak")).toBeVisible({ timeout: 15000 });
});
