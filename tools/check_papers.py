"""Check paper content and DOCX structures without running study software."""

from pathlib import Path
from zipfile import ZipFile
import hashlib
import json
import re

from docx import Document
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
      "m": "http://schemas.openxmlformats.org/officeDocument/2006/math"}


def normalized(text):
    return re.sub(r"\s+", " ", text).strip()


def check(root=ROOT):
    manifest = json.loads((root / "papers/rendered/build-manifest.json").read_text())
    results = []
    for entry in manifest["papers"]:
        source, target = root / entry["source"], root / entry["docx"]
        assert hashlib.sha256(source.read_bytes()).hexdigest() == entry["source_sha256"]
        assert hashlib.sha256(target.read_bytes()).hexdigest() == entry["docx_sha256"]
        md, doc = source.read_text(), Document(target)
        with ZipFile(target) as archive:
            xml = etree.fromstring(archive.read("word/document.xml"))
        # Adjacent styled runs remain adjacent characters, not separate words.
        visible = "\n".join("".join(p.xpath(".//w:t/text()", namespaces=NS))
                            for p in xml.xpath("//w:body//w:p", namespaces=NS))
        quotes = re.findall(r"^> (.*)$", md, re.M)
        for quote in quotes:
            assert normalized(quote) in normalized(visible), "Missing quoted passage"
        references = [p.strip() for p in md.split("## References", 1)[1].strip().split("\n\n")]
        for reference in references:
            assert normalized(reference.replace("*", "")) in normalized(visible), reference[:70]
        for section in doc.sections:
            assert (section.page_width.inches, section.page_height.inches) == (8.5, 11)
            assert all(x.inches == 1 for x in [section.top_margin, section.bottom_margin,
                                              section.left_margin, section.right_margin])
        for table in doc.tables:
            assert table.rows[0]._tr.trPr.find("{" + NS["w"] + "}tblHeader") is not None
        fractions, subscripts = len(xml.findall(".//m:f", NS)), len(xml.findall(".//m:sSub", NS))
        technical = entry["name"].endswith("implementation")
        assert len(doc.tables) == (3 if technical else 1)
        if technical:
            assert fractions == 2 and subscripts >= 10
        results.append({"name": entry["name"], "quoted_passages_retained": len(quotes),
                        "references_retained": len(references), "tables": len(doc.tables),
                        "editable_fractions": fractions, "editable_subscripts": subscripts})
    return {"structural_content_check": "passed", "papers": results}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
