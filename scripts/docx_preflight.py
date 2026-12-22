#!/usr/bin/env python3
"""Standard-library OOXML extraction for submission hard-QC; no scientific review."""
from __future__ import annotations
import json, re, zipfile
from pathlib import Path
import xml.etree.ElementTree as ET

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
M = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
WP = '{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
PKG_REL = '{http://schemas.openxmlformats.org/package/2006/relationships}'
WORD = re.compile(r"\b[\w’'-]+\b", re.UNICODE)
DOI = re.compile(r'\b10\.\d{4,9}/[-._;()/:A-Z0-9]+', re.I)
KIND_PATTERN = re.compile(r'\b(?P<supp>Supplementary\s+)?(?P<kind>Figures?|Figs?\.?|Tables?|Sections?|Notes?)\s+(?P<items>S?\d+[a-z]?(?:\s*(?:,|;|and|&|to|[-–—])\s*S?\d+[a-z]?|\s*[-–—]\s*[a-z])*)', re.I)

def _text(node):
    out=[]
    def walk(el):
        if el.tag in (W+'del', W+'delText'): return
        if el.tag == W+'t' and el.text: out.append(el.text); return
        if el.tag in (M+'oMath', M+'oMathPara'):
            val=''.join(x.text or '' for x in el.iter(M+'t'))
            if val: out.append('[MATH: '+val+']')
            return
        if el.tag == W+'tab': out.append('\t'); return
        if el.tag in (W+'br',W+'cr'): out.append('\n'); return
        for child in list(el): walk(child)
    walk(node)
    return ''.join(out).strip()

def _rels(z):
    try: root=ET.fromstring(z.read('word/_rels/document.xml.rels'))
    except KeyError: return {}
    out={}
    for r in root.findall(PKG_REL+'Relationship'):
        if r.get('TargetMode') != 'External': out[r.get('Id','')]=r.get('Target','')
    return out

def read_docx(path):
    path=Path(path)
    if not path.is_file() or path.suffix.lower()!='.docx': raise ValueError(f'Expected an existing .docx: {path}')
    try:
        with zipfile.ZipFile(path) as z:
            root=ET.fromstring(z.read('word/document.xml')); rels=_rels(z)
            styles={}
            try:
                sr=ET.fromstring(z.read('word/styles.xml'))
                for st in sr.findall('.//'+W+'style'):
                    sid=st.get(W+'styleId',''); nm=st.find(W+'name')
                    styles[sid]=nm.get(W+'val',sid) if nm is not None else sid
            except KeyError: pass
            comments={}
            try:
                cr=ET.fromstring(z.read('word/comments.xml'))
                comments={c.get(W+'id',''):_text(c) for c in cr.findall('.//'+W+'comment')}
            except KeyError: pass
            footnotes=[]
            try:
                fr=ET.fromstring(z.read('word/footnotes.xml'))
                for fn in fr.findall('.//'+W+'footnote'):
                    fid=fn.get(W+'id',''); val=_text(fn)
                    if val and not fid.startswith('-'): footnotes.append({'id':fid,'text':val})
            except KeyError: pass
            body=root.find('.//'+W+'body')
            if body is None: raise ValueError('DOCX has no w:body')
            blocks=[]; paragraphs=[]; tables=[]; image_placements=[]
            revisions={'insertions':0,'deletions':0,'move_from':0,'move_to':0}; highlight_count=0; pidx=0
            for child in list(body):
                if child.tag==W+'p':
                    pidx+=1; val=_text(child); ppr=child.find(W+'pPr')
                    ps=ppr.find(W+'pStyle') if ppr is not None else None
                    sid=ps.get(W+'val','') if ps is not None else ''; style=styles.get(sid,sid)
                    level=None; ol=ppr.find(W+'outlineLvl') if ppr is not None else None
                    if ol is not None:
                        try: level=max(1,min(6,int(ol.get(W+'val','0'))+1))
                        except ValueError: pass
                    hm=re.search(r'heading\s*(\d+)',style,re.I)
                    if hm: level=max(1,min(6,int(hm.group(1))))
                    if style.lower() in ('title','subtitle'): level=1
                    cids=set()
                    for mark in child.findall('.//'+W+'commentRangeStart')+child.findall('.//'+W+'commentReference'):
                        cid=mark.get(W+'id','')
                        if cid in comments: cids.add(cid)
                    has_math=any(x.tag in (M+'oMath',M+'oMathPara') for x in child.iter())
                    has_highlight=False
                    for el in child.iter():
                        for key,tag in [('insertions','ins'),('deletions','del'),('move_from','moveFrom'),('move_to','moveTo')]:
                            if el.tag==W+tag: revisions[key]+=1
                        if el.tag==W+'highlight': has_highlight=True; highlight_count+=1
                    row={'index':pidx,'text':val,'level':level,'style':style,'comments':sorted(cids),'has_math':has_math,'has_highlight':has_highlight}
                    paragraphs.append(row); blocks.append({'kind':'paragraph',**row})
                    for drawing in child.iter():
                        if drawing.tag not in (WP+'inline',WP+'anchor'): continue
                        extent=drawing.find(WP+'extent'); blip=drawing.find('.//'+A+'blip')
                        rid=blip.get(R+'embed','') if blip is not None else ''
                        if rid:
                            image_placements.append({'paragraph_index':pidx,'relationship_id':rid,'target':rels.get(rid),
                                'cx':int(extent.get('cx','0')) if extent is not None else None,
                                'cy':int(extent.get('cy','0')) if extent is not None else None,
                                'drawing_kind':'inline' if drawing.tag==WP+'inline' else 'anchor'})
                elif child.tag==W+'tbl':
                    rows=[[_text(tc) for tc in tr.findall(W+'tc')] for tr in child.findall(W+'tr')]
                    tables.append(rows); blocks.append({'kind':'table','rows':rows})
            media=sorted(n for n in z.namelist() if n.startswith('word/media/') and not n.endswith('/'))
            plain='\n'.join([p['text'] for p in paragraphs]+[c for t in tables for row in t for c in row])
            return {'path':str(path),'blocks':blocks,'paragraphs':paragraphs,'tables':tables,'plain':plain,
                'comments':comments,'footnotes':footnotes,'styles':styles,'revision_counts':revisions,
                'highlight_count':highlight_count,'image_placements':image_placements,'relationships':rels,'media_files':media}
    except zipfile.BadZipFile as e: raise ValueError(f'Invalid DOCX/ZIP container: {path}') from e
    except ET.ParseError as e: raise ValueError(f'Malformed OOXML XML: {e}') from e

def render(doc,title,prefix='P'):
    lines=[f'# Extracted {title}','','> Source: '+Path(doc['path']).name,'']; shown=set()
    for b in doc['blocks']:
        if b['kind']=='paragraph':
            if not b['text']: continue
            pid=f'[{prefix}{b["index"]:03d}]'
            lines += [('#'*(b['level']+1)+' ' if b['level'] else '')+b['text']+' '+pid if b['level'] else pid+' '+b['text'],'']
            for cid in b['comments']:
                if cid not in shown: lines += [f'> [Comment #{cid}] {doc["comments"][cid]}','']; shown.add(cid)
        elif b['rows']:
            rows=b['rows']; width=max(map(len,rows),default=0)
            if width:
                rows=[r+['']*(width-len(r)) for r in rows]
                lines += ['| '+' | '.join(rows[0])+' |','| '+' | '.join(['---']*width)+' |']
                lines += ['| '+' | '.join(r)+' |' for r in rows[1:]]+['']
    if doc['footnotes']:
        lines += ['## Footnotes','']+[f'- Footnote {f["id"]}: {f["text"]}' for f in doc['footnotes']]
    return '\n'.join(lines).rstrip()+'\n'

def expand_items(items):
    tokens=re.split(r'\s*(?:,|;|and|&|to|[-–—])\s*',items,flags=re.I); out=[]; i=0
    while i<len(tokens):
        token=tokens[i].strip(); m=re.fullmatch(r'(S?)(\d+)([a-z]?)',token,re.I)
        if not m:
            if i and re.fullmatch(r'[a-z]',token,re.I):
                prev=re.fullmatch(r'(S?)(\d+)[a-z]?',tokens[i-1].strip(),re.I)
                if prev:
                    label=('S' if prev.group(1) else '')+prev.group(2)
                    if label not in out: out.append(label)
            i+=1; continue
        pref,num,_=m.groups(); label=pref.upper()+num
        if label not in out: out.append(label)
        if i+1<len(tokens):
            end=re.fullmatch(r'(S?)(\d+)([a-z]?)',tokens[i+1].strip(),re.I)
            if end and (not pref or not end.group(1) or pref.lower()==end.group(1).lower()):
                a,b=int(num),int(end.group(2))
                if a<b and b-a<=100:
                    for n in range(a+1,b+1):
                        v=pref.upper()+str(n)
                        if v not in out: out.append(v)
                i+=2; continue
            if re.fullmatch(r'[a-z]',tokens[i+1].strip(),re.I): i+=2; continue
        i+=1
    return out

def extract_labels(text):
    labels=set()
    for m in KIND_PATTERN.finditer(text):
        k=m.group('kind').lower().rstrip('.')
        typ='Figure' if k.startswith('fig') else 'Table' if k.startswith('table') else 'Section' if k.startswith('section') else 'Note'
        for n in expand_items(m.group('items')):
            if m.group('supp') and not n.startswith('S'): n='S'+n
            if n[-1:].isalpha() and not n.startswith('S'): n=n[:-1]
            labels.add(typ+' '+n.upper())
    return labels

def si_labels(text):
    out=set()
    for line in text.splitlines():
        s=line.strip()
        m=re.match(r'^S(\d+)\s*(?:\.|\s+)',s,re.I)
        if m: out.add('Section S'+m.group(1))
        for typ,pat in [('Figure',r'(?:Figure|Fig\.? )'),('Table',r'Table'),('Note',r'Note'),('Section',r'Section')]:
            mm=re.match(r'^'+pat+r'\s+(S\d+[a-z]?(?:\s*(?:,|and|&|to|[-–—])\s*(?:S?\d+[a-z]?|[a-z]))*)',s,re.I)
            if mm:
                for n in expand_items(mm.group(1)):
                    if not n.startswith('S'): n='S'+n
                    out.add(typ+' '+n.upper())
    return out

def ordered_numbers(text,kind):
    vals=[]
    for m in KIND_PATTERN.finditer(text):
        k=m.group('kind').lower().rstrip('.')
        if not k.startswith(kind): continue
        for label in expand_items(m.group('items')):
            if label.startswith('S'): continue
            n=int(re.match(r'\d+',label).group())
            if n not in vals: vals.append(n)
    return vals

def unique_order(text,kind):
    vals=ordered_numbers(text,kind)
    return {'type':kind+'_citation_order','severity':'WARN','first_citation_order':vals} if vals!=sorted(vals) else None

def abstract_section(paragraphs):
    start=None; inline=''
    for i,p in enumerate(paragraphs):
        s=p['text'].strip(); m=re.match(r'^Abstract\s*:\s*(.*)$',s,re.I)
        if m: start,inline=i,m.group(1).strip(); break
        if re.fullmatch(r'Abstract',s,re.I): start=i; break
    if start is None: return None,'',[]
    texts=[inline] if inline else []; end=len(paragraphs)
    for i in range(start+1,len(paragraphs)):
        p=paragraphs[i]; s=p['text'].strip()
        if not s: continue
        if p['level'] is not None or re.match(r'^(?:Keywords?\b|TOC\b|Graphical Abstract\b|Introduction\b|Main Text\b|Results\b)',s,re.I) or re.match(r'^\d+\.\s+[A-Z]',s): end=i; break
        texts.append(s)
    indexes=([start]+list(range(start+1,end))) if inline else list(range(start+1,end))
    return start,'\n'.join(texts),indexes

def reference_entries(paragraphs):
    refs=[]; inside=False; unmatched=0
    for p in paragraphs:
        s=p['text'].strip()
        if not s: continue
        if re.match(r'^(?:References|Bibliography)\s*:?$',s,re.I): inside=True; unmatched=0; continue
        if not inside: continue
        if re.match(r'^(?:Figures?|Figure Captions?|Tables?|Table Captions?|Table of Contents|TOC|Acknowledgements?|Acknowledgments?|Funding|Author Contributions|Competing Interests|Supporting Information|Appendix)\b',s,re.I) or re.match(r'^(?:Figure|Fig\.?|Table)\s+\d+\b',s,re.I): break
        numbered=re.match(r'^(?:\[\s*\d{1,3}\s*\]|\d{1,3}[.)])\s*(.+)$',s)
        looks=bool(numbered) or bool(DOI.search(s) and len(s)>=45) or bool(re.search(r'\b(?:19|20)\d{2}\s*,?\s*\d{1,4}\s*,\s*\d{1,7}\b',s) and len(s)>=24)
        if looks: refs.append(s); unmatched=0
        elif refs and (re.match(r'^(?:doi\s*:\s*)?10\.\d{4,9}/',s,re.I) or re.match(r'^(?:pp?\.?\s*)?\d{1,6}(?:[-–—]\d{1,6})?$',s,re.I)): refs[-1]+=' '+s; unmatched=0
        elif p.get('level') is not None or (unmatched:=unmatched+1)>=2: break
    return refs

def manuscript_report(main,si=None):
    paras=main['paragraphs']; text=main['plain']; abs_i,abst,abs_idx=abstract_section(paras)
    con_i=next((i for i,p in enumerate(paras) if re.match(r'^\s*(?:\d+\.\s*)?Conclusions?\s*$',p['text'],re.I)),None)
    conclusion='\n'.join(p['text'] for p in paras[con_i+1:] if p['text'].strip()) if con_i is not None else ''
    body='\n'.join(p['text'] for i,p in enumerate(paras) if i not in set(abs_idx) and (con_i is None or i<con_i))
    main_si={x for x in extract_labels(text) if x.split()[-1].startswith('S')}; actual=si_labels(si['plain']) if si else set()
    sec={x for x in main_si if x.startswith('Section ')}; objs=main_si-sec
    asec={x for x in actual if x.startswith('Section ')}; aobjs=actual-asec
    issues=[]
    for k in ('figure','table'):
        finding=unique_order(text,k)
        if finding: issues.append(finding)
    missing=sorted(objs-aobjs) if si else []; orphan=sorted(aobjs-objs) if si else []
    if missing: issues.append({'type':'missing_si_items','severity':'FAIL','items':missing})
    if orphan: issues.append({'type':'orphan_si_items','severity':'FAIL','items':orphan})
    if si and sec-asec: issues.append({'type':'missing_si_sections','severity':'INFO','items':sorted(sec-asec)})
    if si and asec-sec: issues.append({'type':'orphan_si_sections','severity':'INFO','items':sorted(asec-sec)})
    refs=reference_entries(paras); doi_map={}
    for i,r in enumerate(refs,1):
        for doi in DOI.findall(r): doi_map.setdefault(doi.rstrip('.,;:)').lower(),[]).append(i)
    dupdoi={k:v for k,v in doi_map.items() if len(v)>1}
    normalized=[re.sub(r'\W+',' ',r).lower().strip() for r in refs]
    duprefs=[k for k,n in Counter(normalized).items() if k and n>1]
    return {'statistics':{'main_word_count':len(WORD.findall(text)),'abstract_word_count':len(WORD.findall(abst)) if abs_i is not None else None,'abstract_detected':abs_i is not None,'figure_citation_order':ordered_numbers(text,'fig'),'table_citation_order':ordered_numbers(text,'table'),'reference_entry_count':len(refs),'table_count':len(main['tables'])},
        'areas':{'abstract':abst,'main_body':body,'conclusion':conclusion},'references':refs,'duplicate_dois':dupdoi,'duplicate_references':duprefs,
        'si_cross_references':{'main_text_references':sorted(main_si),'si_labeled_items':sorted(actual),'missing_in_si':missing,'orphan_in_si':orphan,'missing_sections_info':sorted(sec-asec) if si else [],'orphan_sections_info':sorted(asec-sec) if si else [],'si_supplied':si is not None},'issues':issues}