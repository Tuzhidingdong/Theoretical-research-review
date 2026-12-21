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
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
def q(tag): return W + tag

def mq(tag): return M + tag

WORD = re.compile(r"\b[\w’'-]+\b", re.UNICODE)
DOI = re.compile(r"\b10\.\d{4,9}/[-._;()/:A-Z0-9]+", re.I)
VALUE = re.compile(
    r"(?<![\w.])[-+]?\d+(?:\.\d+)?\s*"
    r"(?:(?:[×x]\s*10\s*(?:\^?\s*[-+]?\d+|[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻]+))\s*(?:eV|meV|kJ\s*/\s*mol|kcal\s*/\s*mol|%|K|GPa|MPa|nm|μm|um|Å|ps|h|g\s*cm(?:\s*\^?\s*[-−]?3|⁻³))?|"
    r"(?:eV|meV|kJ\s*/\s*mol|kcal\s*/\s*mol|%|K|GPa|MPa|nm|μm|um|Å|ps|h|g\s*cm(?:\s*\^?\s*[-−]?3|⁻³)))"
    r"(?=$|[^\w])", re.I)
KIND_PATTERN = re.compile(
    r"\b(?P<supp>Supplementary\s+)?(?P<kind>Figures?|Figs?\.?|Tables?|Sections?|Notes?)\s+"
    r"(?P<items>S?\d+[a-z]?(?:\s*(?:,|;|and|&|to|[-–—])\s*S?\d+[a-z]?|\s*[-–—]\s*[a-z])*)", re.I)
ABSTRACT_END = re.compile(
    r"^(?:Keywords?\b|Key\s+words?\b|TOC\b|Graphical\s+Abstract\b|Significance\b|"
    r"Introduction\b|Main\s+Text\b|Results\b)", re.I)


def _iter_text(node):
    """Yield visible Word text, omitting tracked deletions and preserving OMML."""
    out = []
    def walk(el):
        if el.tag in (q("del"), q("delText")):
            return
        if el.tag == q("t") and el.text:
            out.append(el.text)
            return
        if el.tag == mq("oMath") or el.tag == mq("oMathPara"):
            parts = [x.text or "" for x in el.iter(mq("t")) if x.text]
            if parts:
                out.append("[MATH: " + "".join(parts).strip() + "]")
            return
        if el.tag == q("tab"):
            out.append("\t")
            return
        if el.tag in (q("br"), q("cr")):
            out.append("\n")
            return
        for child in list(el):
            walk(child)
    walk(node)
    return "".join(out).strip()


def node_text(node):
    return _iter_text(node)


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
                    has_math = any(el.tag in (mq("oMath"), mq("oMathPara")) for el in child.iter())
                    row = {"index": idx, "text": val, "level": level, "style": style,
                           "comments": sorted(ids), "has_math": has_math}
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


def render(doc, title, prefix="P"):
    lines = ["# Extracted " + title, "", "> Source: " + Path(doc["path"]).name, ""]
    rendered_comments = set()
    for b in doc["blocks"]:
        if b["kind"] == "paragraph":
            if not b["text"]: continue
            pid = "[%s%03d]" % (prefix, b["index"])
            if b["level"]:
                lines += ["#" * (b["level"] + 1) + " " + b["text"] + " " + pid, ""]
            else:
                lines += [pid + " " + b["text"], ""]
            for cid in b["comments"]:
                if cid not in rendered_comments:
                    lines += ["> [Comment #%s] %s" % (cid, doc["comments"][cid]), ""]
                    rendered_comments.add(cid)
        elif b["rows"]:
            rows = b["rows"]
            width = max(map(len, rows))
            rows = [r + [""] * (width - len(r)) for r in rows]
            lines.append("| " + " | ".join(rows[0]) + " |")
            lines.append("| " + " | ".join(["---"] * width) + " |")
            lines.extend("| " + " | ".join(r) + " |" for r in rows[1:])
            lines.append("")
    if doc["footnotes"]:
        lines += ["", "## Footnotes", ""]
        lines.extend("- Footnote %s: %s" % (f["id"], f["text"]) for f in doc["footnotes"])
    return "\n".join(lines).rstrip() + "\n"


def _expand_items(items):
    """Expand numeric/range lists; subfigure letters collapse to the parent number."""
    tokens = re.split(r"\s*(?:,|;|and|&|to|[-–—])\s*", items, flags=re.I)
    out = []
    i = 0
    while i < len(tokens):
        token = tokens[i].strip()
        if not token: i += 1; continue
        m = re.fullmatch(r"(S?)(\d+)([a-z]?)", token, re.I)
        if not m:
            # A trailing letter in a range such as 2a-c belongs to the same parent label.
            if i and re.fullmatch(r"[a-z]", token, re.I):
                prev = re.fullmatch(r"(S?)(\d+)[a-z]?", tokens[i-1].strip(), re.I)
                if prev:
                    label = ("S" if prev.group(1) else "") + prev.group(2)
                    if label not in out: out.append(label)
            i += 1
            continue
        prefix, number, _letter = m.groups()
        label = prefix.upper() + number
        if label not in out: out.append(label)
        if i + 1 < len(tokens):
            nxt = tokens[i+1].strip()
            end = re.fullmatch(r"(S?)(\d+)([a-z]?)", nxt, re.I)
            if end and (not prefix or not end.group(1) or prefix.lower() == end.group(1).lower()):
                end_num = int(end.group(2))
                start_num = int(number)
                if end_num > start_num and end_num - start_num <= 100:
                    for n in range(start_num + 1, end_num + 1):
                        v = prefix.upper() + str(n)
                        if v not in out: out.append(v)
                i += 2
                continue
            if re.fullmatch(r"[a-z]", nxt, re.I):
                i += 2
                continue
        i += 1
    return out


def extract_labels(text):
    labels = set()
    for m in KIND_PATTERN.finditer(text):
        kind = m.group("kind").lower().rstrip(".")
        if kind.startswith("fig"): typ = "Figure"
        elif kind.startswith("table"): typ = "Table"
        elif kind.startswith("section"): typ = "Section"
        else: typ = "Note"
        supp = bool(m.group("supp"))
        for num in _expand_items(m.group("items")):
            if supp and not num.startswith("S"): num = "S" + num
            if num[-1:].isalpha() and not num.startswith("S"): num = num[:-1]
            labels.add(typ + " " + num.upper())
    # Explicit section-style references such as "Section S1" are covered above.
    return labels


def _ordered_kind_numbers(text, kind_prefix):
    vals = []
    for match in KIND_PATTERN.finditer(text):
        kind = match.group("kind").lower().rstrip(".")
        if not kind.startswith(kind_prefix):
            continue
        for label in _expand_items(match.group("items")):
            if label.startswith("S"):
                continue
            try:
                number = int(re.match(r"\d+", label).group(0))
            except (AttributeError, ValueError):
                continue
            if number not in vals:
                vals.append(number)
    return vals


def figure_numbers(text):
    return _ordered_kind_numbers(text, "fig")


def table_numbers(text):
    return _ordered_kind_numbers(text, "table")


def unique_order(text, getter, name):
    vals = []
    for n in getter(text):
        if n not in vals: vals.append(n)
    if vals != sorted(vals):
        return {"type": name.lower() + "_citation_order", "severity": "warning",
                "first_citation_order": vals, "message": "First citation order is not ascending."}
    return None


def si_labels(text):
    out = set()
    for raw in text.splitlines():
        line = raw.strip()
        if not line: continue
        # Numbered SI sections commonly omit the word "Section" entirely.
        m = re.match(r"^S(\d+)\s*(?:\.|\s+)", line, re.I)
        if m:
            out.add("Section S" + m.group(1))
        for typ in ("Figure", "Table", "Note", "Section"):
            m = re.match(r"^Supplementary\s+" + typ + r"s?\s+(S?\d+[a-z]?(?:\s*(?:,|and|&|to|[-–—])\s*(?:S?\d+[a-z]?|[a-z]))*)", line, re.I)
            if m:
                for num in _expand_items(m.group(1)):
                    if not num.startswith("S"): num = "S" + num
                    out.add(typ + " " + num.upper().rstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
        # Explicitly labeled Figure S1 / Fig. S1 / Table S1 / Note S1 / Section S1.
        m = re.match(r"^(?:Fig(?:ure)?s?\.?|Tables?|Sections?|Notes?)\s+(S\d+[a-z]?(?:\s*(?:,|and|&|to|[-–—])\s*(?:S?\d+[a-z]?|[a-z]))*)", line, re.I)
        if m:
            kind = m.group(0).split()[0].lower().rstrip(".")
            typ = "Figure" if kind.startswith("fig") else "Table" if kind.startswith("table") else "Section" if kind.startswith("section") else "Note"
            for num in _expand_items(m.group(1)):
                if not num.startswith("S"): num = "S" + num
                out.add(typ + " " + num.upper().rstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
    return out


def values(text):
    return {re.sub(r"\s+", "", x).lower() for x in VALUE.findall(text)}


def abstract_section(paras):
    start = None
    inline = ""
    for i, p in enumerate(paras):
        s = p["text"].strip()
        m = re.match(r"^Abstract\s*:\s*(.*)$", s, re.I)
        if m:
            start, inline = i, m.group(1).strip()
            break
        if re.fullmatch(r"Abstract", s, re.I):
            start = i
            break
    if start is None: return None, "", []
    collected = []
    if inline: collected.append(inline)
    end = len(paras)
    for i in range(start + 1, len(paras)):
        p = paras[i]
        s = p["text"].strip()
        if not s: continue
        numbered = re.match(r"^\d+\.\s+[A-Z]", s)
        if p["level"] is not None or ABSTRACT_END.match(s) or numbered:
            end = i
            break
        collected.append(s)
    if start + 1 < len(paras) and inline:
        # The Abstract: paragraph's remainder is itself a paragraph in the extracted body.
        indexes = [start] + list(range(start + 1, end))
    else:
        indexes = list(range(start + 1, end))
    return start, "\n".join(collected), indexes


REFERENCE_BACKMATTER = re.compile(
    r"^(?:Figures?|Figure\s+Captions?|Tables?|Table\s+Captions?|Table\s+of\s+Contents|TOC|"
    r"Acknowledgements?|Acknowledgments?|Funding|Author\s+Contributions|Competing\s+Interests|"
    r"Supporting\s+Information|Appendix)\b", re.I)
REFERENCE_CAPTION = re.compile(r"^(?:Figure|Fig\.?|Table)\s+\d+\b", re.I)
REFERENCE_NUMBERED = re.compile(
    r"^(?:\[\s*\d{1,3}\s*\]|\d{1,3}[.)])\s*(?P<payload>\S.*)$")
REFERENCE_AUTHOR_YEAR = re.compile(
    r"^(?:(?:[A-Z]\.\s*){1,3})?[A-ZÀ-ÖØ-Þ][A-Za-zÀ-ÖØ-öø-ÿ’'-]+"
    r"(?:,\s*[A-Z](?:\.\s*[A-Z])?\.?)?(?:\s+et\s+al\.?)?,?\s*"
    r"\(?\s*(?:19|20)\d{2}[a-z]?\s*\)?\b", re.I)
REFERENCE_JOURNAL_VOLUME_PAGE = re.compile(
    r"\b(?:19|20)\d{2}\s*,?\s*\d{1,4}\s*,\s*\d{1,7}(?:\s*[-–—]\s*\d{1,7})?\b")
REFERENCE_DOI_ONLY = re.compile(
    r"^(?:(?:doi\s*:\s*)|(?:https?://(?:dx\.)?doi\.org/))?"
    r"10\.\d{4,9}/[-._;()/:A-Z0-9]+[.,;:]?$", re.I)
REFERENCE_PAGE_ONLY = re.compile(
    r"^(?:pp?\.?\s*)?\d{1,6}(?:\s*[-–—]\s*\d{1,6})?[.,;]?$", re.I)


def _is_reference_entry(text):
    """Recognize common numbered, author-year, and journal/DOI reference forms."""
    numbered = REFERENCE_NUMBERED.match(text)
    if numbered:
        payload = numbered.group("payload")
        if (len(payload) >= 16 or DOI.search(payload)
                or re.search(r"\b(?:19|20)\d{2}\b", payload)):
            return True
    return bool(
        REFERENCE_AUTHOR_YEAR.match(text)
        or (REFERENCE_JOURNAL_VOLUME_PAGE.search(text) and len(text) >= 24)
        or (DOI.search(text) and len(text) >= 45)
    )


def _is_short_reference_continuation(text):
    """Recognize DOI-only and page-only paragraphs belonging to the prior entry."""
    return bool(REFERENCE_DOI_ONLY.match(text) or REFERENCE_PAGE_ONLY.match(text))


def reference_entries(paras):
    """Collect reference paragraphs and stop robustly at back matter."""
    in_refs = False
    refs = []
    unmatched_streak = 0
    for p in paras:
        s = p["text"].strip()
        if not s:
            continue
        if re.match(r"^(?:References|Bibliography)\s*:?$", s, re.I):
            in_refs = True
            unmatched_streak = 0
            continue
        if not in_refs:
            continue

        # Back-matter headings and explicit caption labels are boundaries even
        # when Word reports no Heading style for the paragraph.
        if REFERENCE_BACKMATTER.match(s) or REFERENCE_CAPTION.match(s):
            break

        if _is_reference_entry(s):
            refs.append(s)
            unmatched_streak = 0
            continue

        if _is_short_reference_continuation(s) and refs:
            refs[-1] += " " + s
            unmatched_streak = 0
            continue

        # Retain the prior Heading-style boundary as an additional strong cue.
        if p.get("level") is not None:
            break

        unmatched_streak += 1
        if unmatched_streak >= 2:
            break
    return refs

def manuscript_report(main, si):
    paras, text = main["paragraphs"], main["plain"]
    abs_i, abstract, abstract_indexes = abstract_section(paras)
    con_i = next((i for i,p in enumerate(paras) if re.search(r"^\s*(?:\d+\.\s+)?Conclusions?\s*$", p["text"], re.I)), None)
    conclusion = "\n".join(p["text"] for p in paras[con_i + 1:] if p["text"].strip()) if con_i is not None else ""
    excluded = set(abstract_indexes)
    body = "\n".join(p["text"] for i,p in enumerate(paras) if i not in excluded and (con_i is None or i < con_i))
    issues = [x for x in (unique_order(text, figure_numbers, "Figure"), unique_order(text, table_numbers, "Table")) if x]
    main_si = {x for x in extract_labels(text) if x.split()[-1].startswith("S")}
    actual_si = si_labels(si["plain"]) if si else set()
    main_sections = {x for x in main_si if x.startswith("Section ")}
    main_objects = main_si - main_sections
    actual_sections = {x for x in actual_si if x.startswith("Section ")}
    actual_objects = actual_si - actual_sections
    missing = sorted(main_objects - actual_objects) if si else []
    orphan = sorted(actual_objects - main_objects) if si else []
    orphan_sections = sorted(actual_sections - main_sections) if si else []
    if missing: issues.append({"type": "missing_si_items", "severity": "warning", "items": missing})
    if orphan: issues.append({"type": "orphan_si_items", "severity": "info", "items": orphan})
    refs = reference_entries(paras)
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
    equation_ids = set(re.findall(r"\b(?:Eq\.?|Equation)\s*\(?\s*(\d{1,3})\s*\)?", text, re.I))
    omml_count = sum(1 for p in paras if p["has_math"])
    standalone = set(re.findall(r"(?:\t|\s{2,})\((\d{1,3})\)\s*$", text, re.M))
    equation_count = len(equation_ids | standalone) + omml_count
    stats = {
        "main_word_count": len(WORD.findall(text)),
        "abstract_word_count": len(WORD.findall(abstract)) if abs_i is not None else None,
        "abstract_paragraph_count": len(abstract_indexes),
        "abstract_detected": abs_i is not None,
        "figure_label_count": len(set(figure_numbers(text))),
        "table_label_count": len(set(table_numbers(text))),
        "equation_label_count": equation_count,
        "reference_entry_count": len(refs),
        "table_count": len(main["tables"]),
    }
    warning = None
    if abs_i is not None and (stats["abstract_word_count"] > 600 or stats["abstract_paragraph_count"] > 3):
        warning = {"word_count": stats["abstract_word_count"], "paragraph_count": stats["abstract_paragraph_count"],
                   "message": "Abstract extraction exceeds 600 words or 3 paragraphs; manually verify the boundary before downstream numerical-consistency review."}
    return {
        "schema_version": "1.1", "mode": "manuscript", "source": Path(main["path"]).name,
        "si_source": Path(si["path"]).name if si else None,
        "statistics": stats,
        "abstract_boundary_warning": warning,
        "si_cross_references": {"main_text_references": sorted(main_si), "si_labeled_items": sorted(actual_si),
            "main_text_section_references": sorted(main_sections), "si_labeled_sections": sorted(actual_sections),
            "orphan_sections_in_si": orphan_sections, "section_orphan_as_info": True,
            "missing_in_si": missing, "orphan_in_si": orphan, "si_supplied": si is not None},
        "duplicate_dois": duplicate_dois, "suspected_duplicate_references": duplicate_refs,
        "numeric_consistency": {"abstract_values": sorted(av), "values_repeated_in_body_or_conclusion": sorted(av & (bv | cv)),
            "abstract_values_not_repeated_outside_abstract": sorted(av - (bv | cv)),
            "note": "Heuristic only; equivalent unit conversions and rounding require human review."},
        "issues": issues,
        "limitations": ["Text-only extraction cannot assess visual figure quality or scientific validity.",
            "SI matching is label-based and requires semantic confirmation.",
            "Citation-order and numeric-consistency alerts are heuristics, not proof of error.",
            "The abstract boundary warning is a manual-review prompt, not a finding of manuscript error."]
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--mode", choices=("proposal", "manuscript"), required=True)
    ap.add_argument("--main", type=Path, required=True)
    ap.add_argument("--si", type=Path)
    ap.add_argument("--cover-letter", type=Path)
    ap.add_argument("--out-dir", type=Path)
    a = ap.parse_args()
    if a.mode == "proposal" and a.si: ap.error("--si is only supported in manuscript mode")
    if a.mode == "proposal" and a.cover_letter: ap.error("--cover-letter is only supported in manuscript mode")
    if a.mode == "manuscript" and a.si and not a.si.is_file(): ap.error("SI DOCX not found: " + str(a.si))
    if a.cover_letter and not a.cover_letter.is_file(): ap.error("Cover Letter DOCX not found: " + str(a.cover_letter))
    out = a.out_dir or a.main.parent / (a.main.stem + "_preflight")
    try:
        main_doc = read_docx(a.main)
        out.mkdir(parents=True, exist_ok=True)
        (out / "extracted_main.md").write_text(render(main_doc, "main document"), encoding="utf-8")
        if a.mode == "proposal":
            result = {"mode": "proposal", "source": a.main.name, "word_count": len(WORD.findall(main_doc["plain"])),
                "paragraph_count": len(main_doc["paragraphs"]), "table_count": len(main_doc["tables"]),
                "comments_count": len(main_doc["comments"]), "footnotes_count": len(main_doc["footnotes"]),
                "publication_format_checks": "not_run_by_design", "issues": []}
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        si_doc = read_docx(a.si) if a.si else None
        cl_doc = read_docx(a.cover_letter) if a.cover_letter else None
        if si_doc: (out / "extracted_si.md").write_text(render(si_doc, "supporting information"), encoding="utf-8")
        if cl_doc: (out / "extracted_cover_letter.md").write_text(render(cl_doc, "cover letter", prefix="CL-P"), encoding="utf-8")
        report = manuscript_report(main_doc, si_doc)
        report["cover_letter_supplied"] = cl_doc is not None
        report["cover_letter_word_count"] = len(WORD.findall(cl_doc["plain"])) if cl_doc else 0
        report["cover_letter_paragraph_count"] = len(cl_doc["paragraphs"]) if cl_doc else 0
        (out / "preflight_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"output_dir": str(out), "issue_count": len(report["issues"]), "issues": report["issues"]}, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        print("docx_preflight: error: " + str(exc), file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())