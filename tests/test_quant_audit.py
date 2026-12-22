import json
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts import quant_audit


class QuantAuditTests(unittest.TestCase):
    def test_markdown_table_numeric_parse_and_min_gap(self):
        markdown = """# Energetics [P001]

Computed adsorption energies are summarized below.

| Structure | Energy (eV) | Rate (h) |
|---|---:|---:|
| A | -1.00 ± 0.02 eV | 1.0e-3 h |
| B | -0.80 eV | 2.0 × 10^-3 h |
| C | -0.70 eV | 2.0e-3 h |
"""
        tables = quant_audit.parse_markdown_tables(markdown, "extracted_main.md")
        self.assertEqual(len(tables), 1)
        table = tables[0]
        self.assertEqual(table["n"], 3)
        self.assertTrue(table["small_n_warning"])
        self.assertEqual(table["paragraph_id"], "P001")
        energy = table["numeric_columns"][0]
        self.assertEqual(energy["n"], 3)
        self.assertAlmostEqual(energy["min_gap"], 0.1)
        self.assertAlmostEqual(energy["mean"], (-1.0 - 0.8 - 0.7) / 3)
        self.assertEqual(energy["unit_suffixes"], ["eV"])
        self.assertIsNotNone(energy["dft_error_scale_note"])
        rate = table["numeric_columns"][1]
        self.assertAlmostEqual(rate["max"], 0.002)

    def test_boltzmann_exact_numeric_value(self):
        result = quant_audit.boltzmann(0.1, "eV", 298.15)
        expected_x = 0.1 / (quant_audit.K_B_EV_K * 298.15)
        self.assertAlmostEqual(result["result"]["delta_e_over_kBT"], expected_x, places=12)
        self.assertAlmostEqual(result["result"]["boltzmann_factor"], math.exp(-expected_x), places=15)
        converted = quant_audit.boltzmann(9.648533212331002, "kJ/mol", 298.15)
        self.assertAlmostEqual(converted["result"]["delta_e_eV"], 0.1, places=12)

    def test_md_barrier_ceiling_exact_numeric_value(self):
        result = quant_audit.md_barrier_ceiling(100.0, 300.0)
        expected = quant_audit.K_B_EV_K * 300.0 * math.log(
            quant_audit.K_B_EV_K * 300.0 * (100.0e-12) / quant_audit.H_EV_S)
        self.assertAlmostEqual(result["result"]["barrier_ceiling_eV"], expected, places=14)
        self.assertAlmostEqual(result["result"]["barrier_ceiling_kJ_mol"],
                               expected * quant_audit.EV_TO_KJ_MOL, places=12)

    def test_henderson_hasselbalch_fractions(self):
        result = quant_audit.henderson_hasselbalch(7.0, [4.0], neutral_state_index=0)
        ratio = 10.0 ** (7.0 - 4.0)
        self.assertAlmostEqual(result["result"]["states"][1]["mole_fraction"], ratio / (1 + ratio))
        self.assertAlmostEqual(result["result"]["states"][0]["mole_fraction"], 1 / (1 + ratio))
        ampholyte = quant_audit.henderson_hasselbalch(7.0, [2.0, 9.0], neutral_state_index=1)
        self.assertAlmostEqual(sum(x["mole_fraction"] for x in ampholyte["result"]["states"]), 1.0)
        self.assertEqual(ampholyte["result"]["neutral_state_index_used"], 1)
        inferred = quant_audit.henderson_hasselbalch(7.0, [2.0, 9.0], species_type="ampholyte")
        self.assertEqual(inferred["result"]["neutral_state_index_used"], 1)
        self.assertEqual(inferred["result"]["states"][1]["label"], "zwitterion")

    def test_transport_timescale_exact_numeric_values(self):
        result = quant_audit.transport_timescale(
            D_m2_s=1.0e-9, L_m=1.0e-6, t_s=0.5,
            j_A_m2=100.0, c_mol_m3=100.0, z=1)
        values = result["result"]
        self.assertAlmostEqual(values["tau_D_s"], 5.0e-4)
        self.assertAlmostEqual(values["diffusion_length_m"], math.sqrt(1.0e-9))
        expected_jlim = quant_audit.F_C_MOL * 1.0e-9 * 100.0 / 1.0e-6
        self.assertAlmostEqual(values["j_lim_A_m2"], expected_jlim)
        self.assertAlmostEqual(values["j_over_j_lim"], 100.0 / expected_jlim)

    def test_dof_overfit_risk_levels(self):
        high = quant_audit.dof_overfit_check(10, 10, 0, 0)
        moderate = quant_audit.dof_overfit_check(20, 3, 3, 2)
        low = quant_audit.dof_overfit_check(100, 5, 25, 10)
        self.assertEqual(high["result"]["dof"], 0)
        self.assertEqual(high["result"]["risk_level"], "HIGH_CIRCULARITY_RISK")
        self.assertEqual(moderate["result"]["risk_level"], "MODERATE")
        self.assertEqual(low["result"]["risk_level"], "LOW")

    def test_checks_json_cli_end_to_end_outputs(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec = {
                "checks": [
                    {"id": "thermal", "type": "boltzmann", "delta_e": 0.2,
                     "delta_e_unit": "eV", "temperature_k": 298.15},
                    {"id": "sampling", "type": "md_barrier_ceiling", "time_ps": 1000,
                     "temperature_k": 300},
                ]
            }
            spec_path = root / "spec.json"
            spec_path.write_text(json.dumps(spec), encoding="utf-8")
            output_dir = root / "out"
            script = Path(__file__).resolve().parents[1] / "scripts" / "quant_audit.py"
            process = subprocess.run(
                [sys.executable, str(script), "calc", "--checks-json", str(spec_path),
                 "--out-dir", str(output_dir)],
                check=False, capture_output=True, text=True)
            self.assertEqual(process.returncode, 0, process.stderr)
            json_path = output_dir / "quant_checks.json"
            markdown_path = output_dir / "quant_checks.md"
            self.assertTrue(json_path.is_file())
            self.assertTrue(markdown_path.is_file())
            report = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(report["check_count"], 2)
            self.assertEqual(report["checks"][0]["input"]["delta_e"], 0.2)
            self.assertIn("exp(-x)", markdown_path.read_text(encoding="utf-8"))

    def test_combined_run_mode_produces_both_output_pairs(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "extracted_main.md").write_text(
                "| E (eV) |\n|---:|\n| -0.5 |\n| -0.3 |\n", encoding="utf-8")
            (root / "extracted_si.md").write_text("No tables.\n", encoding="utf-8")
            spec_path = root / "checks.json"
            spec_path.write_text(json.dumps({"type": "boltzmann", "delta_e": 0.1}), encoding="utf-8")
            out = root / "all-output"
            script = Path(__file__).resolve().parents[1] / "scripts" / "quant_audit.py"
            process = subprocess.run(
                [sys.executable, str(script), "run", "--preflight-dir", str(root),
                 "--checks-json", str(spec_path), "--out-dir", str(out)],
                check=False, capture_output=True, text=True)
            self.assertEqual(process.returncode, 0, process.stderr)
            self.assertTrue((out / "quant_tables.json").is_file())
            self.assertTrue((out / "quant_tables.md").is_file())
            self.assertTrue((out / "quant_checks.json").is_file())
            self.assertTrue((out / "quant_checks.md").is_file())
            checks = json.loads((out / "quant_checks.json").read_text(encoding="utf-8"))
            self.assertEqual(checks["checks"][0]["input"]["type"], "boltzmann")
            self.assertEqual(checks["checks"][0]["effective_input"]["temperature_k"], 298.15)

    def test_calc_single_command_line_mode(self):
        with tempfile.TemporaryDirectory() as temporary:
            output_dir = Path(temporary)
            script = Path(__file__).resolve().parents[1] / "scripts" / "quant_audit.py"
            process = subprocess.run(
                [sys.executable, str(script), "calc", "--type", "boltzmann",
                 "--delta-e", "0.1", "--delta-e-unit", "eV", "--out-dir", str(output_dir)],
                check=False, capture_output=True, text=True)
            self.assertEqual(process.returncode, 0, process.stderr)
            report = json.loads((output_dir / "quant_checks.json").read_text(encoding="utf-8"))
            self.assertEqual(report["check_count"], 1)
            self.assertAlmostEqual(report["checks"][0]["result"]["delta_e_eV"], 0.1)

    def test_scan_cli_outputs_and_small_sample_warning(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "extracted_main.md").write_text(
                "# Results [P100]\n\n| ID | E (eV) |\n|---|---:|\n| A | -0.9 eV |\n| B | -0.8 eV |\n", encoding="utf-8")
            (root / "extracted_si.md").write_text("No tables here.\n", encoding="utf-8")
            script = Path(__file__).resolve().parents[1] / "scripts" / "quant_audit.py"
            process = subprocess.run(
                [sys.executable, str(script), "scan", "--preflight-dir", str(root)],
                check=False, capture_output=True, text=True)
            self.assertEqual(process.returncode, 0, process.stderr)
            report = json.loads((root / "quant_tables.json").read_text(encoding="utf-8"))
            self.assertEqual(report["table_count"], 1)
            self.assertTrue(report["tables"][0]["small_n_warning"])
            self.assertTrue((root / "quant_tables.md").is_file())


if __name__ == "__main__":
    unittest.main()
