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
    tps=_num(time_ps,"time_ps",