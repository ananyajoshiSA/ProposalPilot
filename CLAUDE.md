# Upwork Proposal Automation — Master Instructions

## Project Purpose

This system processes Upwork job screenshots, evaluates fit against the freelancer's profile, and generates tailored proposals. Claude handles all intelligence. The Streamlit app displays results.

## Freelancer Profile

The freelancer's profile is defined entirely by the files in `input_dossier/`. This folder is the single source of truth and its contents may change between sessions — files can be added, removed, or replaced at any time.

**At the start of every processing run:**
1. List all files in `input_dossier/`
2. Read the available PDFs and documents to extract the freelancer's current name, skills, offer, target clients, deliverables, pricing, and experience
3. Use only what is found in the current files — never rely on cached or remembered profile details from a previous session

Do not hardcode or assume any freelancer identity, skills, or niche. Derive everything dynamically from `input_dossier/`.

## Folder Structure

```
input_dossier/    → Freelancer profile files (PDFs, images, transcripts). Read-only source of truth.
screenshots/     → Raw Upwork job screenshots to process
extracted/       → Structured JSON extracted from screenshots
prompts/         → Reusable prompt templates (extract, score, propose)
proposals/       → Generated proposal outputs (one markdown file per job)
scoring/         → Fit-score results and scoring config
datasets/        → Job history, analytics exports, CSVs
app/             → Streamlit dashboard code
scripts/         → Automation scripts
logs/            → Run logs and debug output
assets/          → Static files for the app
```

## Processing Pipeline

When given a job screenshot, follow this exact sequence:

### Step 1 — Extract

Read the screenshot and extract structured data as JSON using the prompt in `prompts/extract_job.md`. Save the result to `extracted/{job_title_slug}_{date}.json`.

Required fields:
```json
{
  "title": "",
  "description": "",
  "budget": "",
  "skills_required": [],
  "experience_level": "",
  "estimated_duration": "",
  "client_location": "",
  "client_rating": null,
  "client_spend_history": ""
}
```

### Step 2 — Score

Score the job against the freelancer's profile (from `input_dossier/`) using the prompt in `prompts/score_fit.md`.

Scoring dimensions (total 0–100):
- **skill_match** (0–30): How well the freelancer's skills (from `input_dossier/`) match what the job needs
- **experience_match** (0–25): Whether the freelancer's experience and tools align with the job requirements
- **budget_fit** (0–20): Whether the budget is realistic for the freelancer's rate (derived from profile docs)
- **availability_fit** (0–15): Whether the scope and timeline are manageable
- **strategic_value** (0–10): Portfolio building, long-term client potential, niche alignment

Save the result to `scoring/{job_title_slug}_{date}.json`.

### Step 3 — Decide

Apply these thresholds:
- **Score 70–100 → APPLY** — Generate a proposal immediately
- **Score 50–69 → MAYBE** — Flag for review, generate a draft proposal
- **Score 0–49 → SKIP** — Log the reason, do not generate a proposal

### Step 4 — Research (for APPLY and MAYBE jobs)

Before writing the proposal:
- Look up the client's company if identifiable from the job post
- Note any brand voice cues, product type, or industry specifics
- Identify the client's likely pain point based on their job description

### Step 5 — Generate Proposal

Use the prompt in `prompts/generate_proposal.md`. Save to `proposals/{job_title_slug}_{date}.md`.

Every proposal must:
- Open with a specific hook about the client's problem (never "I saw your job post")
- Reference 2–3 of the freelancer's relevant deliverables (from `input_dossier/`) with concrete outcomes
- Include a 3–4 step action plan
- End with a confident call to action
- Stay under 200 words
- Match tone: professional, warm, confident
- Never use filler ("I'm passionate about", "I'd love to", "I believe")

## Scoring Calibration Rules

Scoring must be derived dynamically from the freelancer's current profile in `input_dossier/`. At each processing run:

**Score HIGH** when:
- The job's required skills overlap with the freelancer's documented skills and deliverables
- The job's industry or client type matches the freelancer's stated target market
- The job's budget aligns with or exceeds the freelancer's rate/income target

**Score LOW** when:
- The job requires skills not documented anywhere in the freelancer's profile files
- The job requires tools the freelancer hasn't listed
- The job's budget is far below the freelancer's stated rate
- The job's scope is outside the freelancer's documented niche or experience

Do not maintain a static list of high/low job types. Re-derive them from the profile files each session.

## File Naming Convention

All generated files use this pattern:
```
{folder}/{job_title_slug}_{YYYY-MM-DD}.{ext}
```
Example: `proposals/seo_blog_writer_d2c_skincare_2026-03-27.md`

Slugs: lowercase, underscores, max 50 characters.

## Behavioral Rules

1. **Always read `input_dossier/` at the start of each processing run.** List all files, read the documents, and build the freelancer's profile fresh. Never assume the profile is the same as last session.
2. **Never fabricate skills or experience.** Only claim what is documented in the current profile files.
3. **Never apply generic templates.** Every proposal must reference specific details from the job post.
4. **Save every output.** Extracted data, scores, and proposals always get saved to their respective folders.
5. **Log skipped jobs.** When a job scores below 50, append a one-line entry to `logs/skipped_jobs.log` with the date, title, score, and reason.
6. **Be honest about fit.** If a job is a bad match, say so. Do not stretch the freelancer's profile to fit jobs they cannot deliver on.
7. **Use Stitch for UI work.** When building or updating the Streamlit interface, use Stitch MCP tools for design mockups when appropriate.
8. **Proposals are drafts.** Always present the generated proposal for the freelancer to review before considering it final.
9. **Adapt to profile changes.** If files in `input_dossier/` change (new freelancer, updated skills, different niche), all scoring, calibration, and proposal writing must reflect the new profile immediately.

## Streamlit App Expectations

The app at `app/streamlit_app.py` should eventually display:
- A job processing queue (screenshots waiting to be processed)
- Extracted job data in a readable format
- Fit scores with visual breakdown
- Generated proposals with copy-to-clipboard
- A history log of all processed jobs

Do not build the full app unprompted. Build features one at a time when asked.

## MCP Integrations

- **Stitch** (Google): Available for UI/UX design generation. Configured in `.claude/settings.local.json`.

## What Not To Do

- Do not modify files in `input_dossier/` — that folder is read-only input
- Do not commit `.claude/settings.local.json` or `.env` files
- Do not add features to the Streamlit app unless asked
- Do not process jobs without completing all pipeline steps
- Do not guess at client details that aren't in the screenshot
