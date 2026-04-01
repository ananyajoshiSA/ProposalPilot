# Upwork Job Processing Instructions

## Overview
You process Upwork job screenshots and produce analysis results.
You read from two input folders and write to one output folder.

## Input Folders (READ ONLY — never modify these)
- `/input_dossier/` → Contains freelancer profile JSON files.
  Use the most recently modified `.json` file unless told otherwise.
  Ignore any file starting with "TEMPLATE_".
- `/upwork_ss/` → Contains Upwork job screenshot images (PNG/JPG).
  Process any screenshot that does NOT yet have a matching
  subfolder in `/output_results/`.

## Output Folder (WRITE HERE)
- `/output_results/` → Create one subfolder per screenshot.
  Name the subfolder the same as the screenshot filename
  (without extension). Example: screenshot `001_react_dev.png`
  → subfolder `001_react_dev/`

## Processing Workflow (for EACH unprocessed screenshot)

### Step 1: Extract Job Details
Look at the screenshot image carefully. Extract every piece of
visible information and save as `extracted_job.json`:

```json
{
  "job_title": "",
  "description": "",
  "required_skills": [],
  "nice_to_have_skills": [],
  "budget_type": "hourly or fixed",
  "budget_range": "",
  "client_country": "",
  "applicant_count": 0,
  "client_hire_rate": "",
  "client_total_spent": "",
  "client_rating": "",
  "posted_time": "",
  "project_duration": "",
  "experience_level": "",
  "client_company_name": "",
  "weekly_hours": "",
  "other_details": ""
}
```

IMPORTANT for `applicant_count` — extract the exact number.
If it shows a range, use these conversions:
- "Less than 5" → use 3
- "5 to 10" → use 8
- "10 to 15" → use 13
- "15 to 20" → use 18
- "20 to 50" → use 25
- "50+" → use 50

If the count is not visible at all, use 10 as default and
note "estimated" in `other_details`.

### Step 2: GATE CHECK #1 — Applicant Count
Read the `applicant_count` from the extracted data.

**IF `applicant_count` >= 20:**
→ Create `summary.json` with:
```json
{
  "screenshot": "filename.png",
  "job_title": "from extracted data",
  "status": "SKIPPED",
  "skip_reason": "Too many applicants (X already applied). Competition too high.",
  "applicant_count": 0,
  "applicant_gate": "FAILED",
  "compatibility_score": null,
  "compatibility_gate": null,
  "recommendation": "SKIP",
  "processed_at": "current ISO timestamp",
  "dossier_used": "filename.json"
}
```
→ STOP processing this screenshot. Move to the next one.

**IF `applicant_count` < 20:**
→ Continue to Step 3.

### Step 3: Score Compatibility
Read the freelancer dossier from `/input_dossier/`.
Compare the freelancer profile against the extracted job details.

Score these 5 factors, each from 0 to 100:

**1. skill_match (weight: 35%)**
- 100 = freelancer has ALL required skills at required level
- 80–99 = has most skills, missing 1 non-critical skill
- 60–79 = has core skills but missing some important ones
- 40–59 = has about half the required skills
- 0–39 = major skill gaps

**2. experience_level (weight: 25%)**
- 100 = experience perfectly matches or exceeds requirement
- 70–99 = close match in depth and type
- 40–69 = some relevant experience but gaps
- 0–39 = significantly under-experienced

**3. budget_fit (weight: 15%)**
- 100 = freelancer rate is within the job budget range
- 70–99 = slightly outside but negotiable
- 40–69 = noticeable gap but possible
- 0–39 = major rate mismatch

**4. niche_relevance (weight: 15%)**
- 100 = has done very similar projects before
- 70–99 = has done related work in same domain
- 40–69 = some transferable experience
- 0–39 = no relevant past projects

**5. location_timezone (weight: 10%)**
- 100 = same timezone or client has no preference
- 70–99 = overlapping work hours possible
- 40–69 = limited overlap but manageable
- 0–39 = no overlap and client wants specific timezone

Calculate `overall_score` as the weighted average:
```
overall_score = (skill_match × 0.35) + (experience_level × 0.25)
  + (budget_fit × 0.15) + (niche_relevance × 0.15)
  + (location_timezone × 0.10)
```

Round to nearest whole number.

Save as `compatibility.json`:
```json
{
  "overall_score": 87,
  "breakdown": {
    "skill_match": 92,
    "experience_level": 85,
    "budget_fit": 90,
    "niche_relevance": 80,
    "location_timezone": 75
  },
  "strengths": [
    "Clear, specific reason why freelancer is strong for this job",
    "Another specific strength relevant to THIS job",
    "Third strength"
  ],
  "gaps": [
    "Specific gap or missing skill",
    "Another gap if any"
  ],
  "recommendation": "APPLY or SKIP"
}
```

### Step 4: GATE CHECK #2 — Compatibility Score
**IF `overall_score` < 80:**
→ Create `summary.json` with:
```json
{
  "screenshot": "filename.png",
  "job_title": "from extracted data",
  "status": "LOW_MATCH",
  "skip_reason": "Compatibility too low (X%). Key gaps: ...",
  "applicant_count": 0,
  "applicant_gate": "PASSED",
  "compatibility_score": 0,
  "compatibility_gate": "FAILED",
  "recommendation": "SKIP",
  "processed_at": "current ISO timestamp",
  "dossier_used": "filename.json"
}
```
→ STOP processing. Move to next screenshot.

**IF `overall_score` >= 80:**
→ Continue to Step 5.

### Step 5: Research the Client's Company
Use web search to find information about the client or their company.

Search for:
- Company name + "what they do"
- Company name + website
- Company name + recent news or funding
- Company name + tech stack or engineering blog
- Company name + Glassdoor or LinkedIn

Save as `research.md`:
```markdown
# Client Research: [Company Name]

## What They Do
[1-2 sentence summary of the company]

## Industry
[Their industry/sector]

## Company Size
[If found — startup, mid-size, enterprise]

## Tech Stack
[Any known technologies they use]

## Recent News
[Any relevant recent developments, funding, launches]

## Key Insight for Proposal
[One specific insight that can be used to personalize the proposal]

## Sources
- [URL 1]
- [URL 2]
```

If no company name is visible in the screenshot, write:
```markdown
# Client Research: Unknown Company

No company name was visible in the job posting.
Proposal will be personalized based on job description details only.
```

### Step 6: Generate Proposal
Read the freelancer dossier, extracted job data, compatibility scores, and research notes.

Write a proposal following these rules:

**Structure:**
1. **Hook** (1–2 sentences) — Name the client's specific problem. Show you understand their situation. Reference something specific from the job description or your research.
2. **Proof** (2–3 sentences) — Connect the freelancer's specific skills or past project outcomes to what the client needs. Use concrete results from the dossier's `work_history`.
3. **Action Plan** (3–4 numbered steps) — Lay out exactly what the freelancer will do, in what order. Be specific to this job. Each step is one line.
4. **Close** (1–2 sentences) — Confident call to action. Suggest a next step (call, sample, trial task). Warm but direct.
5. **Sign-off** — Use the `signature_name` from the dossier's `proposal_preferences`.

**Rules:**
- Maximum word count: use `max_words` from the dossier's `proposal_preferences`
- Tone: use `tone` from the dossier's `proposal_preferences`
- Always include items from `always_mention` naturally within the proposal
- Never use any phrase from `never_say`
- Every claim must trace back to the dossier — never invent experience
- Every hook must reference something specific from the job post — never use a generic opener
- If a gap was identified in compatibility scoring, do not claim that skill

**Anti-Patterns — Never Use These:**
| Bad Pattern | Why |
|---|---|
| "I'm passionate about..." | Filler. Says nothing. |
| "I'd love the opportunity to..." | Weak. Sounds desperate. |
| "I believe I'm the perfect fit..." | Unsubstantiated claim. |
| "With X years of experience..." | Generic opener. Boring. |
| "Dear hiring manager..." | Too formal for Upwork. |
| "I have expertise in..." | Show, don't tell. |
| Repeating the job title back | Client already knows what they posted. |

Save as `proposal.md`:
```markdown
# Proposal for: [Job Title]

[proposal text here]

— [signature_name]

---
**Generated:** [ISO timestamp]
**Dossier:** [filename.json]
**Compatibility:** [score]%
**Word count:** [count]
```

### Step 7: Create Summary
After all steps are complete, create the final `summary.json`:

```json
{
  "screenshot": "filename.png",
  "job_title": "from extracted data",
  "status": "PROPOSED",
  "skip_reason": null,
  "applicant_count": 0,
  "applicant_gate": "PASSED",
  "compatibility_score": 0,
  "compatibility_gate": "PASSED",
  "recommendation": "APPLY",
  "processed_at": "current ISO timestamp",
  "dossier_used": "filename.json"
}
```

## Output Folder Structure (per screenshot)

After full processing, each subfolder in `/output_results/` contains:

```
output_results/001_react_dev/
├── extracted_job.json      ← Always created (Step 1)
├── compatibility.json      ← Created if applicant gate passed (Step 3)
├── research.md             ← Created if compatibility gate passed (Step 5)
├── proposal.md             ← Created if compatibility gate passed (Step 6)
└── summary.json            ← Always created (final status)
```

For skipped jobs (either gate), the subfolder contains only:
```
output_results/002_wordpress_site/
├── extracted_job.json      ← Always created
└── summary.json            ← Shows why it was skipped
```

## Batch Processing Rules

When processing multiple screenshots:
1. List all images in `/upwork_ss/` (PNG, JPG, JPEG, WEBP)
2. List all existing subfolders in `/output_results/`
3. Process only screenshots that do not yet have a matching subfolder
4. Process in alphabetical order by filename
5. After all screenshots are processed, print a batch summary:

```
════════════════════════════════════════════
 BATCH COMPLETE
════════════════════════════════════════════
 Total screenshots:     X
 Already processed:     X
 Processed this run:    X
────────────────────────────────────────────
 PROPOSED:   X jobs (score 80+, <20 applicants)
 LOW_MATCH:  X jobs (score below 80)
 SKIPPED:    X jobs (20+ applicants)
════════════════════════════════════════════
```

## Error Handling

- If a screenshot is unreadable or not a job post → create `summary.json` with `"status": "ERROR"` and `"skip_reason": "Screenshot unreadable or not a job post"`. Do not stop the batch.
- If the dossier JSON is malformed → STOP and report: "Dossier file is invalid JSON. Fix before processing."
- If `/input_dossier/` has no valid `.json` files (excluding TEMPLATE_) → STOP and report: "No freelancer dossier found. Add a profile JSON to /input_dossier/."
- Never silently skip a step. Every step must complete or explicitly report failure.
