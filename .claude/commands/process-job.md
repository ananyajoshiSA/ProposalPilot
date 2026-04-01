Process a job screenshot through the full pipeline: extract → score → decide → research → propose.

## Input

The user will provide a job screenshot. It can be:
- A file path to an image in `screenshots/` (e.g., `screenshots/job1.png`)
- A file path provided directly (e.g., `/Users/.../screenshot.png`)
- An image pasted or dragged into the chat

If no screenshot is provided with this command, ask: "Drop a job screenshot here or give me the file path."

## Execution Steps

Follow these steps in order. Do not skip any step. Report progress after each step.

### Step 0 — Load Profile

1. List all files in `input_dossier/`.
2. Read each PDF and document to build the freelancer's current profile (name, skills, deliverables, target clients, rate, experience, tools).
3. If `input_dossier/` is empty, STOP and report: "No profile files found in input_dossier/. Add the freelancer's profile documents before processing."

### Step 1 — Extract

1. Read the job screenshot image.
2. Follow the instructions in `prompts/extract_job.md` exactly.
3. Extract all fields into the JSON schema defined in that template.
4. Generate the slug: lowercase the job title, replace spaces with underscores, remove special characters, truncate to 50 chars.
5. Save to: `extracted/{slug}_{YYYY-MM-DD}.json`
6. Report to user: "Extracted: {job_title}" with a brief summary of key fields (budget, skills, experience level).

If the screenshot is unreadable or not a job post, STOP and report the error. Do not continue.

### Step 2 — Score

1. Follow the instructions in `prompts/score_fit.md` exactly.
2. Compare the extracted job data against the freelancer's profile loaded in Step 0.
3. Score all 5 dimensions and calculate the total.
4. Determine the decision: APPLY (70+), MAYBE (50–69), or SKIP (0–49).
5. Identify top 3 strengths and top 3 gaps.
6. Save to: `scoring/{slug}_{YYYY-MM-DD}.json`
7. Report to user: Show the score breakdown as a table, the decision, and the rationale.

### Step 3 — Decide and Route

**If SKIP (score 0–49):**
1. Append one line to `logs/skipped_jobs.log`: `{YYYY-MM-DD} | {job_title} | Score: {total}/100 | {rationale}`
2. Report: "SKIP — {rationale}. Logged to skipped_jobs.log."
3. STOP. Pipeline ends here.

**If APPLY or MAYBE:**
Continue to Step 4.

### Step 4 — Research

1. From the extracted job data, identify any company name, brand, product, or website mentioned.
2. If a company or brand is identifiable:
   - Note the industry, product type, and any brand voice cues from the job description.
   - If possible, infer the client's likely pain point and what outcome they want.
3. If no company is identifiable, skip research and note: "No company identified — proposal will rely on job description only."
4. Do NOT use external web searches unless the user explicitly asks. Work with what is visible in the screenshot.

### Step 5 — Generate Proposal

1. Follow the instructions in `prompts/generate_proposal.md` exactly.
2. Use the freelancer's profile (Step 0), extracted job data (Step 1), score data (Step 2), and research notes (Step 4).
3. If decision is MAYBE, prepend `[DRAFT — review before sending]` at the top.
4. Save to: `proposals/{slug}_{YYYY-MM-DD}.md`
5. Display the full proposal to the user.

### Step 6 — Summary

After all steps complete, display a summary card:

```
═══════════════════════════════════════════
 JOB PROCESSING COMPLETE
═══════════════════════════════════════════
 Job:       {title}
 Score:     {total}/100 — {decision}
 Budget:    {budget_type}: {budget_amount}
 Skills:    {skills, comma-separated}
───────────────────────────────────────────
 Strengths: {top 3}
 Gaps:      {top 3 or "None identified"}
───────────────────────────────────────────
 Files saved:
   → extracted/{slug}_{date}.json
   → scoring/{slug}_{date}.json
   → proposals/{slug}_{date}.md
═══════════════════════════════════════════
```

## Error Handling

- If any step fails, report which step failed, why, and what the user can do to fix it.
- Do not silently skip steps. Every step must either complete or explicitly report failure.
- If the profile is missing, stop at Step 0.
- If the screenshot is unreadable, stop at Step 1.
- If score data is malformed, stop at Step 2.

## Rules

- Always load the freelancer profile fresh from `input_dossier/` — never use cached data.
- Never fabricate skills, experience, or credentials in the proposal.
- Always save outputs to the correct folders with the correct naming convention.
- Always show the proposal to the user for review — it is a draft until they approve it.
- Keep the user informed at each step with a brief status line.
