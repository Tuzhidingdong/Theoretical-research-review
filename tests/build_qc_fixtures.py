"""Generate minimal DOCX fixtures with standard library only, including embedded PNGs."""
from __future__ import annotations
import binascii, struct, zlib, zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT=Path(__file__).resolve().parent/'fixtures'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
M='http://schemas.openxmlformats.org/officeDocument/2006/math'
WP='http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
PIC='http://schemas.openxmlformats.org/drawingml/2006/picture'

def _chunk(tag,data):
    return struct.pack('>I',len(data))+tag+data+struct.pack('>I',binascii.crc32(tag+data)&0xffffffff)

def png(width,height,rgb=(40,80,120)):
    raw=b''.join(b'\x00'+bytes(rgb)*width for _ in range(height))
    return b'\x89PNG\r\n\x1a\n'+_chunk(b'IHDR',struct.pack('>IIBBBBB',width,height,8,2,0,0,0))+_chunk(b'IDAT',zlib.compress(raw))+_chunk(b'IEND',b'')

def p(text,style=None,deleted=None,inserted=None,comment=False,highlight=False,math=None,image=False):
    ppr=f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ''
    runs=f'<w:r><w:t xml:space="preserve">{escape(text)}</w:t></w:r>'
    if deleted: runs+=f'<w:del><w:r><w:delText>{escape(deleted)}</w:delText></w:r></w:del>'
    if inserted: runs+=f'<w:ins><w:r><w:t>{escape(inserted)}</w:t></w:r></w:ins>'
    if comment: runs='<w:commentRangeStart w:id="0"/>'+runs+'<w:commentRangeEnd w:id="0"/><w:r><w:commentReference w:id="0"/></w:r>'
    if highlight: runs=runs.replace('<w:r><w:t', '<w:r><w:rPr><w:highlight w:val="yellow"/></w:rPr><w:t', 1)
    if math: runs+=f'<m:oMath><m:r><m:t>{escape(math)}</m:t></m:r></m:oMath>'
    if image:
        runs+='''<w:r><w:drawing><wp:inline><wp:extent cx="1828800" cy="914400"/><wp:docPr id="1" name="Picture 1"/><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:blipFill><a:blip r:embed="rIdImg"/></pic:blipFill></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>'''
    return f'<w:p>{ppr}{runs}</w:p>'

def tbl(rows):
    return '<w:tbl>'+''.join('<w:tr>'+''.join('<w:tc><w:p><w:r><w:t>'+escape(c)+'</w:t></w:r></w:p></w:tc>' for c in row)+'</w:tr>' for row in rows)+'</w:tbl>'

def build(name,paras,tables=(),images=(),comments=(),no_styles=False):
    body=''.join(p(**x) if isinstance(x,dict) else p(*x) for x in paras)+''.join(tbl(t) for t in tables)
    doc=f'''<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="{W}" xmlns:r="{R}" xmlns:m="{M}" xmlns:wp="{WP}" xmlns:a="{A}" xmlns:pic="{PIC}"><w:body>{body}<w:sectPr/></w:body></w:document>'''
    types='''<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>'''
    rels=f'''<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'''
    dr=f'''<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'''
    payload={}
    if images:
        for i,(name_img,data) in enumerate(images):
            rid='rIdImg' if i==0 else f'rIdImg{i}'
            dr+=f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{name_img}"/>'
            payload['word/media/'+name_img]=data
    if comments:
        types=types.replace('</Types>','<Override PartName="/word/comments.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.comments+xml"/></Types>')
        dr+=f'<Relationship Id="rComments" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments" Target="comments.xml"/>'
        payload['word/comments.xml']=f'<w:comments xmlns:w="{W}">'+''.join(f'<w:comment w:id="{i}" w:author="Test"><w:p><w:r><w:t>{escape(t)}</w:t></w:r></w:p></w:comment>' for i,t in enumerate(comments))+'</w:comments>'
    dr+='</Relationships>'
    styles=f'''<w:styles xmlns:w="{W}"><w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/></w:style><w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/></w:style><w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/></w:style></w:styles>'''
    ROOT.mkdir(parents=True,exist_ok=True)
    path=ROOT/name
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml',types); z.writestr('_rels/.rels',rels); z.writestr('word/document.xml',doc); z.writestr('word/_rels/document.xml.rels',dr)
        if not no_styles: z.writestr('word/styles.xml',styles)
        for n,d in payload.items(): z.writestr(n,d)
    return path

def generate():
    main=build('main_bad.docx',[
        ('A submission fixture with deliberate formatting defects','Title'),('Abstract','Heading1'),
        ('The adsorption barrier is 0.25 eV at 300 K. XRD analysis is used.',''),
        ('Keywords: catalysis, materials',''),('1. Introduction','Heading1'),
        {'text':'The barrier is 0.30 eV at 300 K; x-ray diffraction (XRD) was used. XRD supports the panel. The current density is 10 mA cm-2 and 12 mA/cm2. Energy is 2 kJ mol-1 and 3 kJ/mol. Samples wt% and wt.% were compared. Temperature is 25 °C and 298 K. The multiplier is 2.5×. n = 5. Cutoff 400 eV. [TODO]','deleted':'old text','inserted':'new text','highlight':True},
        ('Figure 1. Low-resolution image.',''),{'text':'Figure 1 shows the trend. Figure S1 and Table S1 are in the SI; see Section S1.','image':True},
        ('Table 1. Parameters',''),('The barrier remains 0.25 eV.',''),('Conclusions','Heading1'),('The barrier is 0.25 eV.',''),('References','Heading1'),
        ('[1] Example author. Journal title. 2024, 1, 10. DOI: 10.1234/duplicate',''),('[2] Repeated DOI. Journal title. 2023, 2, 20. DOI: 10.1234/duplicate',''),('[3] Short no year','')],
        tables=[[['Parameter','Value'],['cutoff','400 eV']]],images=[('low.png',png(100,50))],comments=['Please remove this comment.'])
    stretched=build('stretched.docx',[('Figure 2. Stretched.',''),{'text':'Figure 2 is shown.','image':True}],images=[('stretch.png',png(600,600))])
    si=build('si_bad.docx',[('Supporting Information','Title'),('S1. Computational details','Heading1'),('Figure S1. Supplementary figure',''),('Table S1. Supplementary table',''),('The barrier at 300 K is 0.40 eV.','')])
    cl=build('cover_bad.docx',[('Dear Editor',''),('The barrier is 0.40 eV at 300 K.','')])
    good=build('good.docx',[('Clean manuscript title','Title'),('Abstract','Heading1'),('The study reports a bounded comparison.',''),('Keywords: materials, catalysis',''),('Introduction','Heading1'),('The work is described.',''),('Figure 1. A clear panel.',''),('Figure 1 shows data.',''),('Conclusions','Heading1'),('The conclusion repeats the stated value 0.2 eV.',''),('References','Heading1'),('[1] Author A. Complete journal record 2024, 10, 100. DOI: 10.5555/complete','')])
    main_parent=build('main_parent_refs.docx',[
        ('Parent-level SI references','Title'),('Abstract','Heading1'),
        ('The results are shown in Figure S1 and Table S3.','')])
    si_children=build('si_child_labels.docx',[
        ('Supporting Information','Title'),('Figure S1a. First panel',''),
        ('Figure S1b. Second panel',''),('Table S3a. First table part',''),
        ('Table S3b. Second table part','')])
    main_child=build('main_child_refs.docx',[
        ('Child-level SI references','Title'),('Abstract','Heading1'),
        ('The detailed data are in Figure S1b and Table S3a.','')])
    si_parents=build('si_parent_labels.docx',[
        ('Supporting Information','Title'),('Figure S1. Combined figure',''),
        ('Table S3. Combined table','')])
    si_image=build('si_with_image.docx',[
        ('Supporting Information','Title'),('Figure S8. Embedded SI figure',''),
        {'text':'The SI figure is shown below.','image':True},
        ('Table S8. Supplementary values','')],images=[('si_low.png',png(400,200))])
    return {'main':main,'stretched':stretched,'si':si,'cover':cl,'good':good,
            'main_parent':main_parent,'si_children':si_children,'main_child':main_child,
            'si_parents':si_parents,'si_image':si_image}

if __name__=='__main__':
    for key,path in generate().items(): print(key,path,path.stat().st_size)