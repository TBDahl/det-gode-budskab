#!/usr/bin/env python3
"""Compile complete New Testament volumes (Ord-for-ord without Greek + notes, and Hverdagsdansk) in Markdown and PDF."""

from pathlib import Path
import json
import re
import markdown
import weasyprint
from textual_variants import TV_CSS, TV_LEGEND_HTML, apply_textual_coloring, DISPUTED_VERSES

ROOT = Path(__file__).resolve().parent.parent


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


def strip_greek_from_ord_for_ord(md_text: str) -> tuple[str, str]:
    """Return (intro_md, verses_md_without_greek) from a book's 01-ord-for-ord.md."""
    _, body = strip_first_h1(md_text)
    parts = body.split("\n---\n", 1)
    if len(parts) == 1:
        parts = body.split("---", 1)
    intro_md = parts[0].strip()
    content_md = parts[1].strip() if len(parts) > 1 else ""

    # Remove Greek blockquote lines (> ...) that follow **N**
    lines = content_md.splitlines()
    out_lines: list[str] = []
    skip_blank_after_greek = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("> "):
            skip_blank_after_greek = True
            continue
        if skip_blank_after_greek and stripped == "":
            skip_blank_after_greek = False
            continue
        skip_blank_after_greek = False
        # Demote ## headings to ### so # is Book and ## is Section/Chapter
        if line.startswith("## "):
            out_lines.append("### " + line[3:])
        else:
            out_lines.append(line)

    # Combine **N** line with the following Danish verse line into a clean **N** text paragraph
    cleaned_lines: list[str] = []
    i = 0
    while i < len(out_lines):
        cur = out_lines[i].strip()
        m = re.match(r"^\*\*(\d+)\*\*$", cur)
        if m and i + 1 < len(out_lines) and out_lines[i + 1].strip():
            vnum = m.group(1)
            vtext = out_lines[i + 1].strip()
            cleaned_lines.append(f"**{vnum}** {vtext}")
            i += 2
        else:
            cleaned_lines.append(out_lines[i])
            i += 1

    return intro_md, "\n".join(cleaned_lines).strip()


def clean_notes_md(noter_md: str) -> str:
    """Strip top H1, intro boilerplate links, and demote headings for inclusion under a book."""
    _, body = strip_first_h1(noter_md)
    parts = body.split("\n---\n", 1)
    if len(parts) > 1:
        body = parts[1].strip()
    body = re.sub(r"\[([^\]]+)\]\(\./[^)]+\.md\)", r"\1", body)
    out_lines = []
    for line in body.splitlines():
        if line.startswith("### "):
            out_lines.append("#### " + line[4:])
        elif line.startswith("## "):
            out_lines.append("### " + line[3:])
        else:
            out_lines.append(line)
    return "\n".join(out_lines).strip()


def format_hverdagsdansk_book(hverdag_md: str) -> tuple[str, str]:
    """Return (intro_md, reading_md) with ## demoted to ###."""
    _, body = strip_first_h1(hverdag_md)
    parts = body.split("\n---\n", 1)
    if len(parts) == 1:
        parts = body.split("---", 1)
    intro_md = parts[0].strip()
    content_md = parts[1].strip() if len(parts) > 1 else ""
    out_lines = []
    for line in content_md.splitlines():
        if line.startswith("## "):
            out_lines.append("### " + line[3:])
        else:
            out_lines.append(line)
    return intro_md, "\n".join(out_lines).strip()


def parse_notes_by_chapter(noter_md: str) -> tuple[dict[int, str], str]:
    """Return ({chapter_num: notes_md}, fallback_single_chapter_notes_md) from 03-noter.md."""
    _, body = strip_first_h1(noter_md)
    m2 = re.search(r"^##\s+2\.\s+[^\n]+\n", body, re.M)
    sec2 = body[m2.end():].strip() if m2 else body
    sec2 = re.sub(r"\[([^\]]+)\]\(\./[^)]+\.md\)", r"\1", sec2)
    parts = re.split(r"^###\s+Kapitel\s+(\d+)\s*$", sec2, flags=re.M)
    if len(parts) == 1:
        return {}, sec2
    ch_map: dict[int, str] = {}
    i = 1
    while i < len(parts):
        ch_num = int(parts[i])
        ch_body = parts[i + 1].strip() if i + 1 < len(parts) else ""
        ch_map[ch_num] = ch_body
        i += 2
    return ch_map, ""


def format_hverdagsdansk_study_book(h_intro: str, h_text: str, noter_md: str, book_dir: str) -> tuple[str, str]:
    """Return (study_md, study_html) with chapter notes placed directly under each chapter."""
    ch_notes, single_notes = parse_notes_by_chapter(noter_md)
    intro_html = markdown.markdown(h_intro, extensions=["tables", "fenced_code", "smarty"])

    if not ch_notes:
        text_html = markdown.markdown(h_text, extensions=["tables", "fenced_code", "smarty"])
        text_html = re.sub(r"<strong>(\d+)</strong>\s*", r'<span class="verse-num">\1</span>', text_html)
        text_html = apply_textual_coloring(text_html, book_dir)
        notes_html = markdown.markdown(single_notes, extensions=["tables", "fenced_code", "smarty"])
        study_md = f"{h_intro}\n\n{h_text}\n\n#### Noter\n\n{single_notes}"
        study_html = (
            f"{intro_html}{text_html}"
            f'<div class="chapter-notes"><div class="chapter-notes-title">Noter</div>{notes_html}</div>'
        )
        return study_md, study_html

    ch_parts = re.split(r"^(###\s+Kapitel\s+(\d+)\s*)$", h_text, flags=re.M)
    md_out = [h_intro, ""]
    html_out = [intro_html]
    if ch_parts[0].strip():
        md_out.append(ch_parts[0].strip())
        html_out.append(markdown.markdown(ch_parts[0].strip(), extensions=["tables", "fenced_code", "smarty"]))

    i = 1
    while i < len(ch_parts):
        heading = ch_parts[i].strip()
        ch_num = int(ch_parts[i + 1])
        ch_body = ch_parts[i + 2].strip() if i + 2 < len(ch_parts) else ""
        ch_md = f"{heading}\n\n{ch_body}"
        ch_html = markdown.markdown(ch_md, extensions=["tables", "fenced_code", "smarty"])
        ch_html = re.sub(r"<strong>(\d+)</strong>\s*", r'<span class="verse-num">\1</span>', ch_html)
        ch_html = apply_textual_coloring(ch_html, book_dir)
        html_out.append(ch_html)
        md_out.append(ch_md)

        if ch_num in ch_notes and ch_notes[ch_num]:
            n_md = ch_notes[ch_num]
            n_html = markdown.markdown(n_md, extensions=["tables", "fenced_code", "smarty"])
            html_out.append(
                f'<div class="chapter-notes"><div class="chapter-notes-title">Noter til kapitel {ch_num}</div>{n_html}</div>'
            )
            md_out.append(f"#### Noter til kapitel {ch_num}\n\n{n_md}")
        i += 3

    return "\n\n".join(md_out), "\n".join(html_out)


CSS = """
@page {
    size: A4;
    margin: 20mm 21mm 22mm 21mm;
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

@page cover {
    margin: 20mm 21mm 22mm 21mm;
    background: #ffffff;
    @top-left { content: none; }
    @top-right { content: none; }
    @bottom-center { content: none; }
}

@page backcover {
    margin: 20mm 21mm 22mm 21mm;
    background: #ffffff;
    @top-left { content: none; }
    @top-right { content: none; }
    @bottom-center { content: none; }
}

.cover-page {
    page: cover;
    page-break-after: always;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    height: 255mm;
    text-align: center;
    background: #ffffff;
}

.cover-title {
    font-family: 'Noto Serif Display', 'Noto Serif', serif;
    font-size: 30pt;
    font-weight: 400;
    letter-spacing: 0.06em;
    color: #b8b8b8;
    margin: 0;
}

.back-cover-page {
    page: backcover;
    page-break-before: always;
    height: 255mm;
    background: #ffffff;
}

body {
    font-family: 'Noto Serif', 'DejaVu Serif', serif;
    font-size: 10pt;
    line-height: 1.58;
    color: #1c1b18;
    margin: 0;
}

.doc-header {
    border-bottom: 1.5pt solid #8c6d46;
    padding-bottom: 12pt;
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
    font-size: 22pt;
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

.book-start {
    page-break-before: always;
}

h1 {
    font-family: 'Noto Serif Display', 'Noto Serif', serif;
    font-size: 18pt;
    font-weight: 700;
    color: #181613;
    margin: 0 0 10pt 0;
    padding-bottom: 5pt;
    border-bottom: 1.2pt solid #8c6d46;
    break-after: avoid;
}

h2 {
    font-family: 'Noto Serif', serif;
    font-size: 13pt;
    font-weight: 700;
    color: #2c241b;
    margin: 14pt 0 7pt 0;
    break-after: avoid;
}

h3 {
    font-family: 'Noto Sans', sans-serif;
    font-size: 10.8pt;
    font-weight: 700;
    color: #4a3d2f;
    margin: 12pt 0 5pt 0;
    break-after: avoid;
}

h4 {
    font-family: 'Noto Sans', sans-serif;
    font-size: 9.8pt;
    font-weight: 700;
    color: #6b5842;
    margin: 9pt 0 4pt 0;
    break-after: avoid;
}

p {
    margin: 0 0 6.5pt 0;
    text-align: justify;
    hyphens: auto;
}

blockquote {
    margin: 6pt 0 10pt 0;
    padding: 7pt 11pt;
    background: #f7f4ee;
    border-left: 2.5pt solid #8c6d46;
    font-size: 9.3pt;
    line-height: 1.5;
    color: #3a352e;
}

.verse-num {
    font-family: 'Noto Sans', sans-serif;
    font-size: 7.5pt;
    font-weight: 700;
    color: #8c6d46;
    vertical-align: super;
    margin-right: 2pt;
    line-height: 0;
}

.notes-block {
    margin-top: 14pt;
    padding-top: 8pt;
    border-top: 0.8pt solid #d8d0c3;
    font-size: 9.2pt;
    line-height: 1.48;
}

.notes-block li {
    margin-bottom: 3pt;
}

.chapter-notes {
    margin: 9pt 0 14pt 0;
    padding: 8pt 11pt;
    background: #faf8f4;
    border-top: 1pt solid #d8d0c3;
    border-bottom: 0.6pt solid #e4ddd0;
    font-family: 'Noto Sans', sans-serif;
    font-size: 8.4pt;
    line-height: 1.46;
    color: #3a352e;
}

.chapter-notes-title {
    font-size: 8pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #8c6d46;
    margin: 0 0 4pt 0;
}

.chapter-notes h3 {
    font-size: 8.6pt;
    font-weight: 700;
    color: #6b5131;
    margin: 6pt 0 3pt 0;
}

.chapter-notes ul {
    margin: 0 0 4pt 0;
    padding-left: 14pt;
}

.chapter-notes li {
    margin-bottom: 2.5pt;
}

.chapter-notes code {
    font-family: 'Noto Serif', serif;
    font-size: 8.5pt;
    background: transparent;
    color: #1c1b18;
}

.toc ul {
    columns: 2;
    column-gap: 18pt;
    padding-left: 16pt;
    font-size: 9.5pt;
}

.toc li {
    margin-bottom: 3pt;
    break-inside: avoid;
}
""" + TV_CSS


def render_volume_pdf(output_path: Path, kicker: str, title: str, subtitle: str, body_html: str) -> None:
    html = f"""<!DOCTYPE html>
<html lang="da">
<head>
<meta charset="utf-8" />
<title>{title}</title>
<style>{CSS}</style>
</head>
<body>
  <div class="cover-page">
    <div class="cover-title">Det Gode Budskab</div>
  </div>
  <div class="doc-header">
    <div class="doc-kicker">{kicker}</div>
    <div class="doc-title">{title}</div>
    <div class="doc-subtitle">{subtitle}</div>
  </div>
  {body_html}
  <div class="back-cover-page"></div>
</body>
</html>
"""
    weasyprint.HTML(string=html, base_url=str(ROOT)).write_pdf(str(output_path))
    print(f"Skrev {output_path}")


CANONICAL_ORDER = [
    "25-matthaeusevangeliet",
    "23-markusevangeliet",
    "27-lukasevangeliet",
    "24-johannesevangeliet",
    "26-apostlenes-gerninger",
    "21-romerbrevet",
    "20-1-korintherbrev",
    "18-2-korintherbrev",
    "16-galaterbrevet",
    "17-efeserbrevet",
    "12-filipperbrevet",
    "10-kolossenserbrevet",
    "09-1-thessalonikerbrev",
    "06-2-thessalonikerbrev",
    "11-1-timotheusbrev",
    "08-2-timotheusbrev",
    "05-titusbrevet",
    "03-filemonbrevet",
    "19-hebraeerbrevet",
    "14-jakobsbrevet",
    "13-1-petersbrev",
    "07-2-petersbrev",
    "15-1-johannesbrev",
    "02-2-johannesbrev",
    "01-3-johannesbrev",
    "04-judasbrevet",
    "22-johannes-aabenbaring",
]


def main() -> None:
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    by_dir = {b["dir"]: b for b in manifest["books"]}
    books = [by_dir[d] for d in CANONICAL_ORDER]

    ord_md_parts = [
        "# Det Nye Testamente — Ord for ord (uden græsk, med noter)",
        "",
        "- **Tekstgrundlag:** Kritisk koine-græsk grundtekst (NA28 / ECM / SBLGNT)",
        "- **Indhold:** Alle 27 nytestamentlige skrifter i traditionel kanonisk rækkefølge, i konservativ ord-for-ord-oversættelse uden græsk grundtekst, efterfulgt af hvert skrifts filologiske, historisk-kritiske og tekstkritiske noter.",
        "- **Konventioner:** Underforståede danske ord, som ikke står eksplicit i den græske tekst, er markeret i `[kantede parenteser]`.",
        "",
        "## Indhold",
        "",
    ]
    hverdag_md_parts = [
        "# Det Nye Testamente — Hverdagsdansk udgave",
        "",
        "- **Tekstgrundlag:** Kritisk koine-græsk grundtekst (NA28 / ECM / SBLGNT)",
        "- **Indhold:** Alle 27 nytestamentlige skrifter i traditionel kanonisk rækkefølge, gengivet i naturligt, nutidigt dansk udledt fra den konservative ord-for-ord-oversættelse.",
        "",
        "## Indhold",
        "",
    ]
    study_md_parts = [
        "# Det Nye Testamente — Hverdagsdansk (Studieudgave med kapitelnoter)",
        "",
        "- **Tekstgrundlag:** Kritisk koine-græsk grundtekst (NA28 / ECM / SBLGNT)",
        "- **Indhold:** Alle 27 nytestamentlige skrifter i traditionel kanonisk rækkefølge på naturligt, nutidigt dansk med filologiske, historisk-kritiske og tekstkritiske noter placeret direkte under hvert kapitel.",
        "",
        "## Indhold",
        "",
    ]

    for idx, b in enumerate(books, start=1):
        anchor = re.sub(r"^\d+-", "", b["dir"])
        line = f"{idx}. [{b['title_da']}](#{anchor})"
        ord_md_parts.append(line)
        hverdag_md_parts.append(line)
        study_md_parts.append(line)

    ord_html_parts = [
        '<div class="toc"><h2>Indhold</h2><ul>'
        + "".join(f"<li>{idx}. {b['title_da']}</li>" for idx, b in enumerate(books, start=1))
        + "</ul></div>"
        + TV_LEGEND_HTML
    ]
    hverdag_html_parts = [
        '<div class="toc"><h2>Indhold</h2><ul>'
        + "".join(f"<li>{idx}. {b['title_da']}</li>" for idx, b in enumerate(books, start=1))
        + "</ul></div>"
        + TV_LEGEND_HTML
    ]
    study_html_parts = [
        '<div class="toc"><h2>Indhold</h2><ul>'
        + "".join(f"<li>{idx}. {b['title_da']}</li>" for idx, b in enumerate(books, start=1))
        + "</ul></div>"
        + TV_LEGEND_HTML
    ]

    for idx, b in enumerate(books, start=1):
        bdir = ROOT / b["dir"]
        title_da = b["title_da"]
        order = idx

        ord_raw = (bdir / "01-ord-for-ord.md").read_text(encoding="utf-8")
        noter_raw = (bdir / "03-noter.md").read_text(encoding="utf-8")
        hverdag_raw = (bdir / "02-hverdagsdansk.md").read_text(encoding="utf-8")

        ord_intro, ord_text = strip_greek_from_ord_for_ord(ord_raw)
        notes_clean = clean_notes_md(noter_raw)
        h_intro, h_text = format_hverdagsdansk_book(hverdag_raw)

        # Markdown assembly
        ord_md_parts.extend([
            "",
            "---",
            "",
            f"## {order}. {title_da}",
            "",
            ord_intro,
            "",
            ord_text,
            "",
            f"### Noter til {title_da}",
            "",
            notes_clean,
        ])

        hverdag_md_parts.extend([
            "",
            "---",
            "",
            f"## {order}. {title_da}",
            "",
            h_intro,
            "",
            h_text,
        ])

        # HTML assembly for PDF
        ord_body_html = markdown.markdown(
            f"{ord_intro}\n\n{ord_text}", extensions=["tables", "fenced_code", "smarty"]
        )
        ord_body_html = re.sub(r"<strong>(\d+)</strong>\s*", r'<span class="verse-num">\1</span>', ord_body_html)
        ord_body_html = apply_textual_coloring(ord_body_html, b["dir"])
        notes_html = markdown.markdown(notes_clean, extensions=["tables", "fenced_code", "smarty"])
        ord_html_parts.append(
            f'<div class="book-start"><h1>{order}. {title_da}</h1>'
            f"{ord_body_html}"
            f'<div class="notes-block"><h2>Noter til {title_da}</h2>{notes_html}</div>'
            f"</div>"
        )

        h_body_html = markdown.markdown(
            f"{h_intro}\n\n{h_text}", extensions=["tables", "fenced_code", "smarty"]
        )
        h_body_html = re.sub(r"<strong>(\d+)</strong>\s*", r'<span class="verse-num">\1</span>', h_body_html)
        h_body_html = apply_textual_coloring(h_body_html, b["dir"])
        hverdag_html_parts.append(
            f'<div class="book-start"><h1>{order}. {title_da}</h1>{h_body_html}</div>'
        )

        study_book_md, study_book_html = format_hverdagsdansk_study_book(h_intro, h_text, noter_raw, b["dir"])
        study_md_parts.extend([
            "",
            "---",
            "",
            f"## {order}. {title_da}",
            "",
            study_book_md,
        ])
        study_html_parts.append(
            f'<div class="book-start"><h1>{order}. {title_da}</h1>{study_book_html}</div>'
        )

    ord_md_path = ROOT / "Det-Nye-Testamente-Ord-for-ord.md"
    hverdag_md_path = ROOT / "Det-Nye-Testamente-Hverdagsdansk.md"
    study_md_path = ROOT / "Det-Nye-Testamente-Hverdagsdansk-Studieudgave.md"
    ord_md_path.write_text("\n".join(ord_md_parts) + "\n", encoding="utf-8")
    hverdag_md_path.write_text("\n".join(hverdag_md_parts) + "\n", encoding="utf-8")
    study_md_path.write_text("\n".join(study_md_parts) + "\n", encoding="utf-8")
    print(f"Skrev {ord_md_path}")
    print(f"Skrev {hverdag_md_path}")
    print(f"Skrev {study_md_path}")

    render_volume_pdf(
        output_path=ROOT / "Det-Nye-Testamente-Ord-for-ord.pdf",
        kicker="Samlet udgave · Trin 1 + Noter (uden græsk)",
        title="Det Nye Testamente — Ord for ord",
        subtitle="Alle 27 skrifter i konservativ ord-for-ord-oversættelse med filologiske og tekstkritiske noter",
        body_html="\n".join(ord_html_parts),
    )
    render_volume_pdf(
        output_path=ROOT / "Det-Nye-Testamente-Hverdagsdansk.pdf",
        kicker="Samlet udgave · Trin 2",
        title="Det Nye Testamente — Hverdagsdansk",
        subtitle="Alle 27 skrifter i naturligt, nutidigt dansk udledt fra NA28 / ECM / SBLGNT",
        body_html="\n".join(hverdag_html_parts),
    )
    render_volume_pdf(
        output_path=ROOT / "Det-Nye-Testamente-Hverdagsdansk-Studieudgave.pdf",
        kicker="Samlet studieudgave · Trin 2 + Kapitelnoter",
        title="Det Nye Testamente — Hverdagsdansk (Studieudgave)",
        subtitle="Alle 27 skrifter på nutidigt dansk med filologiske og tekstkritiske noter under hvert kapitel",
        body_html="\n".join(study_html_parts),
    )


if __name__ == "__main__":
    main()
