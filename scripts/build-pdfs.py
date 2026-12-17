#!/usr/bin/env python3
"""Build publication-quality Danish PDFs from the project's Markdown files using WeasyPrint."""

from pathlib import Path
import json
import re
import sys
import markdown
import weasyprint
from textual_variants import TV_CSS, TV_LEGEND_HTML, apply_textual_coloring, DISPUTED_VERSES

ROOT = Path(__file__).resolve().parent.parent

CSS = """
@page {
    size: A4;
    margin: 21mm 22mm 23mm 22mm;
    @top-left {
        content: string(doc-title);
        font-family: 'Noto Sans', sans-serif;
        font-size: 8pt;
        color: #6b655c;
        letter-spacing: 0.03em;
    }
    @top-right {
        content: "Nytestamentlig oversættelse (NA28 / SBLGNT)";
        font-family: 'Noto Sans', sans-serif;
        font-size: 8pt;
        color: #8a8378;
    }
    @bottom-center {
        content: "Side " counter(page) " af " counter(pages);
        font-family: 'Noto Sans', sans-serif;
        font-size: 8.5pt;
        color: #6b655c;
    }
}

@page :first {
    @top-left { content: none; }
    @top-right { content: none; }
}

body {
    font-family: 'Noto Serif', 'DejaVu Serif', serif;
    font-size: 10.5pt;
    line-height: 1.62;
    color: #1c1b18;
    margin: 0;
}

.doc-header {
    border-bottom: 1.5pt solid #8c6d46;
    padding-bottom: 10pt;
    margin-bottom: 18pt;
}

.doc-kicker {
    font-family: 'Noto Sans', sans-serif;
    font-size: 8.5pt;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #8c6d46;
    margin-bottom: 4pt;
}

.doc-title {
    string-set: doc-title content();
    font-family: 'Noto Serif Display', 'Noto Serif', serif;
    font-size: 21pt;
    font-weight: 700;
    line-height: 1.2;
    color: #181613;
    margin: 0 0 6pt 0;
}

.doc-subtitle {
    font-family: 'Noto Sans', sans-serif;
    font-size: 9.5pt;
    color: #5a554d;
    margin: 0;
}

h1 {
    font-family: 'Noto Serif Display', 'Noto Serif', serif;
    font-size: 17pt;
    font-weight: 700;
    color: #181613;
    margin: 0 0 12pt 0;
    padding-bottom: 6pt;
    border-bottom: 1pt solid #d8d0c3;
    break-after: avoid;
}

h2 {
    font-family: 'Noto Serif', serif;
    font-size: 13pt;
    font-weight: 700;
    color: #2c241b;
    margin: 16pt 0 8pt 0;
    break-after: avoid;
}

h3 {
    font-family: 'Noto Sans', sans-serif;
    font-size: 10.5pt;
    font-weight: 700;
    color: #7a542e;
    margin: 12pt 0 5pt 0;
    break-after: avoid;
}

p {
    margin: 0 0 8.5pt 0;
    text-align: justify;
    hyphens: auto;
}

ul, ol {
    margin: 0 0 10pt 0;
    padding-left: 18pt;
}

li {
    margin-bottom: 4pt;
}

hr {
    border: none;
    border-top: 0.75pt solid #d8d0c3;
    margin: 14pt 0;
}

blockquote {
    margin: 5pt 0 8pt 0;
    padding: 6pt 11pt;
    background: #f8f6f1;
    border-left: 2.5pt solid #8c6d46;
    color: #2b2722;
    font-size: 9.6pt;
    line-height: 1.5;
    break-inside: avoid;
}

blockquote p {
    margin: 0;
    text-align: left;
}

code {
    font-family: 'Noto Serif', 'DejaVu Serif', serif;
    font-size: 10pt;
    background: #f2eee6;
    padding: 0.5pt 3pt;
    border-radius: 2pt;
    color: #3a2e20;
}

strong {
    color: #151310;
}

/* Verse numbers & Greek blocks */
.verse-block {
    margin-bottom: 6.5pt;
    break-inside: avoid;
}

.verse-num {
    font-family: 'Noto Sans', sans-serif;
    font-weight: 700;
    font-size: 8.5pt;
    color: #8c6d46;
    margin-right: 3pt;
}

.greek-line {
    margin: 1.5pt 0 3pt 0;
    padding: 3.5pt 9pt;
    background: #f8f6f1;
    border-left: 2pt solid #8c6d46;
    font-size: 10pt;
    line-height: 1.46;
    color: #26313a;
    text-align: left;
}

.literal-line {
    margin: 0 0 2pt 0;
    padding-left: 11pt;
    font-size: 10pt;
    line-height: 1.5;
    color: #1c1b18;
    text-align: left;
}

.reading-text h2 {
    margin-top: 14pt;
    margin-bottom: 6pt;
    font-size: 12pt;
    color: #7a542e;
    border-bottom: 0.5pt solid #e4ddd2;
    padding-bottom: 2pt;
}

.reading-text p {
    font-size: 10.4pt;
    line-height: 1.62;
    margin-bottom: 8pt;
    text-align: justify;
}

.reading-text .verse-num {
    font-size: 8pt;
    vertical-align: super;
    line-height: 0;
    margin-right: 2pt;
    color: #8c6d46;
}

table {
    width: 100%;
    border-collapse: collapse;
    margin: 10pt 0 14pt 0;
    font-size: 8.8pt;
    line-height: 1.42;
}

thead {
    display: table-header-group;
}

tr {
    break-inside: avoid;
}

th {
    font-family: 'Noto Sans', sans-serif;
    font-weight: 700;
    text-align: left;
    background: #f3efe8;
    color: #2c241b;
    padding: 6pt 7pt;
    border-top: 1pt solid #8c6d46;
    border-bottom: 1pt solid #8c6d46;
}

td {
    padding: 5pt 7pt;
    border-bottom: 0.5pt solid #ded7cb;
    vertical-align: top;
}

td code {
    white-space: nowrap;
}

.section-break {
    page-break-before: always;
}

.notes-section {
    font-size: 9.8pt;
    line-height: 1.54;
}

.notes-section li {
    margin-bottom: 3pt;
}
"""


def md_to_html(md_text: str) -> str:
    return markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "smarty"],
    )


def strip_first_h1(md_text: str) -> tuple[str, str]:
    lines = md_text.splitlines()
    title = ""
    rest = []
    found = False
    for line in lines:
        if not found and line.startswith("# "):
            title = line[2:].strip()
            found = True
            continue
        rest.append(line)
    return title, "\n".join(rest).strip()


def escape_html(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def format_word_for_word_html(md_text: str) -> str:
    """Render 01-ord-for-ord.md (single- or multi-chapter) with grouped Greek + Danish verse blocks."""
    _, body = strip_first_h1(md_text)
    parts = body.split("\n---\n", 1)
    if len(parts) == 1:
        parts = body.split("---", 1)
    intro_html = md_to_html(parts[0])
    content_md = parts[1].strip() if len(parts) > 1 else ""

    # Split into sections by "## " headings
    sections = re.split(r"(?m)^##\s+", content_md)
    out = [intro_html, "<hr/>"]

    verse_pattern = re.compile(
        r"\*\*(\d+)\*\*\s*\n>\s*(.+?)\n\n(.+?)(?=\n\n\*\*\d+\*\*|\Z)",
        re.DOTALL,
    )

    for sec in sections:
        sec = sec.strip()
        if not sec:
            continue
        lines = sec.splitlines()
        heading = lines[0].strip()
        sec_body = "\n".join(lines[1:]).strip()
        out.append(f"<h2>{escape_html(heading)}</h2>")
        for match in verse_pattern.finditer(sec_body):
            vnum = match.group(1)
            greek = escape_html(match.group(2).strip())
            danish = escape_html(match.group(3).strip())
            out.append(
                f'<div class="verse-block">'
                f'<div class="greek-line"><span class="verse-num">{vnum}</span> {greek}</div>'
                f'<div class="literal-line">{danish}</div>'
                f'</div>'
            )

    return "\n".join(out)


def format_hverdagsdansk_html(md_text: str) -> str:
    """Render 02-hverdagsdansk.md with superscript verse numbers for clean reading flow."""
    _, body = strip_first_h1(md_text)
    parts = body.split("\n---\n", 1)
    if len(parts) == 1:
        parts = body.split("---", 1)
    intro_html = md_to_html(parts[0])
    trans_md = parts[1] if len(parts) > 1 else ""
    trans_html = md_to_html(trans_md)
    trans_html = re.sub(
        r"<strong>(\d+)</strong>\s*",
        r'<span class="verse-num">\1</span>',
        trans_html,
    )
    return f'{intro_html}<hr/><div class="reading-text">{trans_html}</div>'


def render_pdf(output_path: Path, kicker: str, title: str, subtitle: str, body_html: str) -> None:
    html = f"""<!DOCTYPE html>
<html lang="da">
<head>
<meta charset="utf-8" />
<title>{escape_html(title)}</title>
<style>{CSS}{TV_CSS}</style>
</head>
<body>
  <div class="doc-header">
    <div class="doc-kicker">{escape_html(kicker)}</div>
    <div class="doc-title">{escape_html(title)}</div>
    <div class="doc-subtitle">{escape_html(subtitle)}</div>
  </div>
  {body_html}
</body>
</html>
"""
    weasyprint.HTML(string=html, base_url=str(ROOT)).write_pdf(str(output_path))
    print(f"Skrev {output_path}")


def build_book_pdfs(book: dict, total_books: int) -> None:
    book_dir = ROOT / book["dir"]
    ord_path = book_dir / "01-ord-for-ord.md"
    hverdag_path = book_dir / "02-hverdagsdansk.md"
    noter_path = book_dir / "03-noter.md"
    if not (ord_path.exists() and hverdag_path.exists() and noter_path.exists()):
        return

    order_str = f"{book['order']:02d}"
    title_da = book["title_da"]
    slug = re.sub(r"^\d+-", "", book["dir"])

    ord_md = ord_path.read_text(encoding="utf-8")
    hverdag_md = hverdag_path.read_text(encoding="utf-8")
    noter_md = noter_path.read_text(encoding="utf-8")

    ord_html = apply_textual_coloring(format_word_for_word_html(ord_md), book["dir"])
    hverdag_html = apply_textual_coloring(format_hverdagsdansk_html(hverdag_md), book["dir"])
    if "txt-late" in hverdag_html or "txt-disputed" in hverdag_html:
        hverdag_html = TV_LEGEND_HTML + hverdag_html
    _, noter_body = strip_first_h1(noter_md)
    noter_body_clean = re.sub(r"\[([^\]]+)\]\(\./[^)]+\.md\)", r"\1", noter_body)
    noter_html = md_to_html(noter_body_clean)

    render_pdf(
        output_path=book_dir / "01-ord-for-ord.pdf",
        kicker=f"Skrift {order_str} af {total_books} · Trin 1",
        title=f"{title_da} — Konservativ ord-for-ord-oversættelse",
        subtitle="Kritisk koine-græsk grundtekst (NA28 / ECM / SBLGNT) med formel dansk gengivelse",
        body_html=ord_html,
    )

    render_pdf(
        output_path=book_dir / "02-hverdagsdansk.pdf",
        kicker=f"Skrift {order_str} af {total_books} · Trin 2",
        title=f"{title_da} — Hverdagsdansk udgave",
        subtitle="Nutidigt dansk udledt fra den konservative ord-for-ord-oversættelse",
        body_html=hverdag_html,
    )

    combined_html = (
        f"<h1>Trin 1: Konservativ ord-for-ord-oversættelse</h1>\n{ord_html}\n"
        f'<div class="section-break"></div>\n'
        f"<h1>Trin 2: Hverdagsdansk udgave</h1>\n{hverdag_html}\n"
        f'<div class="section-break"></div>\n'
        f'<div class="notes-section">\n<h1>Filologiske, historisk-kritiske og tekstkritiske noter</h1>\n{noter_html}\n</div>\n'
    )
    render_pdf(
        output_path=book_dir / f"{slug}-samlet.pdf",
        kicker=f"Skrift {order_str} af {total_books} · Samlet udgave",
        title=title_da,
        subtitle="Konservativ ord-for-ord-oversættelse, hverdagsdansk udgave samt filologiske og tekstkritiske noter",
        body_html=combined_html,
    )


def main() -> None:
    manifest_data = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    target_dirs = set(sys.argv[1:])

    # Always rebuild MANIFEST.pdf unless specific book dirs only were requested without "MANIFEST"
    if not target_dirs or "MANIFEST" in target_dirs:
        manifest_md = (ROOT / "MANIFEST.md").read_text(encoding="utf-8")
        manifest_title, manifest_body = strip_first_h1(manifest_md)
        render_pdf(
            output_path=ROOT / "MANIFEST.pdf",
            kicker="Projektmanifest · Videnskabelig nytestamentlig oversættelse",
            title=manifest_title,
            subtitle="Grundprincipper, tekstkritisk grundlag (NA28 / ECM / SBLGNT), to-trins-metode og rækkefølge",
            body_html=md_to_html(manifest_body),
        )

    books = manifest_data.get("books", [])
    total_books = len(books)
    for book in books:
        if book.get("status") != "completed":
            continue
        if target_dirs and book["dir"] not in target_dirs:
            continue
        build_book_pdfs(book, total_books)


if __name__ == "__main__":
    main()
