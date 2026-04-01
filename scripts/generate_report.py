#!/usr/bin/env python3
"""
generate_report.py — Generates a minimal static HTML report from output_results/.
Shows: header, screenshot, apply/skip verdict, and proposal.
"""

import base64
import json
import html
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "output_results"
SS_DIR = ROOT / "upwork_ss"


def load_job(folder: Path) -> dict | None:
    summary_path = folder / "summary.json"
    if not summary_path.exists():
        return None

    with open(summary_path) as f:
        summary = json.load(f)

    proposal = None
    proposal_path = folder / "proposal.md"
    if proposal_path.exists():
        with open(proposal_path) as f:
            proposal = f.read()

    return {"folder": folder.name, "summary": summary, "proposal": proposal}


def _normalize(s: str) -> str:
    """Collapse all whitespace variants (including Unicode) into regular spaces."""
    import re
    return re.sub(r"\s+", " ", s).strip()


def find_screenshot(filename: str, folder_name: str = "") -> Path | None:
    """Find the screenshot file in upwork_ss/."""
    targets = []
    if filename:
        targets.append(_normalize(Path(filename).stem))
    if folder_name:
        targets.append(_normalize(folder_name))

    for candidate in SS_DIR.iterdir():
        if candidate.is_file() and candidate.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
            norm = _normalize(candidate.stem)
            if norm in targets:
                return candidate
    return None


def has_screenshot(filename: str, folder_name: str = "") -> bool:
    return find_screenshot(filename, folder_name) is not None


def embed_image(filename: str, folder_name: str = "") -> str:
    """Return a base64 data URI for the screenshot using normalized name matching."""
    path = find_screenshot(filename, folder_name)
    if path is None:
        return ""
    suffix = path.suffix.lower().lstrip(".")
    mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "webp": "image/webp"}.get(suffix, "image/png")
    data = base64.b64encode(path.read_bytes()).decode()
    return f"data:{mime};base64,{data}"


def escape(text: str) -> str:
    return html.escape(text) if text else ""


def inline_format(text: str) -> str:
    """Convert inline **bold** markdown to <strong> tags."""
    import re
    result = escape(text)
    # Replace **text** with <strong>text</strong>
    result = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', result)
    return result


def proposal_to_html(md: str) -> str:
    import re
    lines = []
    # Stop at metadata block (--- followed by **Generated:** etc.)
    clean_lines = []
    for line in md.split("\n"):
        s = line.strip()
        # Skip metadata lines at the bottom
        if re.match(r'^\*\*(?:Generated|Dossier|Compatibility|Word count|Suggested Bid|Company Summary):', s):
            continue
        clean_lines.append(s)

    for s in clean_lines:
        if s.startswith("# "):
            continue  # Skip the title — already shown as card header
        elif s.startswith("## "):
            lines.append(f"<h4>{inline_format(s[3:])}</h4>")
        elif s.startswith("- "):
            lines.append(f"<li>{inline_format(s[2:])}</li>")
        elif re.match(r'^\d+\.', s):
            content = s[s.index('.') + 1:].strip()
            lines.append(f"<li>{inline_format(content)}</li>")
        elif s == "---":
            continue  # Skip horizontal rules (metadata separator)
        elif s == "":
            pass
        else:
            lines.append(f"<p>{inline_format(s)}</p>")
    return "\n".join(lines)


def verdict(status: str) -> tuple[str, str, str]:
    """Returns (label, color, bg) for the verdict badge."""
    s = status.upper()
    if s in ("APPLY", "PROPOSED"):
        return "Yes — Send Proposal", "#1b7a3d", "#eafaf1"
    if s == "LOW_MATCH":
        return "Low Match — Review First", "#b45309", "#fef9ec"
    return "No — Skip This One", "#c0392b", "#fdf0f0"


def build_card(job: dict, idx: int) -> str:
    s = job["summary"]
    title = escape(s.get("job_title", "Unknown Job"))
    status = s.get("status", "SKIPPED")
    score = s.get("compatibility_score")
    screenshot_file = s.get("screenshot", "")

    label, color, bg = verdict(status)

    # Screenshot — pass both filename and folder name for normalized matching
    img_data = embed_image(screenshot_file, job["folder"])
    img_html = f'<img src="{img_data}" alt="Job screenshot">' if img_data else '<div class="no-img">No screenshot available</div>'

    # Score text
    score_text = f" ({score}%)" if score is not None else ""

    # Proposal section
    if job["proposal"]:
        proposal_section = f"""<div class="proposal-body">{proposal_to_html(job["proposal"])}</div>"""
    else:
        proposal_section = '<div class="no-proposal">Proposal not generated — compatibility was too low at time of processing.</div>'

    return f"""
    <div class="card">
        <h2>{title}</h2>
        <div class="screenshot">{img_html}</div>
        <div class="verdict" style="color:{color};background:{bg};border:1px solid {color}20">
            {label}{score_text}
        </div>
        {proposal_section}
    </div>"""


def generate_html(jobs: list[dict]) -> str:
    cards = "".join(build_card(j, i) for i, j in enumerate(jobs))

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Proposal Writer</title>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f5f5f5; color: #222; }}

header {{
    background: #1a1a2e; color: #fff; padding: 20px 32px;
    font-size: 20px; font-weight: 700; letter-spacing: -0.3px;
}}

.container {{ max-width: 800px; margin: 32px auto; padding: 0 16px; }}

.card {{
    background: #fff; border-radius: 8px; margin-bottom: 24px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.08); overflow: hidden;
}}
.card h2 {{ padding: 20px 24px 0; font-size: 17px; font-weight: 600; }}

.screenshot {{ padding: 16px 24px; }}
.screenshot img {{ width: 100%; border-radius: 6px; border: 1px solid #e0e0e0; }}
.no-img {{ padding: 40px; text-align: center; color: #999; background: #fafafa; border-radius: 6px; font-size: 14px; }}

.verdict {{
    margin: 0 24px 16px; padding: 10px 16px; border-radius: 6px;
    font-size: 15px; font-weight: 600; text-align: center;
}}

.proposal-body {{
    margin: 0 24px 20px; padding: 20px; font-size: 14px; line-height: 1.7; color: #333;
    background: #fafafa; border-radius: 6px; border: 1px solid #e8e8e8;
}}
.no-proposal {{ margin: 0 24px 20px; padding: 14px 16px; font-size: 14px; color: #999; background: #fafafa; border-radius: 6px; text-align: center; font-style: italic; }}
.proposal-body h3 {{ font-size: 15px; margin-bottom: 10px; }}
.proposal-body h4 {{ font-size: 14px; margin: 14px 0 6px; color: #555; }}
.proposal-body p {{ margin-bottom: 8px; }}
.proposal-body li {{ margin-left: 20px; margin-bottom: 4px; }}
.proposal-body hr {{ border: none; border-top: 1px solid #eee; margin: 16px 0; }}



@media (max-width: 600px) {{
    .container {{ padding: 0 8px; margin: 16px auto; }}
    .card h2 {{ font-size: 15px; }}
}}
</style>
</head>
<body>

<header>Proposal Writer</header>

<div class="container">
    {cards}
</div>

</body>
</html>"""


def get_current_screenshots() -> set[str]:
    """Return normalized stems of all screenshots currently in upwork_ss/."""
    stems = set()
    if not SS_DIR.exists():
        return stems
    for f in SS_DIR.iterdir():
        if f.is_file() and f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
            stems.add(_normalize(f.stem))
    return stems


def main():
    if not OUTPUT_DIR.exists():
        print(f"Output directory not found: {OUTPUT_DIR}")
        return

    current_ss = get_current_screenshots()

    jobs = []
    for entry in sorted(OUTPUT_DIR.iterdir()):
        if entry.is_dir() and not entry.name.startswith("_"):
            job = load_job(entry)
            if not job:
                continue
            # Only show jobs whose screenshot still exists in upwork_ss/
            ss_name = job["summary"].get("screenshot", "")
            folder_norm = _normalize(entry.name)
            ss_norm = _normalize(Path(ss_name).stem) if ss_name else ""
            if ss_norm not in current_ss and folder_norm not in current_ss:
                continue
            jobs.append(job)

    if not jobs:
        print("No processed jobs found in output_results/")
        return

    out_path = OUTPUT_DIR / "index.html"
    with open(out_path, "w") as f:
        f.write(generate_html(jobs))

    print(f"Report generated: {out_path}")
    print(f"  {len(jobs)} jobs total")


if __name__ == "__main__":
    main()
