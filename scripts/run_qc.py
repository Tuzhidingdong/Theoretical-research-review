#!/usr/bin/env python3
"""Run all Hard-QC engines and write a deterministic submission-QC bundle."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
try:
    from scripts.docx_preflight import read_docx, render
    from scripts.format_qc import run_format_qc
    from scripts.figure_qc import run_figure_qc
    from scripts.consistency_qc import run_consistency_qc
except ImportError:  # direct execution from scripts/ or unusual import roots
    from docx_preflight import read_docx, render
    from format_qc import run_format_qc
    from figure_qc import run_figure_qc
    from consistency_qc import run_consistency_qc

ROOT=Path(__file__).resolve().parents[1]
def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--main',type=Path,required=True); ap.add_argument('--si',type=Path); ap.add_argument('--cover-letter',type=Path)
    ap.add_argument('--journal',choices=('generic','angew','jacs','pnas','nature','est'),default='generic')
    ap.add_argument('--min-dpi',type=int,default=300); ap.add_argument('--out-dir',type=Path,default=Path('hard_qc_output'))
    a=ap.parse_args(argv)
    if a.min_dpi<1: ap.error('--min-dpi must be >= 1')
    docs={'main':read_docx(a.main),'si':read_docx(a.si) if a.si else None,'cover_letter':read_docx(a.cover_letter) if a.cover_letter else None}
    out=a.out_dir; out.mkdir(parents=True,exist_ok=True)
    for key,doc in docs.items():
        if doc: (out/f'extracted_{key if key!="cover_letter" else "cover_letter"}.md').write_text(render(doc,key.replace('_',' ')),encoding='utf-8')
    profile_path=ROOT/'references'/'journal_profiles.json'
    fmt=run_format_qc(docs,profile_path,a.journal)
    fig_main=run_figure_qc(a.main,docs['main'],out/'figures',a.min_dpi,source='main',write_manifest=False)
    fig_si=run_figure_qc(a.si,docs['si'],out/'figures',a.min_dpi,source='si',write_manifest=False) if docs['si'] else {'figures':[],'issues':[]}
    fig={'figures':fig_main['figures']+fig_si['figures'],'issues':fig_main['issues']+fig_si['issues']}
    (out/'figures'/'figure_manifest.json').write_text(json.dumps({'minimum_dpi':a.min_dpi,'figures':fig['figures'],'issues':fig['issues']},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    con=run_consistency_qc(docs)
    (out/'consistency_ledger.json').write_text(json.dumps(con['consistency_ledger'],ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (out/'consistency_ledger.md').write_text(con['consistency_ledger_markdown'],encoding='utf-8')
    findings=fmt['issues']+fig['issues']+con['cross_references']['issues']
    summary={'schema_version':'hard-qc-1.1','journal':a.journal,'main':str(a.main),'si':str(a.si) if a.si else None,
        'cover_letter':str(a.cover_letter) if a.cover_letter else None,'minimum_dpi':a.min_dpi,
        'counts':{s:sum(1 for x in findings if x.get('severity')==s) for s in ('FAIL','WARN','INFO')},
        'findings':findings,'format_qc':fmt,'figure_qc':{'figure_count':len(fig['figures']),'main_figure_count':len(fig_main['figures']),'si_figure_count':len(fig_si['figures']),'manifest':'figures/figure_manifest.json'},
        'consistency_qc':{'ledger':'consistency_ledger.json','cross_references':con['cross_references']},
        'scope':'Submission hygiene, figure asset/layout checks, cross-reference and numeric consistency only. No scientific or novelty assessment.'}
    (out/'qc_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    lines=['# 投稿前硬质检清单（程序初稿）','',f'- Journal profile: `{a.journal}`',f"- FAIL / WARN / INFO: {summary['counts']['FAIL']} / {summary['counts']['WARN']} / {summary['counts']['INFO']}",'']
    if findings:
        for i,f in enumerate(findings,1):
            loc=f.get('document','')+' '+f.get('location','')+' '+f.get('image','')
            lines += [f"- [ ] **[{loc.strip() or '见 finding'}] [{f.get('severity','INFO')}]** `{f.get('type','issue')}` — {f.get('message','请按详情核验。')}  ",f"  - 具体改法：{f.get('suggested_fix','根据详情修正并复检；启发式项需先人工确认。')}" ]
    else: lines.append('- [x] 未发现本轮规则定义的确定性硬伤。')
    lines += ['','## 待人工核验','',f"- [ ] 逐张核查 `figures/` 图件（Main {len(fig_main['figures'])} 张 + SI {len(fig_si['figures'])} 张，共 {len(fig['figures'])} 张），每次一张图加对应图注。",f"- [ ] 按 `references/consistency_checklist.md` 二元核验 `consistency_ledger.md` 的 {len(con['consistency_ledger'])} 组跨区域候选。",'- [ ] 复核所有 WARN/INFO、目标期刊当期作者指南和参考文献格式。','- [ ] 最终逐条填写 `[位置]`、`[严重度]`、`[具体改法]`，并记录人工核验结论。','']
    (out/'qc_draft_report.md').write_text('\n'.join(lines),encoding='utf-8')
    print(json.dumps({'output_dir':str(out),'counts':summary['counts'],'figure_count':len(fig['figures']),'main_figure_count':len(fig_main['figures']),'si_figure_count':len(fig_si['figures']),'ledger_groups':len(con['consistency_ledger'])},ensure_ascii=False,indent=2))
    return 0
if __name__=='__main__':
    try: raise SystemExit(main())
    except (OSError,ValueError,KeyError) as exc:
        print(f'run_qc: error: {exc}',file=sys.stderr); raise SystemExit(2)