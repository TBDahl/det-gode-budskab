#!/usr/bin/env python3
"""Assemble validated Markdown files, update MANIFEST, and build PDFs for a translated book."""

from pathlib import Path
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
SBL_DIR = ROOT / "data/sblgnt/data/sblgnt/text"
CACHE_DIR = ROOT / "data/cache"

SBL_MAP = {
    "01-3-johannesbrev": "3John.txt",
    "02-2-johannesbrev": "2John.txt",
    "03-filemonbrevet": "Phlm.txt",
    "04-judasbrevet": "Jude.txt",
    "05-titusbrevet": "Titus.txt",
    "06-2-thessalonikerbrev": "2Thess.txt",
    "07-2-petersbrev": "2Pet.txt",
    "08-2-timotheusbrev": "2Tim.txt",
    "09-1-thessalonikerbrev": "1Thess.txt",
    "10-kolossenserbrevet": "Col.txt",
    "11-1-timotheusbrev": "1Tim.txt",
    "12-filipperbrevet": "Phil.txt",
    "13-1-petersbrev": "1Pet.txt",
    "14-jakobsbrevet": "Jas.txt",
    "15-1-johannesbrev": "1John.txt",
    "16-galaterbrevet": "Gal.txt",
    "17-efeserbrevet": "Eph.txt",
    "18-2-korintherbrev": "2Cor.txt",
    "19-hebraeerbrevet": "Heb.txt",
    "20-1-korintherbrev": "1Cor.txt",
    "21-romerbrevet": "Rom.txt",
    "22-johannes-aabenbaring": "Rev.txt",
    "23-markusevangeliet": "Mark.txt",
    "24-johannesevangeliet": "John.txt",
    "25-matthaeusevangeliet": "Matt.txt",
    "26-apostlenes-gerninger": "Acts.txt",
    "27-lukasevangeliet": "Luke.txt",
}

APPARATUS_RE = re.compile(r"[⸀⸁⸂⸃⸄⸅]")


def load_sblgnt_chapters(book_dir_name: str) -> dict[int, list[tuple[int, str, str]]]:
    """Return {chapter_num: [(verse_num, clean_greek, raw_greek), ...]}."""
    path = SBL_DIR / SBL_MAP[book_dir_name]
    chapters: dict[int, list[tuple[int, str, str]]] = {}
    for line in path.read_text(encoding="utf-8").splitlines()[1:]:
        if "\t" not in line:
            continue
        ref, raw = line.split("\t", 1)
        ch_str, v_str = ref.split()[-1].split(":")
        ch, v = int(ch_str), int(v_str)
        raw_s = raw.strip()
        clean_s = re.sub(r"\s+", " ", APPARATUS_RE.sub("", raw_s)).strip()
        chapters.setdefault(ch, []).append((v, clean_s, raw_s))
    return chapters


def assemble_book(book_dir_name: str, build_pdf: bool = True) -> None:
    manifest_path = ROOT / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    book = next((b for b in manifest["books"] if b["dir"] == book_dir_name), None)
    if not book:
        raise ValueError(f"Ukendt bogmappe: {book_dir_name}")

    title_da = book["title_da"]
    chapters = load_sblgnt_chapters(book_dir_name)
    total_chapters = len(chapters)
    total_verses = sum(len(vs) for vs in chapters.values())
    total_words = sum(len(clean.split()) for vs in chapters.values() for _, clean, _ in vs)

    bcache = CACHE_DIR / book_dir_name
    meta = json.loads((bcache / "meta.json").read_text(encoding="utf-8"))

    # Load all cached chunk files for each chapter
    ch_verses: dict[int, dict[int, dict]] = {}
    ch_notes: dict[int, list[dict]] = {}
    for ch in sorted(chapters.keys()):
        vmap: dict[int, dict] = {}
        nlist: list[dict] = []
        chunk_files = sorted(bcache.glob(f"ch{ch:02d}_p*.json"))
        if not chunk_files:
            raise FileNotFoundError(f"Mangler oversættelseschunks for {book_dir_name} kapitel {ch}")
        for cf in chunk_files:
            data = json.loads(cf.read_text(encoding="utf-8"))
            for item in data["verses"]:
                vmap[int(item["v"])] = item
            nlist.extend(data.get("notes", []))

        expected_vs = [v for v, _, _ in chapters[ch]]
        missing = [v for v in expected_vs if v not in vmap]
        if missing:
            raise ValueError(f"{book_dir_name} kapitel {ch} mangler vers: {missing}")
        for v in expected_vs:
            if not vmap[v]["ord_for_ord"].strip() or not vmap[v]["hverdagsdansk"].strip():
                raise ValueError(f"{book_dir_name} kapitel {ch}:{v} har tom oversættelse")
        ch_verses[ch] = vmap
        ch_notes[ch] = nlist

    out_dir = ROOT / book_dir_name
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Write 01-ord-for-ord.md
    ord_lines = [
        f"# {title_da} — Trin 1: Konservativ ord-for-ord-oversættelse",
        "",
        "- **Tekstgrundlag:** SBLGNT / NA28 (kritisk koine-græsk konsensustekst)",
        f"- **Omfang:** {total_chapters} {'kapitel' if total_chapters == 1 else 'kapitler'}, {total_verses} vers (~{total_words:,} græske ord)".replace(",", "."),
        "- **Konventioner:** Underforståede danske ord, som ikke står eksplicit i den græske tekst, er markeret i `[kantede parenteser]`. Græsk syntaks, gentagelser og billedsprog bevares så tæt på grundteksten som muligt.",
        "",
        "---",
        "",
    ]
    for ch in sorted(chapters.keys()):
        if total_chapters == 1:
            ord_lines.append("## Tekst (Græsk grundtekst + konservativ dansk gengivelse)")
        else:
            ord_lines.append(f"## Kapitel {ch}")
        ord_lines.append("")
        for v, clean_gr, _ in chapters[ch]:
            lit = ch_verses[ch][v]["ord_for_ord"].strip()
            ord_lines.append(f"**{v}**  ")
            ord_lines.append(f"> {clean_gr}")
            ord_lines.append("")
            ord_lines.append(lit)
            ord_lines.append("")
    (out_dir / "01-ord-for-ord.md").write_text("\n".join(ord_lines).rstrip() + "\n", encoding="utf-8")

    # 2. Write 02-hverdagsdansk.md
    hv_lines = [
        f"# {title_da} — Trin 2: Hverdagsdansk udgave",
        "",
        "> **Historisk ramme (ifølge aktuel forskning):**  ",
        f"> {meta['historical_frame'].strip()}",
        "",
        "---",
        "",
    ]
    if total_chapters == 1:
        hv_lines.append("## Oversættelse")
        hv_lines.append("")
    for ch in sorted(chapters.keys()):
        if total_chapters > 1:
            hv_lines.append(f"## Kapitel {ch}")
            hv_lines.append("")
        paragraphs: list[list[str]] = []
        current_para: list[str] = []
        for idx, (v, _, _) in enumerate(chapters[ch]):
            item = ch_verses[ch][v]
            txt = item["hverdagsdansk"].strip()
            if idx > 0 and item.get("new_paragraph") and current_para:
                paragraphs.append(current_para)
                current_para = []
            current_para.append(f"**{v}** {txt}")
        if current_para:
            paragraphs.append(current_para)
        for para in paragraphs:
            hv_lines.append(" ".join(para))
            hv_lines.append("")
    (out_dir / "02-hverdagsdansk.md").write_text("\n".join(hv_lines).rstrip() + "\n", encoding="utf-8")

    # 3. Write 03-noter.md
    noter_lines = [
        f"# {title_da} — Filologiske, historisk-kritiske og tekstkritiske noter",
        "",
        "Disse noter dokumenterer overgangen fra Trin 1 ([01-ord-for-ord.md](./01-ord-for-ord.md)) til Trin 2 ([02-hverdagsdansk.md](./02-hverdagsdansk.md)), centrale sproglige valg, historisk-kritisk baggrund samt relevante håndskriftsvarianter.",
        "",
        "---",
        "",
        "## 1. Historisk-kritisk oversigt",
        "",
    ]
    for bullet in meta.get("historical_overview_bullets", []):
        b = bullet.strip()
        if not b.startswith("- "):
            b = "- " + b
        noter_lines.append(b)
    noter_lines.extend([
        "",
        "---",
        "",
        "## 2. Filologiske og tekstkritiske noter",
        "",
    ])
    for ch in sorted(chapters.keys()):
        if total_chapters > 1:
            noter_lines.append(f"### Kapitel {ch}")
            noter_lines.append("")
        for note in ch_notes[ch]:
            ref = note["ref"].strip()
            body = note["note"].strip()
            noter_lines.append(f"- **{ref}:** {body}")
        noter_lines.append("")
    (out_dir / "03-noter.md").write_text("\n".join(noter_lines).rstrip() + "\n", encoding="utf-8")

    # 4. Update manifest.json & MANIFEST.md
    book["status"] = "completed"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    manifest_md_path = ROOT / "MANIFEST.md"
    md_txt = manifest_md_path.read_text(encoding="utf-8")
    md_txt = re.sub(
        rf"(\|\s*{book['order']:02d}\s*\|\s*`{re.escape(book_dir_name)}`[^|\n]*\|[^|\n]*\|[^|\n]*\|[^|\n]*\|)\s*(Afventer|I gang)\s*\|",
        r"\1 Færdig |",
        md_txt,
    )
    manifest_md_path.write_text(md_txt, encoding="utf-8")

    # 5. Build PDFs for this book (+ MANIFEST.pdf)
    if build_pdf:
        pdf_python = "/usr/bin/python3" if Path("/usr/bin/python3").exists() else sys.executable
        subprocess.run(
            [pdf_python, str(ROOT / "scripts/build-pdfs.py"), "MANIFEST", book_dir_name],
            check=True,
        )

    print(f"FÆRDIG: {book_dir_name} ({total_chapters} kap., {total_verses} vers, {total_words} ord)")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Brug: assemble_book.py <book_dir> [--no-pdf]")
        sys.exit(1)
    no_pdf = "--no-pdf" in sys.argv
    for arg in sys.argv[1:]:
        if arg.startswith("--"):
            continue
        assemble_book(arg, build_pdf=not no_pdf)
