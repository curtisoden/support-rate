"""Export task-generated DOCX files through Word on macOS, then render page PNGs.

Run: python tools/render_papers.py --qa-directory /path/to/local-qa
Uses only named files under papers/rendered; it does not save other documents.
Build-only dependencies are listed in requirements-papers.txt.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
APPLESCRIPT = '''on run argv
set sourcePath to item 1 of argv
set pdfPath to item 2 of argv
set docName to item 3 of argv
set sourceFile to POSIX file sourcePath as alias
with timeout of 45 seconds
 tell application "Microsoft Word"
  open sourceFile
  set paperDoc to document docName
  set openedPath to POSIX path of ((full name of paperDoc) as alias)
  if openedPath is not sourcePath then error "TASK_DOCUMENT_PATH_MISMATCH"
  save as paperDoc file name pdfPath file format format PDF
  try
   close document docName saving no
  end try
 end tell
end timeout
return pdfPath
end run
'''


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--qa-directory", type=Path, required=True)
    args = parser.parse_args()
    root, qa = args.root.resolve(), args.qa_directory.resolve()
    report_path = root / "papers/rendered/build-manifest.json"
    report = json.loads(report_path.read_text())
    qa.mkdir(parents=True, exist_ok=True)
    script = qa / "word-export.applescript"
    script.write_text(APPLESCRIPT)
    for paper in report["papers"]:
        docx = root / paper["docx"]
        pdf = docx.with_suffix(".pdf")
        before = digest(docx)
        result = subprocess.run(
            ["osascript", str(script), str(docx), str(pdf), docx.name],
            capture_output=True, text=True, timeout=55,
        )
        (qa / (paper["name"] + "-word.log")).write_text(result.stdout + result.stderr)
        if result.returncode:
            raise RuntimeError("Word export failed; inspect " + str(qa / (paper["name"] + "-word.log")))
        if digest(docx) != before:
            raise RuntimeError("DOCX changed during PDF export")
        images = qa / paper["name"]
        images.mkdir(exist_ok=True)
        with fitz.open(pdf) as document:
            for index, page in enumerate(document):
                page.get_pixmap(matrix=fitz.Matrix(110 / 72, 110 / 72), alpha=False).save(images / f"page-{index+1:02d}.png")
            pages = len(document)
        paper.update(pdf=str(pdf.relative_to(root)), pdf_sha256=digest(pdf), pages=pages)
        print(json.dumps({"rendered": str(pdf), "pages": pages, "qa_images": str(images)}), flush=True)
    report["pdf_engine"] = "Microsoft Word native PDF export"
    report["page_image_dpi"] = 110
    report_path.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
