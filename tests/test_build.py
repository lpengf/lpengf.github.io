import importlib.util
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("journal_build", ROOT / "scripts/build.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ("href", "src") and value:
                self.links.append(value)


class BuildTests(unittest.TestCase):
    def test_markdown(self):
        result = build.markdown("## 标题\n\n- 一\n- 二\n\n<script>")
        self.assertIn("<h2>标题</h2>", result)
        self.assertIn("<li>一</li>", result)
        self.assertIn("&lt;script&gt;", result)
        self.assertNotIn('href="javascript:', build.inline("[x](javascript:alert)"))

    def test_build_and_links(self):
        subprocess.run([sys.executable, str(ROOT / "scripts/build.py")], check=True)
        docs = ROOT / "site"
        for page in docs.rglob("*.html"):
            parser = Links()
            parser.feed(page.read_text(encoding="utf-8"))
            for link in parser.links:
                url = urlsplit(link)
                if not url.scheme and url.path:
                    target = (page.parent / url.path).resolve()
                    self.assertTrue(target.exists(), f"{page}: {link}")


if __name__ == "__main__":
    unittest.main()
