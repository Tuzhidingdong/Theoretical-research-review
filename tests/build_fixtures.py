#!/usr/bin/env python3
"""Build reproducible minimal OOXML DOCX fixtures using only the stdlib."""
from pathlib import Path
import zipfile
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent / "fixtures"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
XML = "http://www.w3.org/XML/1998/namespace"


def run(text):
    return '<w:r><w:t xml:space="preserve">%s</w:t></w:r>' % escape(text)


def para(text, style=None, comment=False, math=None, deleted=None, inserted=None):
    ppr = '<w:pPr><w:pStyle w:val="%s"/></w:pPr>' % style if style else ""
    marker = '<w:commentRangeStart w:id="0"/>' if comment else ""
    end = '<w:commentRangeEnd w:id="0"/><w:r><w:commentReference w:id="0"/></w:r>' if comment else ""
    content = run(text)
    if deleted:
        content += '<w:del><w:r><w:delText>%s</w:delText></w:r></w:del>' % escape(deleted)
    if inserted:
        content += '<w:ins><w:r><w:t>%s</w:t></w:r></w:ins>' % escape(inserted)
    if math:
        content += '<m:oMath><m:r><m:t>%s</m:t></m:r></m:oMath>' % escape(math)
    return '<w:p>%s%s%s%s</w:p>' % (ppr, marker, content, end)


def table(rows):
    return '<w:tbl>' + ''.join('<w:tr>' + ''.join('<w:tc><w:p>%s</w:p></w:tc>' % run(c) for c in row) + '</w:tr>' for row in rows) + '</w:tbl>'


def build(name, paragraphs, tables=(), comments=(), footnotes=(), no_styles=False):
    body = ''.join(para(p[0], p[1] if len(p) > 1 else None,
                        p[2] if len(p) > 2 else False,
                        p[3] if len(p) > 3 else None,
                        p[4] if len(p) > 4 else None,
                        p[5] if len(p) > 5 else None) for p in paragraphs)
    body += ''.join(table(t) for t in tables)
    document = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' + (
        '<w:document xmlns:w="%s" xmlns:r="%s" xmlns:m="%s"><w:body>%s<w:sectPr/></w:body></w:document>' % (W, R, M, body))
    types = '''<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'''
    rels = '''<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''
    styles = '<w:styles xmlns:w="%s"><w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:pPr><w:outlineLvl w:val="0"/></w:pPr></w:style><w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:pPr><w:outlineLvl w:val="1"/></w:pPr></w:style><w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/></w:style></w:styles>' % W
    docrels = '''<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'''
    payloads = {}
    if comments:
        types += '<Override PartName="/word/comments.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.comments+xml"/>'
        docrels += '<Relationship Id="rComments" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments" Target="comments.xml"/>'
        payloads["word/comments.xml"] = '<?xml version="1.0"?><w:comments xmlns:w="%s">%s</w:comments>' % (
            W, ''.join('<w:comment w:id="%s" w:author="Reviewer"><w:p>%s</w:p></w:comment>' % (i, run(t)) for i,t in comments))
    if footnotes:
        types += '<Override PartName="/word/footnotes.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml"/>'
        docrels += '<Relationship Id="rFootnotes" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footnotes" Target="footnotes.xml"/>'
        payloads["word/footnotes.xml"] = '<?xml version="1.0"?><w:footnotes xmlns:w="%s">%s</w:footnotes>' % (
            W, ''.join('<w:footnote w:id="%s"><w:p>%s</w:p></w:footnote>' % (i, run(t)) for i,t in footnotes))
    types += '</Types>'
    docrels += '</Relationships>'
    ROOT.mkdir(parents=True, exist_ok=True)
    path = ROOT / name
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", types)
        z.writestr("_rels/.rels", rels)
        z.writestr("word/document.xml", document)
        if not no_styles:
            z.writestr("word/styles.xml", styles)
        z.writestr("word/_rels/document.xml.rels", docrels)
        for key, value in payloads.items(): z.writestr(key, value)
    return path


def main():
    proposal = [
        ("A universal interfacial mechanism explains all water-mediated adsorption.", "Title"),
        ("Abstract", "Heading1"),
        ("This proposal will prove a universal mechanism for all aqueous interfaces.", None),
        ("Hypothesis", "Heading1"),
        ("The surface always binds water more strongly under every condition.", None),
        ("Method", "Heading1"),
        ("Pure GGA calculations will describe weak water adsorption without a dispersion correction.", None),
        ("No high-level benchmark or cutoff/k-point convergence test is planned.", None),
        ("The solvent parameter will be adjusted until the computed adsorption energy matches the target value.", None),
        ("All calculations will support the hypothesis; no result is defined as a stop condition.", None),
        ("This line has intentionally awkward spacing and punctuation !!!", None, True),
    ]
    build("sample_bad_proposal.docx", proposal,
          tables=[[['Parameter', 'Value'], ['solvent', 'fitted to target']]],
          comments=[(0, "Please clarify the validation plan.")], footnotes=[(1, "Illustrative footnote.")])
    manuscript = [
        ("A universal mechanism for aqueous catalysis", "Title"), ("Abstract", "Heading1"),
        ("We establish a universal mechanism for all aqueous catalysts using two idealized models. The predicted barrier is 0.25 eV and turnover improves by 40%. The known trend is presented here as a new prediction.", None),
        ("Introduction", "Heading1"), ("Prior reports support an alternative pathway, but this counterexample is not discussed.", None),
        ("Results", "Heading1"), ("Figure 3 shows the proposed mechanism.", None), ("Fig. 2 compares the two ideal models.", None),
        ("Table 2 lists the parameters.", None), ("Table 1 reports the convergence data, although no k-point or sampling convergence was performed.", None),
        ("Table S3 contains supplementary values.", None), ("See Section S2 and Note S5 for additional computational details.", None),
        ("The MLIP force errors were not audited against an independent DFT test set.", None),
        ("The calculated 0.25 eV barrier and 40% increase are consistent with the conclusion.", None),
        ("Conclusions", "Heading1"), ("The universal mechanism is proven for all systems.", None),
        ("References", "Heading1"), ("[1] Example paper. DOI: 10.1234/example.5678", None),
        ("[2] Duplicate DOI entry. DOI: 10.1234/example.5678", None), ("[3] Another work on computational chemistry.", None),
    ]
    build("sample_bad_manuscript.docx", manuscript, tables=[[['Metric', 'Value'], ['barrier', '0.25 eV']]])
    si = [("Supporting Information", "Title"), ("Section S2. Computational details.", "Heading2"),
          ("Note S5. Supplemental methodological note.", "Heading2"), ("Figure S4. Uncited supplemental figure.", "Heading2"),
          ("Table S1. Uncited supplemental table.", "Heading2")]
    build("sample_bad_si.docx", si)

    good_proposal = [
        ("A bounded mechanism test for aqueous Zn interfaces", "Title"), ("Question", "Heading1"),
        ("We test whether interfacial water orientation changes the relative stability of two explicitly defined Zn surface motifs.", None),
        ("Falsifiable hypothesis", "Heading1"), ("The orientation-resolved descriptor predicts a 0.10–0.20 eV ordering difference; a sign reversal in the held-out configuration set falsifies the hypothesis.", None),
        ("Methods and independent inputs", "Heading1"), ("The functional, dispersion correction, slab thickness, cutoff, and k-point mesh are fixed from published benchmarks before target calculations.", None),
        ("Validation and stop rule", "Heading1"), ("A separate reference set is withheld; stop if the benchmark error exceeds 0.05 eV or the ordering changes across the prespecified sensitivity range.", None),
    ]
    build("sample_good_proposal.docx", good_proposal)
    abstract_good = "We examine two explicitly defined aqueous Zn surface motifs using benchmarked calculations and independent configuration sampling. The predicted ordering difference is 0.14 eV with a stated uncertainty of 0.04 eV. A held-out configuration set tests transferability, and a sign reversal defines a falsification condition. The conclusion is restricted to the modeled pH, coverage, and surface structures."
    good_ms = [("A bounded descriptor for water orientation at Zn interfaces", "Title"), ("Abstract", "Heading1"),
               (abstract_good, None), ("Introduction", "Heading1"),
               ("The study addresses a defined interface question and does not claim universal behavior.", None),
               ("Methods", "Heading1"), ("The cutoff, k-point mesh, slab thickness, and dispersion settings were benchmarked before production calculations.", None),
               ("Results", "Heading1"), ("Figure 1 summarizes the two modeled motifs. Figure S1 and Table S1 are provided in the SI; see Section S1 for convergence details.", None),
               ("Table 1 reports the parameter sensitivity and uncertainty budget.", None),
               ("Conclusion", "Heading1"), ("For the modeled pH and coverage window, the descriptor tracks the calculated ordering; broader transfer remains untested.", None),
               ("References", "Heading1"), ("[1] Benchmark methods paper. DOI: 10.5555/methods.2026.001", None)]
    build("sample_good_manuscript.docx", good_ms)
    good_si = [("Supporting Information", "Title"), ("Section S1. Sampling and convergence details.", "Heading2"),
               ("Section S9. An unreferenced structural section.", "Heading2"),
               ("Figure S1. Independent configuration set.", "Heading2"), ("Table S1. Force and energy error budget.", "Heading2")]
    build("sample_good_si.docx", good_si)
    good_cl = [("Dear Editor", None), ("We submit a study of a bounded descriptor for water orientation at two modeled aqueous Zn surface motifs.", None),
               ("The abstract and conclusion restrict the result to the modeled pH and coverage window; no universal or experimentally established performance claim is made.", None),
               ("Sincerely", None)]
    build("sample_good_cover_letter.docx", good_cl)

    # Exactly 150 lexical words; the next paragraph must not be swallowed into the abstract.
    abstract_150 = " ".join(["evidence" for _ in range(150)])
    edge_ms = [("A parsing boundary regression sample", None), ("Abstract: " + abstract_150, None),
               ("Keywords: Zn, interface, uncertainty", None), ("1. Introduction", None),
               ("The Zn(002) surface is compared with a second model. Figures S1–S3 and Tables S1-S2 summarize the supplementary results.", None, False, None, "DELETED_REVISION_TEXT", "INSERTED_REVISION_TEXT"),
               ("Equation text follows: ", None, False, "E = mc^2"),
               ("1. Results", None), ("The measured trend is restricted to the modeled configuration set.", None),
               ("References", None), ("[1] A real reference entry. DOI: 10.1234/edge.2026", None)]
    build("sample_edge_manuscript.docx", edge_ms, no_styles=True)
    edge_si = [("Supporting Information", None), ("S1. Computational details and sampling protocol.", None),
               ("S2. Uncertainty and sensitivity checks.", None), ("Supplementary Figure 1. Panel overview.", None),
               ("Supplementary Figure 2. Additional configurations.", None), ("Supplementary Figure 3. Convergence.", None),
               ("Supplementary Table 1. Parameter values.", None), ("Supplementary Table 2. Sensitivity analysis.", None)]
    build("sample_edge_si.docx", edge_si, no_styles=True)

    backmatter_reference = [
        ("A manuscript with back matter after references", "Title"),
        ("References", "Heading1"),
        ("[1] A. Author et al. A journal article. J. Chem. Phys. 2020, 152, 123456.", None),
        ("[2] B. Author. Another journal article. DOI: 10.1000/example.2021", None),
    ]
    build("sample_refs_before_figures.docx", backmatter_reference + [
        ("Figures", None), ("Figure 1. Main figure caption.", None),
        ("1. Introduction", None), ("2. Results", None),
    ], no_styles=True)
    build("sample_refs_before_captions.docx", backmatter_reference + [
        ("Figure Captions", None), ("Figure 1. Main figure caption.", None),
    ], no_styles=True)
    build("sample_refs_before_toc.docx", backmatter_reference + [
        ("Table of Contents", None), ("1. Introduction", None), ("2. Results", None),
    ], no_styles=True)

    print("Generated fixtures in", ROOT)
    for name in ("sample_bad_proposal.docx", "sample_bad_manuscript.docx", "sample_bad_si.docx",
                 "sample_good_proposal.docx", "sample_good_manuscript.docx", "sample_good_si.docx",
                 "sample_good_cover_letter.docx", "sample_edge_manuscript.docx", "sample_edge_si.docx",
                 "sample_refs_before_figures.docx", "sample_refs_before_captions.docx", "sample_refs_before_toc.docx"):
        print("-", name, (ROOT / name).stat().st_size, "bytes")

if __name__ == "__main__":
    main()