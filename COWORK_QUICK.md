Process ALL new screenshots in `/upwork_ss/` that don't have results yet. If there are multiple screenshots, process each one separately through the full pipeline. Each screenshot gets its own subfolder in `/output_results/`.

## Setup
- Read `PROCESSING_INSTRUCTIONS.md` for the full extraction and scoring workflow.
- Read the freelancer profile from `/input_dossier/` (use the most recently modified `.json` file, ignore TEMPLATE_).
- Save all results to `/output_results/`. One subfolder per screenshot, named after the screenshot filename (without extension).

## Gate Rules
- **Applicant gate:** Skip if 20+ applicants.
- **Compatibility threshold:** Use **70%** (not 80%).
- **Proposal for all:** Generate a proposal for EVERY job that passes the applicant gate, regardless of compatibility score — even low-match jobs get a proposal.

## Research Rules (Step 5 — do this BEFORE writing the proposal)

Research is mandatory for every job that gets a proposal. Do not skip this step.

1. Search for the client's company name (if visible in the screenshot).
2. Find out what the company does, who their customers are, and what problems they solve.
3. Look for recent news, product launches, or hiring patterns that reveal what they care about right now.
4. Identify the client's likely pain point — why are they hiring for this role? What's broken or missing?
5. Note any brand voice cues, industry jargon, or specific language the client uses in their job post.

Save findings in `research.md`. Use these insights directly in the proposal — the hook and proof sections should reference specific details you found, not generic assumptions.

## Proposal Quality Rules

Write proposals that sound like a real human wrote them. Every sentence must earn its place. The client should feel like you read their post carefully, understood their problem, and are speaking directly to them — not pasting a template.

**Structure (strictly follow this order):**
1. **Hook** (1–2 sentences) — Name the client's specific problem from the job post. Reference a detail from your research if possible. No generic openers.
2. **Proof** (2–3 sentences) — Connect the freelancer's actual past work or skills (from the dossier) to what this client needs. Use specific outcomes, numbers, or project names from the dossier's `work_history`. Never invent experience.
3. **Action plan** (3–4 numbered steps) — Concrete steps for THIS job. Each step is one short line. No bold text inside steps — just plain text.
4. **Close** (1 sentence) — Confident, direct call to action. Suggest a specific next step.
5. **Sign-off** — Use the `signature_name` from the dossier's `proposal_preferences`.

**Human writing style — critical:**
- Write like you're talking to one person, not an audience.
- Use short, direct sentences. Vary sentence length naturally.
- Use contractions (I'm, I've, don't, won't) — stiff formal language sounds robotic.
- Start some sentences with "And", "But", "So" — real people do this.
- Avoid perfect parallel structure in every list — it's an AI tell.
- No buzzwords: don't say "leverage", "utilize", "streamline", "cutting-edge", "holistic", "synergy".
- No filler phrases: "In today's fast-paced world", "I am confident that", "Rest assured".
- Read the proposal back — if it sounds like it could be about any job for any freelancer, rewrite it.

**Tone and style:**
- Use the `tone` value from the dossier's `proposal_preferences`.
- Stay under the `max_words` limit from the dossier's `proposal_preferences`.
- Always naturally include items from `always_mention` in the dossier.
- Write in short paragraphs. No walls of text.
- Be specific — replace vague claims with concrete details from the dossier.

**Never do these:**
- Never open with "I saw your job post" or any variant.
- Never use "I'm passionate about", "I'd love to", "I believe I'm the perfect fit", "With X years of experience".
- Never repeat the job title back to the client.
- Never claim skills the freelancer doesn't have in the dossier.
- Never use filler sentences that could apply to any job.
- If a gap was identified in the compatibility scoring, do NOT claim that skill in the proposal.

## Proposal File Format

Save `proposal.md` with ONLY the proposal text. No metadata block at the bottom.

```
# Proposal for: [Job Title]

[proposal text — plain paragraphs and numbered steps only]

— [signature_name]
```

Do NOT append Generated/Dossier/Compatibility/Word count lines. That metadata belongs in `summary.json` only.

## Summary File Format

Save `summary.json` with these exact fields:
```json
{
  "screenshot": "filename.png",
  "job_title": "from extracted data",
  "status": "PROPOSED or LOW_MATCH or SKIPPED",
  "skip_reason": null,
  "applicant_count": 0,
  "applicant_gate": "PASSED or FAILED",
  "compatibility_score": 0,
  "compatibility_gate": "PASSED or FAILED",
  "recommendation": "APPLY or SKIP",
  "suggested_bid": "$X/hr or $X fixed",
  "processed_at": "ISO timestamp",
  "dossier_used": "filename.json"
}
```

## Batch Processing

When multiple screenshots exist in `/upwork_ss/`:
1. List all image files (PNG, JPG, JPEG, WEBP).
2. Skip any that already have a matching subfolder in `/output_results/`.
3. Process each remaining screenshot through the full pipeline (extract → score → research → propose).
4. After all are done, print a summary showing how many were processed, proposed, and skipped.
