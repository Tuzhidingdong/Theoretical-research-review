"""Document hygiene, journal profile, abbreviation, unit-style and reference checks."""
from __future__ import annotations
import json, re
from collections import defaultdict
from pathlib import Path
try:
    from .docx_preflight import WORD, DOI, abstract_section, reference_entries
except ImportError:
    from docx_preflight import WORD, DOI, abstract_section, reference_entries

DEFAULT_EXCLUDE={
    'ORCID','DOI','URL','PDF','DOCX','PNG','TIFF','JSON','CSV','GPU','CPU','RAM','MPI',
    'GB','MB','TB','NVIDIA','INTEL','AMD','ACS','RSC','WILEY','SI','TOC','OH',
    'ZN','CU','FE','NA','LI','PH','PKA','EV','UV','IR','NMR','XRD','XPS','SEM','TEM',
    'DFT','MD','RNA','DNA','ATP','AFM','BET','FWHM','FCC','BCC','HCP','ICP','EDS','EDX',
    'XAS','EXAFS','XANES','GC','HPLC','MS','GHZ','MHZ','THZ','K','PA','MPA','GPA',
    'MA','CM','MM','NM','MOL','WT','VOL','AT'
}
ROMAN_NUMERALS={'II','III','IV','VI','VII','VIII','IX','XI','XII'}
ABBR = re.compile(r'\b[A-Z][A-Z0-9]{1,7}(?:-[A-Z0-9]{1,7})?\b')
FULL_THEN_ABBR = re.compile(r'\b([A-Za-z][A-Za-z-]*(?:\s+[A-Za-z][A-Za-z-]*){0,7})\s*\(([A-Z][A-Z0-9]{1,7}(?:-[A-Z0-9]{1,7})?)\)')
ABBR_THEN_FULL = re.compile(r'\b([A-Z][A-Z0-9]{1,7}(?:-[A-Z0-9]{1,7})?)\s*\(([A-Za-z][A-Za-z-]*(?:\s+[A-Za-z][A-Za-z-]*){0,7})\)')
PLACEHOLDERS = re.compile(r'\b(?:TODO|TBD|XXX)\b|\[\s*(?:ref|cite)\s*\]|\?\?')


def _issue(kind,severity,message,**kw): return {'type':kind,'severity':severity,'message':message,**kw}

def _profile(path,journal):
    data=json.loads(Path(path).read_text(encoding='utf-8'))
    if journal not in data: raise ValueError(f'Unknown journal profile: {journal}')
    return data[journal]

def _abbreviation_scan_text(text):
    """Blank non-prose rows while preserving character offsets."""
    kept=[]
    for line in text.splitlines(keepends=True):
        upper_words=re.findall(r'(?<![A-Za-z])[A-Z][A-Z0-9]*(?![A-Za-z])',line)
        is_table=bool(re.match(r'^\s*\|.*\|\s*$',line))
        is_input_script=bool(re.search(r'&PRINT|FORCES\s+ON',line,re.I))
        is_all_caps_script=len(upper_words)>=3 and not re.search(r'[a-z]',line)
        kept.append((' '*len(line)) if is_table or is_input_script or is_all_caps_script else line)
    return ''.join(kept)


def _valid_full_term(full,abbreviation):
    words=re.findall(r'[A-Za-z]+',full)
    # Remove discourse lead-ins captured by the greedy phrase matcher.
    lead_ins={'later','the','a','an','this','these','those','using','termed','called','namely'}
    while words and words[0].lower() in lead_ins:
        words.pop(0)
    if not words or (len(words)<2 and len(words[0])<6):
        return False
    initials=''.join(part[0].upper() for word in words for part in word.split('-') if part)
    expected=re.sub(r'[^A-Z]','',abbreviation.upper())
    return bool(expected) and initials==expected


def _abbreviations(text,exclude=None):
    excluded={x.upper() for x in (set(DEFAULT_EXCLUDE)|set(exclude or []))}
    excluded|=ROMAN_NUMERALS
    scan=_abbreviation_scan_text(text)
    definitions=defaultdict(list); full_to_abbr=defaultdict(list)
    for m in FULL_THEN_ABBR.finditer(scan):
        full=' '.join(m.group(1).lower().split()); ab=m.group(2).upper()
        if not _valid_full_term(full,ab):
            continue
        definitions[ab].append({'full':full,'position':m.start(),'style':'full (ABBR)'})
        full_to_abbr[full].append(ab)
    for m in ABBR_THEN_FULL.finditer(scan):
        ab=m.group(1).upper(); full=' '.join(m.group(2).lower().split())
        if not _valid_full_term(full,ab):
            continue
        definitions[ab].append({'full':full,'position':m.start(),'style':'ABBR (full)'})
        full_to_abbr[full].append(ab)

    findings=[]; tokens=[]
    for m in ABBR.finditer(scan):
        ab=m.group().upper()
        if ab in excluded or re.search(r'\d',ab) or len(ab.replace('-', ''))>8:
            continue
        # Funding/project identifiers such as GYY-DTFZ are not scientific acronyms.
        if re.fullmatch(r'[A-Z]{2,4}-[A-Z]{3,6}',ab) and ab!='PSIS-LOO':
            continue
        tokens.append((ab,m.start()))
    seen=set()
    for ab,pos in tokens:
        if ab in seen: continue
        seen.add(ab)
        defs=definitions.get(ab,[])
        first=next((p for p in tokens if p[0]==ab),None)
        if not defs:
            findings.append({'type':'abbreviation_undefined','abbreviation':ab,'first_position':first[1] if first else pos})
        else:
            earliest=min(d['position'] for d in defs)
            if first and first[1]<earliest:
                findings.append({'type':'abbreviation_first_use_undefined','abbreviation':ab,'first_position':first[1],'first_definition_position':earliest})
        if len({d['full'] for d in defs})>1:
            findings.append({'type':'abbreviation_redefined_differently','abbreviation':ab,'definitions':defs})
        elif len(defs)>1:
            findings.append({'type':'abbreviation_repeated_definition','abbreviation':ab,'definitions':defs})
    for full,aliases in full_to_abbr.items():
        unique=list(dict.fromkeys(aliases))
        if len(unique)>1:
            findings.append({'type':'full_term_multiple_abbreviations','full_term':full,'abbreviations':unique})
    return findings


UNIT_FAMILIES={
 'current_density':['mA cm-2','mA/cm2','mA cm⁻²','A m-2','A/m2'],
 'molar_energy':['kJ mol-1','kJ/mol','kJ mol⁻¹'],
 'mass_fraction':['wt%','wt.%'],
}
def _unit_styles(text):
    findings=[]
    for family,variants in UNIT_FAMILIES.items():
        hits=[]
        for variant in variants:
            pattern=re.escape(variant).replace(r'\ ',r'\s+')
            matches=list(re.finditer(pattern,text,re.I))
            if matches: hits.append({'variant':variant,'count':len(matches),'position':matches[0].start()})
        if len(hits)>1: findings.append({'type':'mixed_equivalent_unit_styles','family':family,'variants':hits})
    if re.search(r'°\s*C\b',text) and re.search(r'(?<![A-Za-z])\d+(?:\.\d+)?\s*K\b',text):
        findings.append({'type':'mixed_temperature_scales','variants':['°C','K']})
    # Number-unit spacing consistency: collect clear numeric/unit adjacency patterns.
    patterns=[r'(?<!\w)\d+(?:\.\d+)?\s+(?:eV|meV|kJ/mol|K|°C|nm|μm|Å|ps|ns|mM|mol/L|mA/cm2|wt%)\b',
              r'(?<!\w)\d+(?:\.\d+)?(?:eV|meV|kJ/mol|K|°C|nm|μm|Å|ps|ns|mM|mol/L|mA/cm2|wt%)\b']
    counts=[sum(len(re.findall(p,text,re.I)) for p in [pat]) for pat in patterns]
    if all(counts): findings.append({'type':'inconsistent_number_unit_spacing','with_space':counts[0],'without_space':counts[1]})
    return findings

def _reference_checks(paragraphs,refs):
    findings=[]; nums=[]
    for line in refs:
        m=re.match(r'^\s*\[\s*(\d+)\s*\]',line)
        if m: nums.append(int(m.group(1)))
        if not re.search(r'\b(?:19|20)\d{2}[a-z]?\b',line): findings.append({'type':'reference_missing_year','entry':line[:180]})
        if len(line)<35: findings.append({'type':'reference_suspected_truncated','entry':line})
    if nums:
        expected=list(range(nums[0],nums[0]+len(nums)))
        if nums!=expected: findings.append({'type':'reference_numbering_gap_or_duplicate','numbers':nums,'expected_contiguous':expected})
    doi_map=defaultdict(list)
    for i,line in enumerate(refs,1):
        for doi in DOI.findall(line): doi_map[doi.rstrip('.,;:)').lower()].append(i)
    dup={k:v for k,v in doi_map.items() if len(v)>1}
    if dup: findings.append({'type':'duplicate_doi','items':dup})
    return findings

def _main_body_word_count(doc):
    paragraphs=doc['paragraphs']
    _,_,abstract_indexes=abstract_section(paragraphs)
    title_index=next((i for i,p in enumerate(paragraphs) if p['style'].lower() in ('title','subtitle')),None)
    chunks=[]
    for i,p in enumerate(paragraphs):
        value=p['text'].strip()
        if re.match(r'^(?:References|Bibliography)\s*:?$',value,re.I):
            break
        if i in set(abstract_indexes) or i==title_index or not value:
            continue
        chunks.append(value)
    return len(WORD.findall('\n'.join(chunks)))


def check_document(doc,role,profile,white_list=None):
    issues=[]; name=Path(doc['path']).name
    rev=sum(doc['revision_counts'].values())
    if rev: issues.append(_issue('tracked_changes','FAIL','Tracked insertions/deletions/moves remain in OOXML.',document=name,counts=doc['revision_counts']))
    if doc['comments']:
        issues.append(_issue('unresolved_comments','FAIL','Document contains a comments part.',document=name,count=len(doc['comments'])))
    if doc['highlight_count']:
        issues.append(_issue('highlighted_text','WARN','Highlighted text remains; verify intentional emphasis.',document=name,count=doc['highlight_count']))
    for p in doc['paragraphs']:
        if PLACEHOLDERS.search(p['text']): issues.append(_issue('placeholder_text','FAIL','Placeholder token remains.',document=name,location=f'P{p["index"]:03d}',text=p['text'][:180]))
    text=doc['plain']; abst_i,abst,_=abstract_section(doc['paragraphs'])
    stats={'word_count':len(WORD.findall(text)),'main_body_word_count':_main_body_word_count(doc),'abstract_word_count':len(WORD.findall(abst)) if abst_i is not None else None}
    if role=='main':
        if abst_i is None:
            issues.append(_issue('abstract_missing','FAIL','Abstract heading or Abstract: paragraph was not detected.',document=name))
        elif profile.get('abstract_max_words') and stats['abstract_word_count']>profile['abstract_max_words']:
            issues.append(_issue('abstract_word_limit','FAIL','Abstract exceeds configured profile maximum.',document=name,actual=stats['abstract_word_count'],maximum=profile['abstract_max_words']))
        if profile.get('main_body_max_words') and stats['main_body_word_count']>profile['main_body_max_words']:
            issues.append(_issue('main_word_limit','WARN','Whole-document word count exceeds configured screening limit; confirm journal counting convention.',document=name,actual=stats['main_body_word_count'],maximum=profile['main_body_max_words']))
        flat='\n'.join(p['text'] for p in doc['paragraphs'])
        if profile.get('keywords_required') and not re.search(r'^\s*(?:Keywords?|Key words?)\s*[:：]',flat,re.M|re.I):
            issues.append(_issue('keywords_missing','FAIL','Journal profile requires a Keywords heading.',document=name))
        if profile.get('toc_required') and not re.search(r'^\s*(?:TOC|Table of Contents|Graphical Abstract)\b',flat,re.M|re.I):
            issues.append(_issue('toc_missing','FAIL','Journal profile requires TOC/graphical abstract content.',document=name))
        if profile.get('keywords_recommended') and not re.search(r'^\s*(?:Keywords?|Key words?)\s*[:：]',flat,re.M|re.I):
            issues.append(_issue('keywords_missing','WARN','No Keywords heading detected.',document=name))
    abbreviations=_abbreviations(text,white_list)
    for f in abbreviations:
        f.update({'severity':'WARN','document':name})
        issues.append(f)
    for f in _unit_styles(text): f.update({'severity':'WARN','document':name}); issues.append(f)
    refs=_reference_checks(doc['paragraphs'],reference_entries(doc['paragraphs'])) if role=='main' else []
    for f in refs: f.update({'severity':'WARN','document':name}); issues.append(f)
    return {'document':name,'role':role,'statistics':stats,'issues':issues}


def run_format_qc(docs,profile_path,journal):
    profile=_profile(profile_path,journal); results=[]; all_issues=[]
    for role,doc in docs.items():
        if doc is None: continue
        result=check_document(doc,role,profile)
        results.append(result); all_issues.extend(result['issues'])
    return {'journal':journal,'profile':profile,'documents':results,'issues':all_issues}