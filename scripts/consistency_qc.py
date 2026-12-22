"""Cross-reference checks and cross-region numeric/parameter consistency ledger."""
from __future__ import annotations
import json, re
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path
try:
    from .docx_preflight import WORD, extract_labels, expand_items, abstract_section, KIND_PATTERN
except ImportError:
    from docx_preflight import WORD, extract_labels, expand_items, abstract_section, KIND_PATTERN

UNITS=[r'mA\s*cm\s*(?:\^?\s*-?2|⁻²)',r'mA\s*/\s*cm\s*(?:\^?\s*2|²)',r'A\s*m\s*(?:\^?\s*-?2|⁻²)',r'kJ\s*mol\s*(?:\^?\s*-?1|⁻¹)',r'kJ\s*/\s*mol',r'mol\s*m\s*(?:\^?\s*-?3|⁻³)',r'mol\s*/\s*m\s*(?:\^?\s*3|³)',r'eV',r'Ry',r'K',r'°\s*C',r'ps',r'ns',r'μm',r'um',r'nm',r'Å',r'mM',r'μM',r'M',r'wt\.?%',r'at\.?%',r'vol\.?%',r'%',r'h',r'min',r's',r'×']
UNIT_RE='|'.join('(?:'+u+')' for u in UNITS)
VALUE_RE=re.compile(r'(?<![\w.])(?P<value>[-+]?\d+(?:\.\d+)?(?:\s*[×x]\s*10\s*(?:\^?\s*[-+]?\d+|[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻]+))?)\s*(?P<unit>'+UNIT_RE+r')(?![A-Za-z])',re.I)
N_RE=re.compile(r'\bn\s*=\s*(\d+)\b',re.I)
KEYWORDS=('activation barrier','barrier','adsorption energy','formation energy','energy','cutoff','temperature','potential','voltage','current density','concentration','pH','time','lifetime','distance','lattice','capacity','efficiency','yield','loading','thickness','rate','pressure','sample size','force','overpotential','band gap','gap','diffusion','conductivity','selectivity')

def _canonical(unit):
    u=re.sub(r'\s+','',unit).lower().replace('−','-').replace('²','2').replace('⁻','-').replace('¹','1').replace('³','3')
    maps={'kjmol-1':'kj/mol','kj/mol':'kj/mol','macm-2':'ma/cm2','ma/cm2':'ma/cm2','am-2':'a/m2','molm-3':'mol/m3','mol/m3':'mol/m3','um':'μm','°c':'°c','wt.%':'wt%','at.%':'at%','vol.%':'vol%'}
    return maps.get(u,u)

def _num(s):
    s=re.sub(r'\s*([×x])\s*10\s*(?:\^\s*)?([⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻]+|[-+]?\d+)',lambda m: 'e'+m.group(2).translate(str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻','0123456789+-')),s)
    try: return format(Decimal(s.strip()).normalize(),'f')
    except InvalidOperation: return s.strip()

def _region_text(doc,role):
    paras=doc['paragraphs']; plain=doc['plain']
    if role=='si': return {'SI':plain,'Tables': '\n'.join(c for t in doc['tables'] for row in t for c in row)}
    if role=='cover_letter': return {'Cover_Letter':plain}
    abs_i,abst,abs_idx=abstract_section(paras)
    title=next((p['text'] for p in paras if p['text'].strip()),'')
    con_i=next((i for i,p in enumerate(paras) if re.match(r'^\s*(?:\d+\.\s*)?Conclusions?\s*$',p['text'],re.I)),None)
    title_i=next((i for i,p in enumerate(paras) if p['text']==title),-1)
    excluded=set(abs_idx)|{title_i}
    body='\n'.join(p['text'] for i,p in enumerate(paras) if i not in excluded and (con_i is None or i<con_i))
    conclusion='\n'.join(p['text'] for p in paras[(con_i+1 if con_i is not None else len(paras)):] if p['text'].strip())
    tables='\n'.join(c for t in doc['tables'] for row in t for c in row)
    return {'Title':title,'Abstract':abst,'Main_Body':body,'Tables':tables,'Conclusion':conclusion}

def _observations(text,region,docname):
    rows=[]
    for m in VALUE_RE.finditer(text):
        left=text[max(0,m.start()-90):m.start()].lower()
        keyword=next((k for k in KEYWORDS if k in left), 'unspecified')
        unit=_canonical(m.group('unit'))
        rows.append({'region':region,'document':docname,'value':_num(m.group('value')),'unit':unit,'raw_unit':m.group('unit'),
                     'keyword':keyword,'context':text[max(0,m.start()-70):min(len(text),m.end()+35)].replace('\n',' ')})
    for m in N_RE.finditer(text):
        left=text[max(0,m.start()-80):m.start()].lower(); keyword=next((k for k in KEYWORDS if k in left),'sample size')
        rows.append({'region':region,'document':docname,'value':m.group(1),'unit':'n','raw_unit':'n','keyword':keyword,'context':text[max(0,m.start()-60):m.end()+30].replace('\n',' ')})
    return rows

def _crossrefs(main,si):
    issues=[]; mainparas=main['paragraphs']; bodytext='\n'.join(p['text'] for p in mainparas)
    caption=re.compile(r'^\s*(?:Figure|Fig\.?|Table)\s+([S]?\d+[a-z]?)\s*[.:]\s+',re.I)
    citation_text='\n'.join(p['text'] for p in mainparas if not caption.match(p['text']))
    refs=extract_labels(citation_text)
    captions=set()
    for p in mainparas:
        m=caption.match(p['text'])
        if m:
            kind='Table' if p['text'].lower().startswith('table') else 'Figure'
            captions.add(kind+' '+m.group(1).upper())
    missing=sorted(x for x in refs if x.startswith(('Figure ','Table ')) and x not in captions)
    orphan=sorted(x for x in captions if x not in refs)
    if missing: issues.append({'type':'missing_figure_table_targets','severity':'FAIL','items':missing})
    if orphan: issues.append({'type':'orphan_figure_table_captions','severity':'FAIL','items':orphan})
    for kind in ('fig','table'):
        ordered=[]
        for p in mainparas:
            if caption.match(p['text']): continue
            for m in KIND_PATTERN.finditer(p['text']):
                k=m.group('kind').lower().rstrip('.')
                if k.startswith(kind):
                    for n in expand_items(m.group('items')):
                        if not n.startswith('S'):
                            try:
                                v=int(re.match(r'\d+',n).group())
                                if v not in ordered: ordered.append(v)
                            except Exception: pass
        if ordered!=sorted(ordered): issues.append({'type':kind+'_first_citation_order','severity':'WARN','first_citation_order':ordered})
    si_refs={x for x in refs if x.split()[-1].startswith('S')}
    actual=set()
    if si:
        # SI captions/numbered sections are extracted from paragraphs, including bare S1. headings.
        for p in si['paragraphs']:
            s=p['text'].strip()
            m=re.match(r'^S(\d+)\s*\.',s,re.I)
            if m: actual.add('Section S'+m.group(1))
            m=re.match(r'^(Figure|Fig\.?|Table|Note|Section)\s+(S?\d+[a-z]?)\b',s,re.I)
            if m:
                typ='Figure' if m.group(1).lower().startswith('fig') else m.group(1).capitalize()
                num=m.group(2).upper()
                if not num.startswith('S'): num='S'+num
                actual.add(typ+' '+num)
        missing_si=sorted(si_refs-actual); orphan_si=sorted(actual-si_refs)
        # Structural Section orphans are informational; Figure/Table/Note are hard failures.
        hard_missing=[x for x in missing_si if not x.startswith('Section ')]
        hard_orphan=[x for x in orphan_si if not x.startswith('Section ')]
        if hard_missing: issues.append({'type':'missing_si_items','severity':'FAIL','items':hard_missing})
        if hard_orphan: issues.append({'type':'orphan_si_items','severity':'FAIL','items':hard_orphan})
        sec=[x for x in missing_si+orphan_si if x.startswith('Section ')]
        if sec: issues.append({'type':'si_section_orphans','severity':'INFO','items':sorted(sec)})
    elif si_refs:
        missing_si=sorted(x for x in si_refs if not x.startswith('Section '))
        if missing_si: issues.append({'type':'si_references_without_si_document','severity':'FAIL','items':missing_si})
    return {'main_citations':sorted(refs),'main_captions':sorted(captions),'si_references':sorted(si_refs),'si_labels':sorted(actual),'issues':issues}

def run_consistency_qc(docs):
    main=docs['main']; si=docs.get('si'); cl=docs.get('cover_letter')
    cross=_crossrefs(main,si)
    obs=[]
    for role,doc in docs.items():
        if doc is None: continue
        for region,text in _region_text(doc,role).items():
            obs.extend(_observations(text,region,Path(doc['path']).name))
    groups=defaultdict(list)
    for row in obs: groups[(row['keyword'],row['unit'])].append(row)
    ledger=[]
    for (keyword,unit),rows in sorted(groups.items()):
        regions=sorted(set(r['region'] for r in rows))
        if len(regions)<2: continue
        vals_by_region={}
        for r in rows: vals_by_region.setdefault(r['region'],set()).add(r['value'])
        union=set().union(*vals_by_region.values())
        # Only raise candidate conflict if the same contextual key differs across regions.
        conflict=len(union)>1
        ledger.append({'group_id':f'G{len(ledger)+1:03d}','keyword':keyword,'unit':unit,'regions':regions,
            'values_by_region':{k:sorted(v) for k,v in vals_by_region.items()},'potential_conflict':conflict,'observations':rows[:30]})
    markdown=['# Consistency ledger','','> These are heuristic candidates, not proven errors. Confirm identity, conditions, units, and rounding.','']
    for g in ledger:
        markdown += [f"## {g['group_id']} — {g['keyword']} ({g['unit']})",'',f"- Regions: {', '.join(g['regions'])}",f"- Potential conflict: **{'YES — verify' if g['potential_conflict'] else 'no'}**"]
        for region,vals in g['values_by_region'].items(): markdown.append(f"- {region}: {', '.join(vals)}")
        for o in g['observations'][:8]: markdown.append(f"  - `{o['document']}` / {o['region']}: {o['context']}")
        markdown.append('')
    return {'cross_references':cross,'consistency_ledger':ledger,'consistency_ledger_markdown':'\n'.join(markdown)}