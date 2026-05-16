#!/usr/bin/env python3
"""Convert local PDFs to OCR PDFs and TXT files with a small quality report."""

from __future__ import annotations

import argparse
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Result:
    source: Path
    ocr_pdf: Path
    txt: Path
    status: str
    notes: list[str]


def require_tool(name: str) -> None:
    if shutil.which(name) is None:
        raise SystemExit(f"Missing required tool: {name}")


def run(cmd: list[str]) -> tuple[int, str]:
    proc = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return proc.returncode, proc.stdout


def collect_pdfs(input_path: Path) -> list[Path]:
    if input_path.is_file():
        if input_path.suffix.lower() != ".pdf":
            raise SystemExit(f"Input file is not a PDF: {input_path}")
        return [input_path]
    if input_path.is_dir():
        return sorted(p for p in input_path.iterdir() if p.is_file() and p.suffix.lower() == ".pdf")
    raise SystemExit(f"Input path does not exist: {input_path}")


def text_quality(txt_path: Path) -> list[str]:
    notes: list[str] = []
    if not txt_path.exists():
        return ["TXT was not created"]
    text = txt_path.read_text(encoding="utf-8", errors="replace")
    compact = "".join(text.split())
    if len(compact) < 200:
        notes.append("TXT is very short; OCR may have failed or source may be tiny")
    replacement_ratio = text.count("\ufffd") / max(len(text), 1)
    if replacement_ratio > 0.01:
        notes.append("TXT contains replacement characters; encoding or OCR quality may be poor")
    chinese_chars = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
    if len(compact) > 500 and chinese_chars < 50:
        notes.append("Very little Chinese text detected; check OCR language or source quality")
    return notes


def process_pdf(pdf: Path, out_dir: Path, args: argparse.Namespace) -> Result:
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = pdf.stem
    ocr_pdf = out_dir / f"{stem}_ocr.pdf"
    txt = out_dir / f"{stem}.txt"
    notes: list[str] = []

    if args.skip_ocr:
        ocr_pdf = pdf
    else:
        cmd = ["ocrmypdf", "-l", args.lang]
        if args.force_ocr:
            cmd.append("--force-ocr")
        if args.deskew:
            cmd.append("--deskew")
        if args.jobs:
            cmd.extend(["--jobs", str(args.jobs)])
        cmd.extend([str(pdf), str(ocr_pdf)])
        code, output = run(cmd)
        if code != 0:
            return Result(pdf, ocr_pdf, txt, "ERROR", [output.strip()[-1200:]])
        if "lots of diacritics" in output:
            notes.append("ocrmypdf reported many diacritics; OCR quality may be poor")
        if "already has text" in output and args.force_ocr:
            notes.append("PDF already had text; force OCR rasterized it anyway")
        try:
            if ocr_pdf.exists() and pdf.stat().st_size > 0:
                ratio = ocr_pdf.stat().st_size / pdf.stat().st_size
                if ratio > 8:
                    notes.append(f"OCR PDF is {ratio:.1f}x larger than source")
        except OSError:
            pass

    code, output = run(["pdftotext", "-layout", str(ocr_pdf), str(txt)])
    if code != 0:
        return Result(pdf, ocr_pdf, txt, "ERROR", [output.strip()[-1200:]])

    notes.extend(text_quality(txt))
    return Result(pdf, ocr_pdf, txt, "WARN" if notes else "OK", notes)


def write_report(results: list[Result], out_dir: Path) -> None:
    lines = ["# OCR Report", ""]
    for r in results:
        lines.append(f"## {r.source.name}")
        lines.append("")
        lines.append(f"- Status: {r.status}")
        lines.append(f"- OCR PDF: `{r.ocr_pdf}`")
        lines.append(f"- TXT: `{r.txt}`")
        if r.notes:
            lines.append("- Notes:")
            for note in r.notes:
                lines.append(f"  - {note}")
        lines.append("")
    (out_dir / "ocr_report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="OCR local PDFs and export TXT files.")
    parser.add_argument("--input", required=True, help="PDF file or folder of PDFs")
    parser.add_argument("--output", required=True, help="Output folder")
    parser.add_argument("--lang", default="chi_sim+eng", help="Tesseract language string")
    parser.add_argument("--force-ocr", action="store_true", help="Force OCR even if text exists")
    parser.add_argument("--skip-ocr", action="store_true", help="Only run pdftotext")
    parser.add_argument("--deskew", action="store_true", help="Deskew pages during OCR")
    parser.add_argument("--jobs", type=int, default=0, help="ocrmypdf worker count")
    args = parser.parse_args()

    require_tool("pdftotext")
    if not args.skip_ocr:
        require_tool("ocrmypdf")
        require_tool("tesseract")

    input_path = Path(args.input).expanduser()
    out_dir = Path(args.output).expanduser()
    pdfs = collect_pdfs(input_path)
    if not pdfs:
        raise SystemExit(f"No PDFs found in: {input_path}")

    results = [process_pdf(pdf, out_dir, args) for pdf in pdfs]
    write_report(results, out_dir)
    for r in results:
        print(f"{r.status}: {r.source.name} -> {r.txt}")
        for note in r.notes:
            print(f"  - {note}")
    print(f"Report: {out_dir / 'ocr_report.md'}")


if __name__ == "__main__":
    main()
