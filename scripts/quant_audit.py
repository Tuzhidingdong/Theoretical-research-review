#!/usr/bin/env python3
"""Independent, standard-library-only quantitative and physical-scale audit tools."""
import argparse
import json
import math
import re
import statistics
from pathlib import Path

K_B_EV_K = 8.617333262145e-5
K_B_J_K = 1.380649e-23
H_EV_S = 4.135667696e-15
F_C_MOL = 96485.33212
EV_TO_KJ_MOL = 96.48533212331002

class QuantAuditError(ValueError):
    pass

NUM_RE = re.compile(r"^\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)")
SEP_RE = re.compile(r"^\s*:?-{3,}:?\s*$")
PID_RE = re.compile(r"\[(P\d{3,})\]")

def _num(value, name, positive=False):
    try: x = float(value)
    except (TypeError, ValueError): raise QuantAuditError("%s must be numeric" % name)
    if not math.isfinite(x) or (positive and x <= 0):
        raise QuantAuditError("%s must be finite%s" % (name, " and positive" if positive else ""))
    return x

def _exp(x):
    if x > 709: return None, "overflow"
    if x < -745: return 0.0, "underflow"
    return math.exp(x), "ok"

def boltzmann(delta_e, delta_e_unit="eV", temperature_k=298.15):
    de = _num(delta_e, "delta_e"); t = _num(temperature_k, "temperature_k", True)
    unit = str(delta_e_unit).lower().replace(" ", "")
    if unit == "ev": ev = de
    elif unit in ("kj/mol", "kjmol-1", "kjmol^-1"): ev = de / EV_TO_KJ_MOL
    else: raise QuantAuditError("delta_e_unit must be eV or kJ/mol")
    kbt = K_B_EV_K * t; ratio = ev / kbt; factor, status = _exp(-ratio)
    return {"input":{"delta_e":delta_e,"delta_e_unit":delta_e_unit,"temperature_k":temperature_k},
      "formula":"x = DeltaE/(k_B*T); ratio = exp(-x)","units":{"DeltaE":"eV or kJ/mol","k_B":"eV K^-1","T":"K","ratio":"dimensionless"},
      "result":{"delta_e_eV":ev,"kBT_eV":kbt,"delta_e_over_kBT":ratio,"boltzmann_factor":factor,"factor_status":status},
      "interpretation":"Positive DeltaE suppresses the higher-energy state by the reported ratio; negative DeltaE reverses it."}

def md_barrier_ceiling(time_ps, temperature_k=298.15):
    tps=_num(time_ps,"time_ps",True); temp=_num(temperature_k,"temperature_k",True)
    time_s=tps*1e-12; kbt=K_B_EV_K*temp; arg=kbt*time_s/H_EV_S
    if arg<=0: raise QuantAuditError("kBT*time/h must be positive")
    barrier=kbt*math.log(arg)
    return {"input":{"time_ps":time_ps,"temperature_k":temperature_k},"formula":"DeltaG‡_max = k_B*T*ln(k_B*T*t/h)",
      "units":{"time_ps":"ps","temperature_k":"K","barrier":"eV and kJ mol^-1"},
      "result":{"time_s":time_s,"kBT_eV":kbt,"kBT_times_t_over_h":arg,"barrier_ceiling_eV":barrier,"barrier_ceiling_kJ_mol":barrier*EV_TO_KJ_MOL},
      "interpretation":"TST order-of-magnitude sampling ceiling, not a guarantee that an event occurs."}

def henderson_hasselbalch(ph, pka_list, neutral_state_index=None, species_type="acid"):
    p=_num(ph,"ph");
    if not isinstance(pka_list,(list,tuple)) or not pka_list: raise QuantAuditError("pka_list must be a non-empty list")
    pk=[_num(x,"pKa") for x in pka_list]
    if pk!=sorted(pk): raise QuantAuditError("pka_list must be in nondecreasing order")
    st=str(species_type).lower()
    if st not in ("acid","ampholyte"): raise QuantAuditError("species_type must be acid or ampholyte")
    if st=="ampholyte" and len(pk)<2: raise QuantAuditError("ampholyte requires at least two pKa values")
    logs=[0.0]; cum=0.0
    for i,k in enumerate(pk,1):
        cum+=k; logs.append(i*p-cum)
    m=max(logs); weights=[10.0**(x-m) for x in logs]; total=sum(weights); frac=[w/total for w in weights]
    if neutral_state_index is None: ni=1 if st=="ampholyte" else 0; assumption="zwitterion_default" if st=="ampholyte" else "fully_protonated_default"
    else:
        if isinstance(neutral_state_index,bool) or not isinstance(neutral_state_index,int) or not 0<=neutral_state_index<len(frac): raise QuantAuditError("neutral_state_index out of range")
        ni=neutral_state_index; assumption="user_supplied"
    states=[]
    for i,f in enumerate(frac):
        label=("cation","zwitterion","anion")[i] if st=="ampholyte" and len(pk)==2 else "state_%d"%i
        states.append({"deprotonations":i,"label":label,"mole_fraction":f,"percent":100*f})
    ai=len(frac)-1
    return {"input":{"ph":ph,"pka_list":list(pka_list),"neutral_state_index":neutral_state_index,"species_type":species_type},
      "formula":"alpha_i proportional to 10^(i*pH - sum(pKa_1..pKa_i)); normalize all states",
      "units":{"pH":"dimensionless","pKa":"dimensionless","mole_fraction":"mol mol^-1","percent":"%"},
      "result":{"states":states,"neutral_state_index_used":ni,"neutral_state_assumption":assumption,"neutral_state_fraction":frac[ni],"fully_deprotonated_fraction":frac[ai],"neutral_to_fully_deprotonated_ratio":frac[ni]/frac[ai] if frac[ai]>0 else None,"fraction_sum":sum(frac)},
      "interpretation":"Fractions follow sequential deprotonation. For a two-pKa ampholyte the middle state is treated as zwitterionic; specify neutral_state_index for other chemistry."}

def transport_timescale(D_m2_s, L_m=None, t_s=None, j_A_m2=None, c_mol_m3=None, z=1):
    d=_num(D_m2_s,"D_m2_s",True); L=_num(L_m,"L_m",True) if L_m is not None else None; t=_num(t_s,"t_s",True) if t_s is not None else None
    if L is None and t is None: raise QuantAuditError("provide L_m or t_s")
    tau=L*L/(2*d) if L is not None else None; length=math.sqrt(2*d*t) if t is not None else None
    current=abs(_num(j_A_m2,"j_A_m2")) if j_A_m2 is not None else None; jlim=None; ratio=None; exceeds=None; note=None
    if c_mol_m3 is not None:
        c=_num(c_mol_m3,"c_mol_m3")
        if L is None: note="L_m is required for j_lim = z*F*D*c/L"
        else:
            zz=_num(z,"z",True); jlim=zz*F_C_MOL*d*c/L
            if current is not None and jlim>0: ratio=current/jlim; exceeds=current>jlim
            elif current is not None: note="j_lim is zero; j/j_lim is undefined"
    elif current is not None: note="c_mol_m3 is required for j_lim and j/j_lim"
    return {"input":{"D_m2_s":D_m2_s,"L_m":L_m,"t_s":t_s,"j_A_m2":j_A_m2,"c_mol_m3":c_mol_m3,"z":z},
      "formula":"tau_D = L^2/(2D); diffusion_length = sqrt(2Dt); j_lim = z*F*D*c/L",
      "units":{"D_m2_s":"m^2 s^-1","L_m":"m","t_s":"s","tau_D":"s","diffusion_length":"m","j_A_m2":"A m^-2","c_mol_m3":"mol m^-3","j_lim":"A m^-2","F":"C mol^-1"},
      "result":{"tau_D_s":tau,"diffusion_length_m":length,"j_lim_A_m2":jlim,"current_density_abs_A_m2":current,"j_over_j_lim":ratio,"current_exceeds_diffusion_limit":exceeds,"j_lim_not_computed_reason":note},
      "interpretation":"Optional inputs are not silently inferred; missing quantities are identified in the result."}

def dof_overfit_check(n_samples,n_params,n_holdout=0,n_negative=0):
    vals={"n_samples":n_samples,"n_params":n_params,"n_holdout":n_holdout,"n_negative":n_negative}
    for k,v in vals.items():
        if isinstance(v,bool) or not isinstance(v,int) or v<0: raise QuantAuditError("%s must be a non-negative integer"%k)
    if n_samples<=0: raise QuantAuditError("n_samples must be positive")
    dof=n_samples-n_params; reasons=[]
    if dof<=0: reasons.append("non-positive residual degrees of freedom")
    if n_holdout==0: reasons.append("no independent holdout validation samples")
    if n_negative==0: reasons.append("no negative/control cases")
    if reasons: risk="HIGH_CIRCULARITY_RISK"
    else:
        floor=max(5,math.ceil(.2*n_samples))
        if n_holdout<floor or n_negative<5 or dof<max(3,n_params):
            risk="MODERATE"
            if n_holdout<floor: reasons.append("holdout below max(5, 20% of samples)")
            if n_negative<5: reasons.append("fewer than five negative/control cases")
            if dof<max(3,n_params): reasons.append("limited residual degrees of freedom")
        else: risk="LOW"; reasons.append("holdout, negative controls and residual degrees of freedom meet heuristic floors")
    return {"input":vals,"formula":"dof = n_samples - n_params","units":{"counts":"count","dof":"count"},"result":{"dof":dof,"risk_level":risk,"risk_reasons":reasons,"heuristic_thresholds":{"holdout_minimum":"max(5, ceil(0.20*n_samples))","negative_minimum":5,"dof_minimum":"max(3, n_params)"}},"interpretation":"Screening heuristic, not a formal statistical proof of model validity."}

CALCULATORS={"boltzmann":boltzmann,"md_barrier_ceiling":md_barrier_ceiling,"henderson_hasselbalch":henderson_hasselbalch,"transport_timescale":transport_timescale,"dof_overfit_check":dof_overfit_check}
ALIASES={"temperature": "temperature_k","unit":"delta_e_unit","diffusion_coefficient_m2_s":"D_m2_s","length_m":"L_m","time_s":"t_s","current_density_A_m2":"j_A_m2","concentration_mol_m3":"c_mol_m3","charge_number":"z"}

def run_checks_spec(spec):
    checks=spec.get("checks") if isinstance(spec,dict) and "checks" in spec else (spec if isinstance(spec,list) else [spec])
    if not isinstance(checks,list): raise QuantAuditError("checks must be a list")
    results=[]
    for check in checks:
        if not isinstance(check,dict): raise QuantAuditError("each check must be an object")
        kind=check.get("type",check.get("check"))
        if kind not in CALCULATORS: raise QuantAuditError("unknown check type: %s"%kind)
        params={ALIASES.get(k,k):v for k,v in check.items() if k not in ("type","check","id")}
        result=CALCULATORS[kind](**params); result["effective_input"]=result["input"]; result["input"]=dict(check)
        results.append({"id":check.get("id"),"type":kind,**result})
    return {"schema_version":"1.0.0","constants":{"k_B_eV_K":K_B_EV_K,"k_B_J_K":K_B_J_K,"h_eV_s":H_EV_S,"F_C_mol":F_C_MOL,"eV_to_kJ_mol":EV_TO_KJ_MOL},"check_count":len(results),"checks":results}

NUMBER_RE=re.compile(r"^\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)(.*)$")
def parse_numeric_cell(cell):
    original=str(cell); text=original.strip().replace("−","-").replace("–","-").replace("±","+/-")
    parts=re.split(r"\s*(?:\+/-|\+-)\s*",text,maxsplit=1)
    centre=parts[0]
    centre=re.sub(r"\s*[×·]\s*10\^([+-]?\d+)",r"e\1",centre)
    centre=re.sub(r"\s*[×·]\s*10\s*\^?\s*([+-]?\d+)",r"e\1",centre)
    centre=re.sub(r"^\$|\$$|^[\x60*_]+|[\x60*_]+$","",centre).strip()
    m=NUMBER_RE.match(centre)
    if not m: return None
    try: value=float(m.group(1))
    except ValueError: return None
    if not math.isfinite(value): return None
    suffix=m.group(2).strip().strip(",;: ")
    if not suffix and len(parts)>1:
        uncertainty=NUMBER_RE.match(parts[1].strip())
        if uncertainty: suffix=uncertainty.group(2).strip().strip(",;: ")
    return {"value":value,"unit":suffix,"original":original}

def _split_row(line):
    s=line.strip().strip("|")
    return [x.strip().replace("\\|","|") for x in re.split(r"(?<!\\)\|",s)]

def _is_sep(line):
    cells=_split_row(line)
    return bool(cells) and all(SEP_RE.match(c.replace(":","")) for c in cells)

def parse_markdown_tables(markdown_text,source_file="unknown.md"):
    lines=markdown_text.splitlines(); tables=[]; context=None; paragraph=[]; i=0
    def flush():
        nonlocal context,paragraph
        text=" ".join(x.strip() for x in paragraph if x.strip()).strip()
        if text:
            ids=PID_RE.findall(text); inherited=context.get("paragraph_id") if context else None
            context={"type":"paragraph","text":text,"paragraph_id":ids[-1] if ids else inherited}
        paragraph=[]
    while i<len(lines):
        line=lines[i]
        hm=re.match(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$",line)
        if hm:
            flush(); ids=PID_RE.findall(hm.group(2)); context={"type":"heading","text":hm.group(2).strip(),"paragraph_id":ids[-1] if ids else None}; i+=1; continue
        if "|" in line and i+1<len(lines) and _is_sep(lines[i+1]):
            flush(); headers=_split_row(line); i+=2; rows=[]
            while i<len(lines) and "|" in lines[i] and lines[i].strip():
                row=_split_row(lines[i])
                if len(row)==len(headers): rows.append(row)
                i+=1
            nums=[]
            for ci,name in enumerate(headers):
                parsed=[parse_numeric_cell(r[ci]) for r in rows]; vals=[p["value"] for p in parsed if p]
                if not vals: continue
                unique=sorted(set(vals)); gaps=[unique[j+1]-unique[j] for j in range(len(unique)-1)]
                units=sorted(set(p["unit"] for p in parsed if p and p["unit"]))
                if not units:
                    unit_match=re.search(r"\(([^()]*(?:eV|kJ\s*/\s*mol|\b[hHs]\b)[^()]*)\)",name,re.I)
                    if unit_match: units=[unit_match.group(1).strip()]
                nums.append({"column_index":ci,"column_name":name,"unit_suffixes":units,"unit":", ".join(units) or "not specified","values":vals,"original_cells":[r[ci] for r in rows],"n":len(vals),"min":min(vals),"max":max(vals),"mean":statistics.mean(vals),"median":statistics.median(vals),"stdev":statistics.stdev(vals) if len(vals)>1 else None,"adjacent_gaps":gaps,"min_gap":min(gaps) if gaps else None,"dft_error_scale_note":bool(units and any(u.lower()=="ev" for u in units) and gaps and min(gaps)<=.3)})
            tables.append({"table_id":"%s#table-%03d"%(source_file,len(tables)+1),"file":source_file,"preceding_context":context,"paragraph_id":context.get("paragraph_id") if context else None,"columns":headers,"n":len(rows),"small_n_warning":len(rows)<=5,"rows":rows,"numeric_columns":nums})
            continue
        if not line.strip() or line.lstrip().startswith(("<!--","-->","\x60\x60\x60")): flush()
        elif line.lstrip().startswith(">") or line.lstrip().startswith("-") or line.lstrip().startswith("*"): flush(); paragraph.append(line.strip())
        else: paragraph.append(line)
        i+=1
    flush(); return tables

def scan_preflight_dir(preflight_dir):
    d=Path(preflight_dir)
    if not d.is_dir(): raise QuantAuditError("preflight directory does not exist: %s"%d)
    tables=[]; documents=[]; missing=[]
    for name in ("extracted_main.md","extracted_si.md"):
        p=d/name
        if not p.is_file(): missing.append(name); continue
        found=parse_markdown_tables(p.read_text(encoding="utf-8-sig"),name); documents.append({"file":name,"table_count":len(found)}); tables.extend(found)
    return {"schema_version":"1.0.0","preflight_dir":str(d),"documents":documents,"missing_files":missing,"table_count":len(tables),"tables":tables}

def tables_to_markdown(report):
    out=["# Quantitative table audit","", "Tables found: **%d**"%report["table_count"],""]
    for t in report["tables"]:
        c=t.get("preceding_context")
        out += ["## %s"%t["table_id"],"", "- File: \x60%s\x60"%t["file"], "- Rows: \x60n=%d\x60"%t["n"],"- Small-sample warning: **%s**"%("YES" if t["small_n_warning"] else "no")]
        if c: out.append("- Preceding %s: %s"%(c["type"],c["text"]))
        if t["paragraph_id"]: out.append("- Paragraph ID: \x60%s\x60"%t["paragraph_id"])
        out += ["- Columns: "+", ".join("\x60%s\x60"%x for x in t["columns"]),""]
        for n in t["numeric_columns"]:
            out += ["### %s"%n["column_name"],"", "| n | min | max | mean | median | stdev | min_gap | unit |","|---:|---:|---:|---:|---:|---:|---:|---|","| %d | %s | %s | %s | %s | %s | %s | %s |"%(n["n"],n["min"],n["max"],n["mean"],n["median"],n["stdev"],n["min_gap"],n["unit"]),"", "Adjacent gaps (unique sorted values): \x60%s\x60"%json.dumps(n["adjacent_gaps"])]
            if n["dft_error_scale_note"]: out.append("DFT scale flag: min gap is ≤0.3 eV; compare against the commonly discussed 0.1–0.3 eV error scale.")
            out.append("")
    return "\n".join(out)

def checks_to_markdown(report):
    out=["# Quantitative physical/chemical checks","","Checks executed: **%d**"%report["check_count"],""]
    for c in report["checks"]:
        out += ["## %s (\x60%s\x60)"%(c.get("id") or c["type"],c["type"]),"", "**Original input**","\x60\x60\x60json",json.dumps(c["input"],ensure_ascii=False,indent=2),"\x60\x60\x60","", "**Formula:** \x60%s\x60"%c["formula"],"", "**Units**","\x60\x60\x60json",json.dumps(c["units"],ensure_ascii=False,indent=2),"\x60\x60\x60","", "**Results**","\x60\x60\x60json",json.dumps(c["result"],ensure_ascii=False,indent=2),"\x60\x60\x60","",c["interpretation"],""]
    return "\n".join(out)

def _write_json(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")

def _cli_calc(args):
    if args.checks_json:
        return run_checks_spec(json.loads(Path(args.checks_json).read_text(encoding="utf-8-sig")))
    if not args.type: raise QuantAuditError("calc requires --checks-json or --type")
    c={"type":args.type}
    for k in ("delta_e","delta_e_unit","temperature_k","time_ps","ph","neutral_state_index","species_type","D_m2_s","L_m","t_s","j_A_m2","c_mol_m3","z","n_samples","n_params","n_holdout","n_negative"):
        v=getattr(args,k,None)
        if v is not None: c[k]=v
    if args.pka_list: c["pka_list"]=[float(x) for x in args.pka_list.split(",")]
    return run_checks_spec(c)

def build_parser():
    p=argparse.ArgumentParser(description="Independent numerical/physical audit engine"); sub=p.add_subparsers(dest="mode",required=True)
    s=sub.add_parser("scan"); s.add_argument("--preflight-dir",required=True); s.add_argument("--out-dir")
    c=sub.add_parser("calc"); c.add_argument("--checks-json"); c.add_argument("--out-dir"); c.add_argument("--type",choices=sorted(CALCULATORS))
    for opt,typ in (("delta-e",float),("temperature-k",float),("time-ps",float),("ph",float),("D-m2-s",float),("L-m",float),("t-s",float),("j-A-m2",float),("c-mol-m3",float),("z",float),("n-samples",int),("n-params",int),("n-holdout",int),("n-negative",int),("neutral-state-index",int)):
        c.add_argument("--"+opt,dest=opt.replace("-","_"),type=typ)
    c.add_argument("--delta-e-unit"); c.add_argument("--pka-list",help="comma-separated pKa values"); c.add_argument("--species-type",choices=("acid","ampholyte"))
    r=sub.add_parser("run"); r.add_argument("--preflight-dir",required=True); r.add_argument("--checks-json",required=True); r.add_argument("--out-dir")
    return p

def main(argv=None):
    p=build_parser(); a=p.parse_args(argv)
    try:
        if a.mode=="scan":
            report=scan_preflight_dir(a.preflight_dir); out=Path(a.out_dir or a.preflight_dir); _write_json(out/"quant_tables.json",report); (out/"quant_tables.md").write_text(tables_to_markdown(report),encoding="utf-8"); print("Wrote quant_tables.json and quant_tables.md (%d tables)"%report["table_count"])
        elif a.mode=="calc":
            report=_cli_calc(a); out=Path(a.out_dir or "."); _write_json(out/"quant_checks.json",report); (out/"quant_checks.md").write_text(checks_to_markdown(report),encoding="utf-8"); print("Wrote quant_checks.json and quant_checks.md (%d checks)"%report["check_count"])
        else:
            tables=scan_preflight_dir(a.preflight_dir); spec=json.loads(Path(a.checks_json).read_text(encoding="utf-8-sig")); checks=run_checks_spec(spec); out=Path(a.out_dir or a.preflight_dir); _write_json(out/"quant_tables.json",tables); (out/"quant_tables.md").write_text(tables_to_markdown(tables),encoding="utf-8"); _write_json(out/"quant_checks.json",checks); (out/"quant_checks.md").write_text(checks_to_markdown(checks),encoding="utf-8"); print("Wrote both table and calculation output pairs")
    except (QuantAuditError,OSError,json.JSONDecodeError,TypeError) as e: p.error(str(e))
    return 0

if __name__=="__main__": raise SystemExit(main())
