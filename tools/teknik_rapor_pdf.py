# -*- coding: utf-8 -*-
"""
docs/teknik_rapor.md -> docs/teknik_rapor.pdf

README PDF aracinin (tools/readme_pdf.py) donusturme adimlarini kullanir;
ustune kapak sayfasi ve sayfa numarasi stili ekler.
    python tools/teknik_rapor_pdf.py
"""
import subprocess
import sys
from pathlib import Path

import markdown

sys.path.insert(0, str(Path(__file__).resolve().parent))
import readme_pdf as rp  # noqa: E402

PROJE = rp.PROJE
GIRDI = PROJE / "docs" / "teknik_rapor.md"
HTML = PROJE / "docs" / "teknik_rapor.html"
PDF = PROJE / "docs" / "teknik_rapor.pdf"

EK_CSS = """
.kapak { height: 240mm; display: flex; flex-direction: column; justify-content: center;
         page-break-after: always; border-left: 8px solid #d9622b; padding-left: 14mm; }
.kapak .ust { color: #a9461a; font-weight: 600; letter-spacing: 2px; font-size: 11pt; margin: 0; }
.kapak .baslik { font-size: 30pt; line-height: 1.15; border: 0; margin: 8px 0 14px; color: #1a2233; }
.kapak .alt { font-size: 13pt; color: #4a5568; max-width: 150mm; margin: 0 0 30mm; }
.kapak .kaynak { font-size: 10pt; color: #4a5568; margin: 0; }
h2 { color: #1a2233; }
h2:not(:first-of-type) { page-break-before: auto; }
img { max-height: 120mm; width: auto; }
"""


def main():
    md = rp.girinti_duzelt(GIRDI.read_text(encoding="utf-8"))
    govde = markdown.markdown(md, extensions=["tables", "fenced_code", "sane_lists"])
    HTML.write_text(f"""<!doctype html><html lang="tr"><head><meta charset="utf-8">
<base href="{PROJE.as_uri()}/">
<title>Teknik Rapor — İstanbul Deprem Yardım Rota Analizi, Kadıköy</title>
<style>{rp.CSS}{EK_CSS}</style></head><body>{govde}</body></html>""", encoding="utf-8")
    subprocess.run([rp.tarayici_bul(), "--headless=new", "--disable-gpu",
                    "--no-pdf-header-footer", f"--print-to-pdf={PDF}", HTML.as_uri()],
                   check=True, capture_output=True)
    print(f"PDF: {PDF.relative_to(PROJE)} ({PDF.stat().st_size / 1e3:.0f} KB)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
