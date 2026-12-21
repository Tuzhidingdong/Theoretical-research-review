#!/usr/bin/env python3
"""Standard-library OOXML text extraction and DOCX preflight."""
import argparse
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
def q(tag):
    return W + tag

WORD = re.compile(r"\b[\w’'-]+\b", re.UNICODE)
DOI = re.compile(r"\b10\.\d{4,9}/[-._;()/:A-Z0-9]+", re.I)
FIG = re.compile(r"\b(?:Figure|Fig\.?)\s*(\d+)\b", re.I)
TABLE = re.compile(r"\bTable\s*(\d+)\b", re.I)
SI = re.compile(r"\b(Figure|Fig\.?|Table|Section|Note)\s*(S\d+)\b", re.I)
VALUE = re.compile(r"(?<![\w.])[-+]?\d+(?:\.\d+)?\s*(?:×\s*10\s*\^?\s*[-+]?\d+|eV|meV|kJ\s*/\s*mol|kcal\s*/\s*mol|%|K|GPa|MPa|nm|μm|um)(?=$|[^\w])", re.I)

def node_text(node):
    out = []
    for el in node.iter():
        if el.tag == q("t") and el.text:
            out.append(el.text)
        elif el.tag == q("tab"):
            out.append("\t")
        elif el.tag in (q("br"), q("cr")):
            out.append("\n")
    return "".join(out).strip()

def read_docx(path):
    path = Path(path)
    if not path.is_file() or path.suffix.lower() != ".docx":
        raise ValueError("Expected an existing .docx: " + str(path))
    try:
        with zipfile.ZipFile(path) as z:
            root = ET.fromstring(z.read("word/document.xml"))
            styles = {}
            try:
                stroot = ET.fromstring(z.read("word/styles.xml"))
                for st in stroot.findall("w:style", {"w": W[1:-1]}):
                    sid = st.get(q("styleId"), "")
                    nm = st.find("w:name", {"w": W[1:-1]})
                    styles[sid] = nm.get(q("val"), sid) if nm is not None else sid
            except KeyError:
                pass
            comments = {}
            try:
                cr = ET.fromstring(z.read("word/comments.xml"))
                comments = {c.get(q("id"), ""): node_text(c) for c in cr.findall("w:comment", {"w": W[1:-1]})}
            except KeyError:
                pass
            footnotes = []
            try:
                fr = ET.fromstring(z.read("word/footnotes.xml"))
                for fn in fr.findall("w:footnote", {"w": W[1:-1]}):
                    fid = fn.get(q("id"), "")
                    val = node_text(fn)
                    if val and not fid.startswith("-"):
                        footnotes.append({"id": fid, "text": val})
            except KeyError:
                pass
            body = root.find(".//w:body", {"w": W[1:-1]})
            if body is None:
                raise ValueError("DOCX has no w:body")
            blocks, paras, tables = [], [], []
            idx = 0
            for child in list(body):
                if child.tag == q("p"):
                    idx += 1
                    val = node_text(child)
                    ppr = child.find("w:pPr", {"w": W[1:-1]})
                    ps = ppr.find("w:pStyle", {"w": W[1:-1]}) if ppr is not None else None
                    sid = ps.get(q("val"), "") if ps is not None else ""
                    style = styles.get(sid, sid)
                    level = None
                    ol = ppr.find("w:outlineLvl", {"w": W[1:-1]}) if ppr is not None else None
                    if ol is not None:
                        try: level = max(1, min(6, int(ol.get(q("val"), "0")) + 1))
                        except ValueError: pass
                    m = re.search(r"heading\s*(\d+)", style, re.I)
                    if m: level = max(1, min(6, int(m.group(1))))
                    if style.lower() in ("title", "subtitle"): level = 1
                    ids = set()
                    for marker in child.findall(".//w:commentRangeStart", {"w": W[1:-1]}) + child.findall(".//w:commentReference", {"w": W[1:-1]}):
                        cid = marker.get(q("id"), "")
                        if cid in comments: ids.add(cid)
                    row = {"index": idx, "text": val, "level": level, "style": style, "comments": sorted(ids)}
                    paras.append(row)
                    blocks.append({"kind": "paragraph", **row})
                elif child.tag == q("tbl"):
                    rows = [[node_text(tc) for tc in tr.findall("w:tc", {"w": W[1:-1]})]
                            for tr in child.findall("w:tr", {"w": W[1:-1]})]
                    tables.append(rows)
                    blocks.append({"kind": "table", "rows": rows})
            plain = "\n".join([p["text"] for p in paras] + [c for t in tables for row in t for c in row])
            return {"path": str(path), "blocks": blocks, "paragraphs": paras, "tables": tables,
                    "plain": plain, "comments": comments, "footnotes": footnotes}
    except zipfile.BadZipFile as exc:
        raise ValueError("Invalid DOCX/ZIP container: " + str(path)) from exc
    except KeyError as exc:
        raise ValueError("Invalid DOCX: missing OOXML part " + str(exc)) from exc
    except ET.ParseError as exc:
        raise ValueError("Malformed OOXML XML: " + str(exc)) from exc

def render(doc, title):
    lines = ["# Extracted " + title, "", "> Source: " + Path(doc["path"]).name, ""]
    for b in doc["blocks"]:
        if b["kind"] == "paragraph":
            if not b["text"]: continue
            if b["level"]:
                lines += ["#" * (b["level"] + 1) + " " + b["text"] + " [P%03d]" % b["index"], ""]
            else:
                lines += ["[P%03d] %s" % (b["index"], b["text"]), ""]
            for cid in b["comments"]:
                lines += ["> Comment %s: %s" % (cid, doc["comments"][cid]), ""]
        elif b["rows"]:
            rows = b["rows"]
            width = max(map(len, rows))
            rows = [r + [""] * (width - len(r)) for r in rows]
            lines.append("| " + " | ".join(rows[0]) + " |")
            lines.append("| " + " | ".join(["---"] * width) + " |")
            lines.extend("| " + " | ".join(r) + " |" for r in rows[1:])
            lines.append("")
    if doc["comments"]:
        lines += ["## Comments", ""]
        lines.extend("- Comment %s: %s" % item for item in sorted(doc["comments"].items()))
    if doc["footnotes"]:
        lines += ["", "## Footnotes", ""]
        lines.extend("- Footnote %s: %s" % (f["id"], f["text"]) for f in doc["footnotes"])
    return "\n".join(lines).rstrip() + "\n"

def unique_order(text, pattern, name):
    vals = []
    for m in pattern.finditer(text):
        n = int(m.group(1))
        if n not in vals: vals.append(n)
    if vals != sorted(vals):
        return {"type": name.lower() + "_citation_order", "severity": "warning",
                "first_citation_order": vals, "message": "First citation order is not ascending."}
    return None

def si_labels(text):
    out = set()
    for typ, num in SI.findall(text):
        typ = "Figure" if typ.lower().startswith("fig") else typ.title()
        out.add(typ + " " + num.upper())
    return out

def values(text):
    return {re.sub(r"\s+", "", x).lower() for x in VALUE.findall(text)}

def manuscript_report(main, si):
    paras, text = main["paragraphs"], main["plain"]
    abs_i = next((i for i,p in enumerate(paras) if p["text"].strip().lower() == "abstract"), None)
    con_i = next((i for i,p in enumerate(paras) if p["level"] and re.search(r"\bconclusions?\b", p["text"], re.I)), None)
    abstract = ""
    if abs_i is not None:
        end = next((i for i in range(abs_i + 1, len(paras)) if paras[i]["level"]), len(paras))
        abstract = "\n".join(p["text"] for p in paras[abs_i + 1:end])
    conclusion = "\n".join(p["text"] for p in paras[con_i + 1:] if p["level"] is None) if con_i is not None else ""
    body = "\n".join(p["text"] for p in paras if p["text"] not in abstract.splitlines())
    issues = [x for x in (unique_order(text, FIG, "Figure"), unique_order(text, TABLE, "Table")) if x]
    main_si, actual_si = si_labels(text), si_labels(si["plain"]) if si else set()
    missing = sorted(main_si - actual_si) if si else []
    orphan = sorted(actual_si - main_si) if si else []
    if missing: issues.append({"type": "missing_si_items", "severity": "warning", "items": missing})
    if orphan: issues.append({"type": "orphan_si_items", "severity": "info", "items": orphan})
    refs = [p["text"] for p in paras if re.match(r"^\s*\[?\d{1,3}[.)\]]\s+", p["text"])]
    doi_map = {}
    for i, ref in enumerate(refs, 1):
        for doi in DOI.findall(ref):
            doi_map.setdefault(doi.rstrip(".,;:)").lower(), []).append(i)
    duplicate_dois = {k:v for k,v in doi_map.items() if len(v) > 1}
    if duplicate_dois: issues.append({"type": "duplicate_doi", "severity": "warning", "items": duplicate_dois})
    normalized = [re.sub(r"\W+", " ", r).lower().strip() for r in refs]
    duplicate_refs = [k for k,n in Counter(normalized).items() if k and n > 1]
    if duplicate_refs: issues.append({"type": "suspected_duplicate_references", "severity": "warning", "items": duplicate_refs})
    av, bv, cv = values(abstract), values(body), values(conclusion)
    return {
        "schema_version": "1.0", "mode": "manuscript", "source": Path(main["path"]).name,
        "si_source": Path(si["path"]).name if si else None,
        "statistics": {"main_word_count": len(WORD.findall(text)),
            "abstract_word_count": len(WORD.findall(abstract)) if abs_i is not None else None,
            "abstract_detected": abs_i is not None, "figure_label_count": len(set(FIG.findall(text))),
            "table_label_count": len(set(TABLE.findall(text))),
            "equation_label_count": len(set(re.findall(r"\(\s*\d{1,3}\s*\)", text))),
            "reference_entry_count": len(refs), "table_count": len(main["tables"])},
        "si_cross_references": {"main_text_references": sorted(main_si), "si_labeled_items": sorted(actual_si),
            "missing_in_si": missing, "orphan_in_si": orphan, "si_supplied": si is not None},
        "duplicate_dois": duplicate_dois, "suspected_duplicate_references": duplicate_refs,
        "numeric_consistency": {"abstract_values": sorted(av), "values_repeated_in_body_or_conclusion": sorted(av & (bv | cv)),
            "abstract_values_not_repeated_outside_abstract": sorted(av - (bv | cv)),
            "note": "Heuristic only; equivalent unit conversions and rounding require human review."},
        "issues": issues,
        "limitations": ["Text-only extraction cannot assess visual figure quality or scientific validity.",
            "SI matching is label-based and requires semantic confirmation.",
            "Citation-order and numeric-consistency alerts are heuristics, not proof of error."]
    }

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--mode", choices=("proposal", "manuscript"), required=True)
    ap.add_argument("--main", type=Path, required=True)
    ap.add_argument("--si", type=Path)
    ap.add_argument("--out-dir", type=Path)
    a = ap.parse_args()
    if a.mode == "proposal" and a.si: ap.error("--si is only supported in manuscript mode")
    if a.mode == "manuscript" and a.si and not a.si.is_file(): ap.error("SI DOCX not found: " + str(a.si))
    out = a.out_dir or a.main.parent / (a.main.stem + "_preflight")
    try:
        main_doc = read_docx(a.main)
        out.mkdir(parents=True, exist_ok=True)
        (out / "extracted_main.md").write_text(render(main_doc, "main document"), encoding="utf-8")
        if a.mode == "proposal":
            result = {"mode": "proposal", "source": a.main.name, "word_count": len(WORD.findall(main_doc["plain"])),
                "paragraph_count": len(main_doc["paragraphs"]), "table_count": len(main_doc["tables"]),
                "comments_count": len(main_doc["comments"]), "footnotes_count": len(main_doc["footnotes"]),
                "publication_format_checks": "not_run_by_design"}
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        si_doc = read_docx(a.si) if a.si else None
        if si_doc: (out / "extracted_si.md").write_text(render(si_doc, "supporting information"), encoding="utf-8")
        report = manuscript_report(main_doc, si_doc)
        (out / "preflight_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"output_dir": str(out), "issue_count": len(report["issues"]), "issues": report["issues"]}, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        print("docx_preflight: error: " + str(exc), file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
