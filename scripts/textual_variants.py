#!/usr/bin/env python3
"""Color-coding helper for textually late or disputed verses in HTML/PDF output."""

import re

TV_CSS = """
.txt-late, .txt-late .verse-num {
    color: #9e5b16;
}
.txt-disputed, .txt-disputed .verse-num {
    color: #37608c;
}
.tv-legend {
    margin: 10pt 0 14pt 0;
    padding: 8pt 11pt;
    background: #faf8f4;
    border: 0.8pt solid #e0d8c8;
    border-radius: 4pt;
    font-family: 'Noto Sans', sans-serif;
    font-size: 8.6pt;
    line-height: 1.5;
    color: #3a352e;
}
.tv-legend div {
    margin: 2pt 0;
}
"""

TV_LEGEND_HTML = """
<div class="tv-legend">
  <div><strong class="txt-late">Varm ravbrun tekst:</strong> Senere tilføjelse, som mangler i de ældste og bedste håndskrifter (fx Mark 16:8b–20; Joh 7:53–8:11).</div>
  <div><strong class="txt-disputed">Skiferblå tekst:</strong> Tekstkritisk omstridt afsnit, hvor tidlige håndskrifter er delte (fx Matt 16:3; Luk 22:43–44; 23:34; 1 Kor 14:34–35).</div>
</div>
"""

# (book_dir, chapter) -> set of verse numbers to mark as text-critically disputed (.txt-disputed)
DISPUTED_VERSES: dict[tuple[str, int], set[int]] = {
    ("25-matthaeusevangeliet", 16): {3},
    ("27-lukasevangeliet", 22): {43, 44},
    ("27-lukasevangeliet", 23): {34},
    ("20-1-korintherbrev", 14): {34, 35},
}

LATE_LABEL_RE = re.compile(r"\((?:Senere\s+[^)]+)\)\s*")


def _color_double_bracket_blocks(html: str) -> str:
    """Convert ⟦...⟧ spans (even across <p>/<h3> boundaries) into clean .txt-late spans without inline labels."""
    if "⟦" not in html:
        return html

    out: list[str] = []
    pos = 0
    while True:
        start = html.find("⟦", pos)
        if start == -1:
            out.append(html[pos:])
            break
        out.append(html[pos:start])
        end = html.find("⟧", start + 1)
        if end == -1:
            inner = html[start + 1 :]
            pos = len(html)
        else:
            inner = html[start + 1 : end]
            pos = end + 1

        inner = LATE_LABEL_RE.sub("", inner).lstrip()
        # Split on block-level tags so we never wrap <p> or <h3> inside <span>
        parts = re.split(r"(</?(?:p|h[1-6]|div|blockquote)[^>]*>)", inner)
        for part in parts:
            if not part:
                continue
            if re.match(r"^</?(?:p|h[1-6]|div|blockquote)[^>]*>$", part):
                out.append(part)
            elif part.strip():
                out.append(f'<span class="txt-late">{part}</span>')
            else:
                out.append(part)
    return "".join(out)


def _wrap_disputed_verses_in_chapter(chapter_html: str, verses: set[int]) -> str:
    """Wrap <span class="verse-num">V</span>... up to next verse-num or </p> in .txt-disputed."""
    for v in sorted(verses):
        pattern = re.compile(
            rf'(<span class="verse-num">{v}</span>.*?)(?=<span class="verse-num">\d+</span>|</p>)',
            re.DOTALL,
        )
        chapter_html = pattern.sub(r'<span class="txt-disputed">\1</span>', chapter_html)
    return chapter_html


def apply_textual_coloring(html: str, book_dir: str) -> str:
    """Apply .txt-late (from ⟦...⟧) and .txt-disputed (from DISPUTED_VERSES) to rendered book HTML."""
    html = _color_double_bracket_blocks(html)

    book_chapters = {ch: vs for (bdir, ch), vs in DISPUTED_VERSES.items() if bdir == book_dir}
    if not book_chapters:
        return html

    # Split by chapter headings (<h2>Kapitel N</h2> or <h3>Kapitel N</h3>)
    ch_split = re.split(r"(<h[23]>Kapitel\s+\d+</h[23]>)", html)
    if len(ch_split) == 1:
        return html

    rebuilt: list[str] = [ch_split[0]]
    i = 1
    while i < len(ch_split):
        heading = ch_split[i]
        body = ch_split[i + 1] if i + 1 < len(ch_split) else ""
        m = re.search(r"Kapitel\s+(\d+)", heading)
        if m:
            ch_num = int(m.group(1))
            if ch_num in book_chapters:
                body = _wrap_disputed_verses_in_chapter(body, book_chapters[ch_num])
        rebuilt.append(heading)
        rebuilt.append(body)
        i += 2
    return "".join(rebuilt)
