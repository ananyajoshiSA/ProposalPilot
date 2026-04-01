#!/usr/bin/env python3
"""
process_jobs.py — API-based pipeline for ProposalPilot.

Reads screenshots from upwork_ss/, processes each through the full pipeline
(extract → score → research → propose) using an LLM API, and saves results
to output_results/. Then calls generate_report.py to refresh the HTML page.

Supports: Anthropic Claude (default), OpenAI-compatible APIs, Google Gemini (free tier).

Usage:
    python scripts/process_jobs.py
    python scripts/process_jobs.py --provider openai
    python scripts/process_jobs.py --provider google
    python scripts/process_jobs.py --screenshot upwork_ss/myjob.png

Set your API key in .env or as an environment variable:
    ANTHROPIC_API_KEY=sk-ant-...
    OPENAI_API_KEY=sk-...
    GOOGLE_API_KEY=AIza...
"""

import argparse
import base64
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
SS_DIR = ROOT / "upwork_ss"
OUTPUT_DIR = ROOT / "output_results"
DOSSIER_DIR = ROOT / "input_dossier"


# ---------------------------------------------------------------------------
# Env / API key loading
# ---------------------------------------------------------------------------
def load_env():
    env_path = ROOT / ".env"
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, _, val = line.partition("=")
                os.environ.setdefault(key.strip(), val.strip())


# ---------------------------------------------------------------------------
# Dossier loader
# ---------------------------------------------------------------------------
def load_dossier() -> tuple[dict, str]:
    """Return (dossier_dict, filename). Uses most recently modified JSON, skips TEMPLATE_."""
    candidates = sorted(
        [f for f in DOSSIER_DIR.iterdir()
         if f.suffix == ".json" and not f.name.startswith("TEMPLATE_")],
        key=lambda f: f.stat().st_mtime,
        reverse=True,
    )
    if not candidates:
        print("ERROR: No dossier JSON found in input_dossier/. Add your profile first.")
        sys.exit(1)
    dossier_file = candidates[0]
    with open(dossier_file) as f:
        return json.load(f), dossier_file.name


# ---------------------------------------------------------------------------
# Screenshot discovery
# ---------------------------------------------------------------------------
def find_unprocessed(specific: str | None = None) -> list[Path]:
    # A folder counts as "done" only if it has a proposal.md or a SKIPPED summary
    done = set()
    if OUTPUT_DIR.exists():
        for d in OUTPUT_DIR.iterdir():
            if not d.is_dir():
                continue
            summary_path = d / "summary.json"
            if not summary_path.exists():
                continue
            try:
                s = json.loads(summary_path.read_text())
                status = s.get("status", "")
                # Only treat as done if successfully processed (not an error)
                if status in ("PROPOSED", "LOW_MATCH", "SKIPPED"):
                    done.add(d.name)
            except Exception:
                pass  # Malformed summary — reprocess

    images = []
    if specific:
        p = Path(specific)
        if not p.exists():
            print(f"ERROR: Screenshot not found: {specific}")
            sys.exit(1)
        images = [p]
    else:
        images = sorted([
            f for f in SS_DIR.iterdir()
            if f.is_file() and f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
        ])
    return [img for img in images if img.stem not in done]


# ---------------------------------------------------------------------------
# Provider abstraction
# ---------------------------------------------------------------------------
class LLMClient:
    def __init__(self, provider: str):
        self.provider = provider
        if provider == "anthropic":
            try:
                import anthropic
                api_key = os.environ.get("ANTHROPIC_API_KEY")
                if not api_key:
                    print("ERROR: ANTHROPIC_API_KEY not set. Add it to .env or export it.")
                    sys.exit(1)
                self.client = anthropic.Anthropic(api_key=api_key)
                self.model = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-6")
            except ImportError:
                print("ERROR: anthropic package not installed. Run: pip install anthropic")
                sys.exit(1)
        elif provider == "openai":
            try:
                from openai import OpenAI
                api_key = os.environ.get("OPENAI_API_KEY")
                if not api_key:
                    print("ERROR: OPENAI_API_KEY not set. Add it to .env or export it.")
                    sys.exit(1)
                base_url = os.environ.get("OPENAI_BASE_URL")
                self.client = OpenAI(api_key=api_key, base_url=base_url or None)
                self.model = os.environ.get("OPENAI_MODEL", "gpt-4o")
            except ImportError:
                print("ERROR: openai package not installed. Run: pip install openai")
                sys.exit(1)
        elif provider == "google":
            try:
                import google.generativeai as genai
                api_key = os.environ.get("GOOGLE_API_KEY")
                if not api_key:
                    print("ERROR: GOOGLE_API_KEY not set. Get a free key at https://aistudio.google.com/app/apikey and add it to .env.")
                    sys.exit(1)
                genai.configure(api_key=api_key)
                self.model = os.environ.get("GOOGLE_MODEL", "gemini-2.0-flash")
                self.client = genai.GenerativeModel(self.model)
                # Test the API key with a simple request
                print(f"  Testing Google API key...")
                try:
                    test_resp = self.client.generate_content("Say OK")
                    print(f"  API key working. Model: {self.model}")
                except Exception as e:
                    print(f"  API KEY ERROR: {e}")
                    sys.exit(1)
            except ImportError:
                print("ERROR: google-generativeai package not installed. Run: pip install google-generativeai")
                sys.exit(1)
        else:
            print(f"ERROR: Unknown provider '{provider}'. Use 'anthropic', 'openai', or 'google'.")
            sys.exit(1)

    def text(self, system: str, prompt: str) -> str:
        """Send a text-only message and return the response string."""
        if self.provider == "anthropic":
            resp = self.client.messages.create(
                model=self.model,
                max_tokens=2048,
                system=system,
                messages=[{"role": "user", "content": prompt}],
            )
            return resp.content[0].text.strip()
        elif self.provider == "google":
            resp = self.client.generate_content(f"{system}\n\n{prompt}")
            return resp.text.strip()
        else:
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt},
                ],
            )
            return resp.choices[0].message.content.strip()

    def vision(self, system: str, prompt: str, image_path: Path) -> str:
        """Send a message with an image and return the response string."""
        img_data = base64.standard_b64encode(image_path.read_bytes()).decode()
        suffix = image_path.suffix.lower().lstrip(".")
        mime = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp"}.get(suffix, "image/png")

        if self.provider == "anthropic":
            resp = self.client.messages.create(
                model=self.model,
                max_tokens=2048,
                system=system,
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "image", "source": {"type": "base64", "media_type": mime, "data": img_data}},
                        {"type": "text", "text": prompt},
                    ],
                }],
            )
            return resp.content[0].text.strip()
        elif self.provider == "google":
            import google.generativeai as genai
            image_part = {"mime_type": mime, "data": base64.standard_b64decode(img_data)}
            resp = self.client.generate_content([f"{system}\n\n{prompt}", image_part])
            return resp.text.strip()
        else:
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": [
                        {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{img_data}"}},
                        {"type": "text", "text": prompt},
                    ]},
                ],
            )
            return resp.choices[0].message.content.strip()


# ---------------------------------------------------------------------------
# Pipeline steps
# ---------------------------------------------------------------------------
def step_extract(llm: LLMClient, screenshot: Path) -> dict:
    """Step 1: Extract job details from screenshot."""
    system = "You are a job-listing data extraction engine. Return only valid JSON, no markdown fences."
    prompt = """Read this Upwork job screenshot carefully. Extract every visible piece of information.

Return ONLY a JSON object with these fields:
{
  "job_title": "string",
  "description": "string — full job description text",
  "budget_type": "fixed | hourly | not_specified",
  "budget_amount": "string — raw budget as displayed, or null",
  "skills_required": ["string"],
  "experience_level": "Entry | Intermediate | Expert | null",
  "estimated_duration": "string | null",
  "client_location": "string | null",
  "client_rating": "number | null",
  "client_spend_history": "string | null",
  "client_hires": "string | null",
  "proposals_submitted": "string | null",
  "posted_time": "string | null",
  "job_type": "one-time | ongoing | not_specified",
  "client_company_name": "string | null",
  "weekly_hours": "string | null"
}

Rules:
- Use exact values as shown, do not rephrase.
- If a field is not visible, set it to null.
- For proposals_submitted: convert ranges — "Less than 5" → "3", "5 to 10" → "8", "10 to 15" → "13", "15 to 20" → "18", "20 to 50" → "25", "50+" → "50".
- Return ONLY the JSON object."""
    raw = llm.vision(system, prompt, screenshot)
    # Strip markdown fences if model adds them anyway
    raw = re.sub(r"^```[a-z]*\n?", "", raw.strip())
    raw = re.sub(r"\n?```$", "", raw.strip())
    return json.loads(raw)


def step_score(llm: LLMClient, job: dict, dossier: dict) -> dict:
    """Step 2: Score the job against the freelancer profile."""
    system = "You are a freelancer-job fit scoring engine. Return only valid JSON, no markdown fences."
    prompt = f"""Score this job against the freelancer's profile.

FREELANCER PROFILE:
{json.dumps(dossier, indent=2)}

JOB DETAILS:
{json.dumps(job, indent=2)}

Score these 5 dimensions and calculate a weighted overall score:
- skill_match (weight 35%): 0-100, how well freelancer's skills match job requirements
- experience_level (weight 25%): 0-100, whether freelancer's experience depth matches
- budget_fit (weight 15%): 0-100, whether job budget aligns with freelancer's rate
- niche_relevance (weight 15%): 0-100, how similar this is to freelancer's past work
- location_timezone (weight 10%): 0-100, timezone/location compatibility

overall_score = (skill_match×0.35) + (experience_level×0.25) + (budget_fit×0.15) + (niche_relevance×0.15) + (location_timezone×0.10)
Round to nearest whole number.

Return ONLY this JSON:
{{
  "overall_score": number,
  "breakdown": {{
    "skill_match": number,
    "experience_level": number,
    "budget_fit": number,
    "niche_relevance": number,
    "location_timezone": number
  }},
  "strengths": ["specific strength 1", "specific strength 2", "specific strength 3"],
  "gaps": ["specific gap 1", "specific gap 2"],
  "recommendation": "APPLY | SKIP"
}}"""
    raw = llm.text(system, prompt)
    raw = re.sub(r"^```[a-z]*\n?", "", raw.strip())
    raw = re.sub(r"\n?```$", "", raw.strip())
    return json.loads(raw)


def step_research(llm: LLMClient, job: dict) -> str:
    """Step 3: Research the client/company from available job post details."""
    system = "You are a business analyst helping a freelancer understand a potential client before writing a proposal."
    prompt = f"""Analyse this job post and the client behind it. You don't have web access — work from the job description, company name (if visible), industry signals, and writing style.

JOB DETAILS:
{json.dumps(job, indent=2)}

Produce a research brief covering:
1. What the company/client likely does and who their customers are
2. Why they're hiring for this role right now — what problem are they trying to solve?
3. What they probably care most about in a hire (speed, quality, communication, domain expertise?)
4. Any brand voice or tone cues from their job description writing style
5. One specific insight that should shape the proposal hook

Keep it concise and practical. This is for internal use to write a better proposal."""
    return llm.text(system, prompt)


def step_propose(llm: LLMClient, job: dict, dossier: dict, score: dict, research: str) -> str:
    """Step 4: Generate the proposal."""
    prefs = dossier.get("proposal_preferences", {})
    tone = prefs.get("tone", "professional, warm, confident")
    max_words = prefs.get("max_words", 200)
    always_mention = prefs.get("always_mention", [])
    never_say = prefs.get("never_say", [])
    signature = prefs.get("signature_name", dossier.get("name", ""))

    system = "You are a proposal writer for a freelancer on Upwork. You write proposals that sound like a real human — specific, direct, and warm. Never generic."
    prompt = f"""Write an Upwork proposal for this job. Use the freelancer's real skills and experience only.

JOB DETAILS:
{json.dumps(job, indent=2)}

FREELANCER PROFILE:
{json.dumps(dossier, indent=2)}

COMPATIBILITY SCORE: {score.get("overall_score")}%
STRENGTHS IDENTIFIED: {json.dumps(score.get("strengths", []))}
GAPS IDENTIFIED: {json.dumps(score.get("gaps", []))}

CLIENT RESEARCH:
{research}

PROPOSAL REQUIREMENTS:
- Tone: {tone}
- Max words: {max_words}
- Always mention naturally: {always_mention}
- Never say: {never_say + ["I'm passionate about", "I'd love to", "I believe I'm the perfect fit", "With X years of experience", "I saw your job post", "Dear hiring manager", "I have expertise in"]}
- Do NOT claim skills listed in gaps
- Title: "# Proposal for: {job.get('job_title', 'this role')}" as first line

STRUCTURE (strictly follow):
1. Hook (1-2 sentences) — name the client's specific problem, reference something from their post or your research. No generic opener.
2. Proof (2-3 sentences) — connect the freelancer's actual past work/results to what this client needs. Use specific project names, numbers, or outcomes from the work_history.
3. Action plan (3-4 numbered steps) — concrete steps for THIS job. One short line each. No bold text in steps.
4. Close (1 sentence) — direct call to action with a specific suggested next step.
5. Sign-off: — {signature}

HUMAN WRITING STYLE RULES:
- Write like talking to one person, not an audience
- Short sentences mixed with longer ones — vary it naturally
- Use contractions: I'm, I've, don't, you'll
- No buzzwords: leverage, utilize, streamline, cutting-edge, synergy, holistic
- No filler: "In today's world", "Rest assured", "I am confident that"
- If it could apply to any job for any freelancer, rewrite it
- Starting a sentence with "And" or "But" is fine

Return ONLY the proposal text starting with the # title. No metadata footer."""
    return llm.text(system, prompt)


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------
def process_screenshot(llm: LLMClient, screenshot: Path, dossier: dict, dossier_file: str):
    folder_name = screenshot.stem
    out_dir = OUTPUT_DIR / folder_name
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n{'='*50}")
    print(f"Processing: {screenshot.name}")
    print(f"{'='*50}")

    # Step 1 — Extract
    print("  Step 1/4: Extracting job details...")
    try:
        job = step_extract(llm, screenshot)
    except Exception as e:
        print(f"  ERROR extracting: {e}")
        summary = {
            "screenshot": screenshot.name,
            "job_title": "Unknown",
            "status": "ERROR",
            "skip_reason": f"Extraction failed: {e}",
            "applicant_count": None,
            "applicant_gate": None,
            "compatibility_score": None,
            "compatibility_gate": None,
            "recommendation": "SKIP",
            "suggested_bid": None,
            "processed_at": datetime.now(timezone.utc).isoformat(),
            "dossier_used": dossier_file,
        }
        (out_dir / "summary.json").write_text(json.dumps(summary, indent=2))
        return

    (out_dir / "extracted_job.json").write_text(json.dumps(job, indent=2))

    job_title = job.get("job_title", "Unknown")
    raw_proposals = job.get("proposals_submitted", "0") or "0"
    try:
        applicant_count = int(re.sub(r"[^\d]", "", str(raw_proposals)) or "0")
    except ValueError:
        applicant_count = 0

    print(f"  Job: {job_title}")
    print(f"  Applicants: {applicant_count}")

    # Gate 1 — Applicants
    if applicant_count >= 20:
        print(f"  SKIPPED — too many applicants ({applicant_count})")
        summary = {
            "screenshot": screenshot.name,
            "job_title": job_title,
            "status": "SKIPPED",
            "skip_reason": f"Too many applicants ({applicant_count} already applied). Competition too high.",
            "applicant_count": applicant_count,
            "applicant_gate": "FAILED",
            "compatibility_score": None,
            "compatibility_gate": None,
            "recommendation": "SKIP",
            "suggested_bid": None,
            "processed_at": datetime.now(timezone.utc).isoformat(),
            "dossier_used": dossier_file,
        }
        (out_dir / "summary.json").write_text(json.dumps(summary, indent=2))
        return

    # Step 2 — Score
    print("  Step 2/4: Scoring compatibility...")
    try:
        score = step_score(llm, job, dossier)
    except Exception as e:
        print(f"  ERROR scoring: {e}")
        score = {"overall_score": 0, "breakdown": {}, "strengths": [], "gaps": [], "recommendation": "SKIP"}

    (out_dir / "compatibility.json").write_text(json.dumps(score, indent=2))
    overall = score.get("overall_score", 0)
    print(f"  Compatibility score: {overall}%")

    compat_gate = "PASSED" if overall >= 70 else "FAILED"
    status = "PROPOSED" if overall >= 70 else "LOW_MATCH"

    # Step 3 — Research (for all that pass applicant gate)
    print("  Step 3/4: Researching client...")
    try:
        research = step_research(llm, job)
        (out_dir / "research.md").write_text(f"# Client Research: {job.get('client_company_name', 'Unknown')}\n\n{research}")
    except Exception as e:
        print(f"  WARNING: Research failed ({e}), continuing with empty research")
        research = "No research available."

    # Step 4 — Proposal (for all that pass applicant gate)
    print("  Step 4/4: Writing proposal...")
    try:
        proposal = step_propose(llm, job, dossier, score, research)
        (out_dir / "proposal.md").write_text(proposal)
        print(f"  Proposal saved.")
    except Exception as e:
        print(f"  ERROR writing proposal: {e}")
        proposal = None

    # Summary
    summary = {
        "screenshot": screenshot.name,
        "job_title": job_title,
        "status": status,
        "skip_reason": None,
        "applicant_count": applicant_count,
        "applicant_gate": "PASSED",
        "compatibility_score": overall,
        "compatibility_gate": compat_gate,
        "recommendation": score.get("recommendation", "SKIP"),
        "suggested_bid": None,
        "processed_at": datetime.now(timezone.utc).isoformat(),
        "dossier_used": dossier_file,
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    print(f"  Done — {status} ({overall}%)")


def main():
    load_env()

    parser = argparse.ArgumentParser(description="ProposalPilot API pipeline")
    parser.add_argument("--provider", default=os.environ.get("LLM_PROVIDER", "anthropic"),
                        choices=["anthropic", "openai", "google"], help="LLM provider to use")
    parser.add_argument("--screenshot", default=None, help="Process a single specific screenshot")
    args = parser.parse_args()

    print(f"ProposalPilot — API mode ({args.provider})")

    dossier, dossier_file = load_dossier()
    print(f"Dossier loaded: {dossier_file} ({dossier.get('name', 'Unknown')})")

    llm = LLMClient(args.provider)
    OUTPUT_DIR.mkdir(exist_ok=True)

    screenshots = find_unprocessed(args.screenshot)
    if not screenshots:
        print("\nNo new screenshots to process. Drop images into upwork_ss/ and re-run.")
        return

    print(f"\nFound {len(screenshots)} screenshot(s) to process.")

    results = {"proposed": 0, "low_match": 0, "skipped": 0, "error": 0}
    for ss in screenshots:
        process_screenshot(llm, ss, dossier, dossier_file)
        # Tally from written summary
        summary_path = OUTPUT_DIR / ss.stem / "summary.json"
        if summary_path.exists():
            s = json.loads(summary_path.read_text())
            status = s.get("status", "ERROR").upper()
            if status == "PROPOSED":
                results["proposed"] += 1
            elif status == "LOW_MATCH":
                results["low_match"] += 1
            elif status == "SKIPPED":
                results["skipped"] += 1
            else:
                results["error"] += 1

    print(f"\n{'='*50}")
    print(f" BATCH COMPLETE")
    print(f"{'='*50}")
    print(f" Processed:  {len(screenshots)}")
    print(f" Proposed:   {results['proposed']}")
    print(f" Low match:  {results['low_match']}")
    print(f" Skipped:    {results['skipped']}")
    if results["error"]:
        print(f" Errors:     {results['error']}")
    print(f"{'='*50}")

    # Generate HTML report
    print("\nGenerating report...")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "generate_report.py")], check=True)
    print(f"Open: {OUTPUT_DIR / 'index.html'}")


if __name__ == "__main__":
    main()
