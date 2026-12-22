"""Embedded DOCX figure extraction and deterministic layout metadata checks."""
from __future__ import annotations
import json, struct, re, zipfile
from pathlib import Path, PurePosixPath
try:
    from .docx_preflight import W, A, WP
except ImportError:
    from docx_preflight import W, A, WP

EMU_PER_INCH=914400

def image_size(data,ext):
    e=ext.lower().lstrip('.')
    try:
        if e=='png' and data[:8]==b'\x89PNG\r\n\x1a\n': return struct.unpack('>II',data[16:24])
        if e=='gif' and data[:3] in (b'GIF',): return struct.unpack('<HH',data[6:10])
        if e=='bmp' and data[:2]==b'BM': return struct.unpack('<II',data[18:26])
        if e in ('tif','tiff'):
            endian='<' if data[:2]==b'II' else '>' if data[:2]==b'MM' else None
            if endian:
                off=struct.unpack(endian+'I',data[4:8])[0]; count=struct.unpack(endian+'H',data[off:off+2])[0]; vals={}
                for i in range(count):
                    ent=data[off+2+i*12:off+14+i*12]; tag,typ,n=struct.unpack(endian+'HHI',ent[:8])
                    if tag in (256,257): vals[tag]=struct.unpack(endian+'I',ent[8:12])[0] if typ==4 else struct.unpack(endian+'H',ent[8:10])[0]
                if 256 in vals and 257 in vals: return vals[256],vals[257]
        if e in ('jpg','jpeg') and data[:2]==b'\xff\xd8':
            i=2
            while i<len(data):
                if data[i]!=0xFF: i+=1; continue
                while i<len(data) and data[i]==0xFF: i+=1
                if i>=len(data): break
                marker=data[i]; i+=1
                if marker in (0xD8,0xD9) or 0xD0<=marker<=0xD7: continue
                if i+2>len(data): break
                length=struct.unpack('>H',data[i:i+2])[0]
                if marker in tuple(range(0xC0,0xC4))+tuple(range(0xC5,0xC8))+tuple(range(0xC9,0xCC))+tuple(range(0xCD,0xD0)):
                    if i+7<=len(data): h,w=struct.unpack('>HH',data[i+3:i+7]); return w,h
                i+=length
    except (IndexError,struct.error,ValueError): return None
    return None

def _safe_name(target):
    p=PurePosixPath(target.replace('\\','/'))
    clean=Path(*[x for x in p.parts if x not in ('..','.') and x!=''])
    return clean.name

def _caption(paras,index):
    # Captions are commonly the immediately preceding/following paragraph.
    for delta in (1,-1,2,-2):
        i=index+delta
        if 0<=i<len(paras):
            txt=paras[i]['text'].strip()
            if re.match(r'^(?:Figure|Fig\.?|Supplementary Figure)\s*\w+',txt,re.I):
                return {'paragraph':paras[i]['index'],'text':txt[:240]}
    return None

def run_figure_qc(docx_path,doc,out_dir,min_dpi=300,source='main',write_manifest=True):
    out=Path(out_dir); out.mkdir(parents=True,exist_ok=True); issues=[]; manifest=[]
    rels=doc['relationships']; media_map={}
    for p in doc['image_placements']:
        target=p.get('target')
        if target:
            full=target.replace('\\','/')
            if full.startswith('/'): internal=full.lstrip('/')
            elif full.startswith('word/'): internal=full
            else: internal='word/'+full
            media_map.setdefault(p['relationship_id'],internal)
    with zipfile.ZipFile(docx_path) as z:
        exported={}
        for rid,target in media_map.items():
            if target not in z.namelist(): continue
            data=z.read(target); ext=Path(target).suffix.lower().lstrip('.') or 'bin'
            name=f'{source}_fig_{len(exported)+1:02d}.{ext}'
            (out/name).write_bytes(data); exported[target]=name
        for idx,p in enumerate(doc['image_placements'],1):
            target=media_map.get(p['relationship_id']); fname=exported.get(target)
            if not target or not fname: continue
            data=z.read(target); ext=Path(target).suffix.lower().lstrip('.')
            dims=image_size(data,ext); pw,ph=dims if dims else (None,None)
            iw=p['cx']/EMU_PER_INCH if p.get('cx') else None; ih=p['cy']/EMU_PER_INCH if p.get('cy') else None
            dx=(pw/iw) if pw and iw else None; dy=(ph/ih) if ph and ih else None
            distortion=abs((pw/ph)-(iw/ih))/(pw/ph) if pw and ph and iw and ih else None
            par_index=p['paragraph_index']; caption=_caption(doc['paragraphs'],par_index-1)
            rec={'id':f'{source.upper()}-P{idx:03d}','source':source,'file':fname,'source_part':target,'format':ext,'pixel_width':pw,'pixel_height':ph,
                 'layout_width_in':round(iw,4) if iw else None,'layout_height_in':round(ih,4) if ih else None,
                 'effective_dpi_x':round(dx,1) if dx else None,'effective_dpi_y':round(dy,1) if dy else None,
                 'distortion_ratio':round(distortion,5) if distortion is not None else None,
                 'paragraph_index':par_index,'caption_candidate':caption}
            manifest.append(rec)
            if dims and iw and ih and (dx<min_dpi or dy<min_dpi): issues.append({'type':'low_effective_dpi','severity':'FAIL','image':fname,'dpi_x':rec['effective_dpi_x'],'dpi_y':rec['effective_dpi_y'],'minimum':min_dpi,'paragraph':par_index})
            elif not dims: issues.append({'type':'image_dimensions_unreadable','severity':'INFO','image':fname,'format':ext})
            if distortion is not None and distortion>0.02: issues.append({'type':'image_stretched','severity':'FAIL','image':fname,'distortion_ratio':rec['distortion_ratio'],'threshold':0.02,'paragraph':par_index})
            if iw and iw>7.2: issues.append({'type':'image_width_exceeds_common_two_column_area','severity':'WARN','image':fname,'width_in':round(iw,3),'threshold_in':7.2})
    for issue in issues:
        issue.setdefault('source',source)
    # Optional Pillow enhancement: edge background estimate only; never required.
    try:
        from PIL import Image
        for rec in manifest:
            path=out/rec['file']
            try:
                with Image.open(path) as im:
                    im=im.convert('RGB'); w,h=im.size
                    sample=[]
                    for x in range(0,w,max(1,w//100)): sample.extend([im.getpixel((x,0)),im.getpixel((x,h-1))])
                    for y in range(0,h,max(1,h//100)): sample.extend([im.getpixel((0,y)),im.getpixel((w-1,y))])
                    white=sum(1 for rgb in sample if min(rgb)>=248)/max(1,len(sample))
                    rec['edge_near_white_fraction']=round(white,3)
            except Exception: pass
    except ImportError: pass
    if write_manifest:
        (out/'figure_manifest.json').write_text(json.dumps({'minimum_dpi':min_dpi,'figures':manifest,'issues':issues},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return {'figures':manifest,'issues':issues}