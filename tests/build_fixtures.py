#!/usr/bin/env python3
"""Build reproducible minimal OOXML DOCX fixtures using only the stdlib."""
from pathlib import Path
import zipfile
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent / "fixtures"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
XML = "http://www.w3.org/XML/1998/namespace"

def run(text):
    return '<w:r><w:t xml:space="preserve">%s</w:t></w:r>' % escape(text)

def para(text, style=None, comment=False):
    ppr = '<w:pPr><w:pStyle w:val="%s"/></w:pPr>' % style if style else ""
    marker = '<w:commentRangeStart w:id="0"/>' if comment else ""
    end = '<w:commentRangeEnd w:id="0"/><w:r><w:commentReference w:id="0"/></w:r>' if comment else ""
    return '<w:p>%s%s%s%s</w:p>' % (ppr, marker, run(text), end)

def table(rows):
    return '<w:tbl>' + ''.join('<w:tr>' + ''.join('<w:tc><w:p>%s</w:p></w:tc>' % run(c) for c in row) + '</w:tr>' for row in rows) + '</w:tbl>'

def build(name, paragraphs, tables=(), comments=(), footnotes=()):
    body = ''.join(para(p[0], p[1] if len(p) > 1 else None, p[2] if len(p) > 2 else False) for p in paragraphs)
    body += ''.join(table(t) for t in tables)
    document = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' + (
        '<w:document xmlns:w="%s" xmlns:r="%s"><w:body>%s<w:sectPr/></w:body></w:document>' % (W, R, body))
    types = '''<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'''
    rels = '''<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''
    styles = '''<?xml version="1.0" encoding="UTF-8"?>
<w:styles xmlns:w="%s">
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:pPr><w:outlineLvl w:val="0"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:pPr><w:outlineLvl w:val="1"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/></w:style>
</w:styles>''' % W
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
          tables=[[["Parameter", "Value"], ["solvent", "fitted to target"]]],
          comments=[(0, "Please clarify the validation plan.")],
          footnotes=[(1, "Illustrative footnote.")])
    manuscript = [
        ("A universal mechanism for aqueous catalysis", "Title"),
        ("Abstract", "Heading1"),
        ("We establish a universal mechanism for all aqueous catalysts using two idealized models. The predicted barrier is 0.25 eV and turnover improves by 40%. The known trend is presented here as a new prediction.", None),
        ("Introduction", "Heading1"),
        ("Prior reports support an alternative pathway, but this counterexample is not discussed.", None),
        ("Results", "Heading1"),
        ("Figure 3 shows the proposed mechanism.", None),
        ("Fig. 2 compares the two ideal models.", None),
        ("Table 2 lists the parameters.", None),
        ("Table 1 reports the convergence data, although no k-point or sampling convergence was performed.", None),
        ("Table S3 contains supplementary values.", None),
        ("See Section S2 and Note S5 for additional computational details.", None),
        ("The MLIP force errors were not audited against an independent DFT test set.", None),
        ("The calculated 0.25 eV barrier and 40% increase are consistent with the conclusion.", None),
        ("Conclusions", "Heading1"),
        ("The universal mechanism is proven for all systems.", None),
        ("References", "Heading1"),
        ("[1] Example paper. DOI: 10.1234/example.5678", None),
        ("[2] Duplicate DOI entry. DOI: 10.1234/example.5678", None),
        ("[3] Another work on computational chemistry.", None),
    ]
    build("sample_bad_manuscript.docx", manuscript,
          tables=[[["Metric", "Value"], ["barrier", "0.25 eV"]]])
    si = [
        ("Supporting Information", "Title"),
        ("Section S2. Computational details.", "Heading2"),
        ("Note S5. Supplemental methodological note.", "Heading2"),
        ("Figure S4. Uncited supplemental figure.", "Heading2"),
        ("Table S1. Uncited supplemental table.", "Heading2"),
    ]
    build("sample_bad_si.docx", si)
    print("Generated fixtures in", ROOT)
    for name in ("sample_bad_proposal.docx", "sample_bad_manuscript.docx", "sample_bad_si.docx"):
        print("-", name, (ROOT / name).stat().st_size, "bytes")

if __name__ == "__main__":
    main()
