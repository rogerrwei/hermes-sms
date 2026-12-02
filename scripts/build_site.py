"""Render optional review proof without storing its phone number in source."""
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def build(source=ROOT, output=None, number=None):
    source = Path(source)
    output = Path(output) if output is not None else source / "_site"
    value = os.environ.get("SMS_REVIEW_NUMBER", "") if number is None else number
    if value and not re.fullmatch(r"\+1[2-9]\d{9}", value):
        raise ValueError("Invalid review number format")
    output.mkdir(parents=True, exist_ok=True)
    for name in ("index.html", "privacy.html", "terms.html", ".nojekyll"):
        shutil.copyfile(source / name, output / name)
    proof = output / "opt-in-review.html"
    if value:
        template = (source / "templates/opt-in-review.html").read_text()
        assert "@@SMS_REVIEW_NUMBER@@" in template
        rendered = template.replace("@@SMS_REVIEW_NUMBER@@", value)
        assert "@@SMS_REVIEW_NUMBER@@" not in rendered
        proof.write_text(rendered)
    elif proof.exists():
        proof.unlink()
    return output

if __name__ == "__main__":
    build()
    print("Static site built; optional review page controlled by secret availability.")
