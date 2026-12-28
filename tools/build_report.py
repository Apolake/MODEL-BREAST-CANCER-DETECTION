"""Convert the Markdown files in ``docs`` to PDF with a headless Edge or Chrome browser.

Usage: python tools/build_report.py [name ...]   (default: report explanation)
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

DOCS = Path(__file__).resolve().parents[1] / "docs"
BROWSERS = [
    "msedge",
    "google-chrome",
    "chrome",
    "chromium",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]
STYLE = """
@page { size: A4; margin: 20mm 18mm; }
body { font: 10.5pt/1.5 "Segoe UI", Arial, sans-serif; color: #191919; }
h1 { font-size: 20pt; line-height: 1.25; }
h2 { font-size: 15pt; margin-top: 1.6em; border-bottom: 1px solid #ccc; padding-bottom: 3px; }
h3 { font-size: 12pt; margin-top: 1.4em; }
h1, h2, h3 { break-after: avoid; }
body.report h2:last-of-type { break-before: page; }
table { border-collapse: collapse; width: 100%; margin: 1em 0; font-size: 9pt; line-height: 1.35; }
th, td { border-bottom: 1px solid #ddd; padding: 5px 7px; text-align: left; vertical-align: top; }
th { border-bottom: 1.5px solid #666; }
tr, img { break-inside: avoid; }
p:has(> img) { text-align: center; break-after: avoid; }
img { max-width: 100%; max-height: 82mm; }
blockquote { margin: 1em 2em; }
code { font-size: 9pt; }
"""


def find_browser() -> str:
    """Return the first available Chromium-based browser."""
    for candidate in BROWSERS:
        if path := shutil.which(candidate):
            return path
    raise SystemExit("Edge or Chrome is needed to create the PDF.")


def build(name: str) -> None:
    """Render one Markdown file to HTML and print it to PDF."""
    text = (DOCS / f"{name}.md").read_text(encoding="utf-8")
    body = markdown.markdown(text, extensions=["tables", "sane_lists"])
    page = (
        f'<!doctype html><html lang="en"><meta charset="utf-8"><base href="{DOCS.as_uri()}/">'
        f'<title>{name}</title><style>{STYLE}</style><body class="{name}">{body}</body></html>'
    )
    target = DOCS / f"{name}.pdf"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        html = Path(folder) / "report.html"
        html.write_text(page, encoding="utf-8")
        command = [
            find_browser(),
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            "--allow-file-access-from-files",
            f"--user-data-dir={folder}/profile",
            f"--print-to-pdf={target}",
            html.as_uri(),
        ]
        subprocess.run(command, check=True, capture_output=True, timeout=120)
    print(f"wrote {target}")


if __name__ == "__main__":
    for document in sys.argv[1:] or ["report", "explanation"]:
        build(document)
