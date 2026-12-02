import importlib.util
import tempfile
import unittest
from pathlib import Path
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_site", ROOT / "scripts/build_site.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
FAKE = "+12025550123"

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.targets.append(dict(attrs).get("href", ""))

class SiteTests(unittest.TestCase):
    def test_invitation_and_disclosures(self):
        with tempfile.TemporaryDirectory() as directory:
            out = module.build(output=directory, number=FAKE)
            text = (out / "opt-in-review.html").read_text()
            for expected in (FAKE, "START", "STOP", "HELP", "Activation pending", "not yet operational", "Message frequency varies", "Message and data rates may apply.", "rogerwei489@gmail.com", "noindex,nofollow,noarchive", "proposed text"):
                self.assertIn(expected, text)
            self.assertNotIn("@@SMS_REVIEW_NUMBER@@", text)
            parser = Links()
            parser.feed(text)
            for target in parser.targets:
                if not target.startswith(("sms:", "mailto:", "https://", "#")):
                    self.assertTrue((out / target).is_file(), target)
            for name in ("index.html", "privacy.html", "terms.html"):
                self.assertEqual((ROOT / name).read_bytes(), (out / name).read_bytes())
                self.assertNotIn(FAKE, (out / name).read_text())
                self.assertNotIn("opt-in-review.html", (out / name).read_text())
    def test_missing_secret_omits_and_removes_review(self):
        with tempfile.TemporaryDirectory() as directory:
            out = module.build(output=directory, number=FAKE)
            self.assertTrue((out / "opt-in-review.html").exists())
            module.build(output=directory, number="")
            self.assertFalse((out / "opt-in-review.html").exists())
    def test_bad_number_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            for value in ("not a number", "<script>", "+12025550123 EXTRA"):
                with self.assertRaises(ValueError):
                    module.build(output=directory, number=value)
    def test_source_template_has_no_literal_number(self):
        import re
        text = (ROOT / "templates/opt-in-review.html").read_text()
        self.assertFalse(re.search(r"\+1\d{10}", text))
        self.assertIn("@@SMS_REVIEW_NUMBER@@", text)

if __name__ == "__main__":
    unittest.main()
