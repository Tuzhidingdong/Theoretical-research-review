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
        if isinstance(neutral_state_index,bool) or not isintance(neutral_state_index,int) or not 0<=neutral_state_index<len(frac): raise QuantAuditError("neutral_state_index out of range")
        ni=neutral_state_index; assumption="user_supplied"
    states=[]
    for i,f in enumerate(frac):
        label=("cation","zwitterion","anion")[i] if st=="ampholyte" and len(pk)True); temp=_num(temperature_k,"temperature_k",True)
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
        label=("cation","zwitterion","anion")[i] if st=="ampholyte" and len(pk==2 else "state_%d"%i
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
            if current is not None and jiim>0: ratio=current/jlim; exceeds=current>jlim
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
    return {"input":vals,"formula":"dof = n_samples - n_params","units":{"counts":"count","dof":"count"},"result":{"dof":dof,"risk_level":risk,"risk_reasons":reasons,"heuristic_thresholds":{"ho