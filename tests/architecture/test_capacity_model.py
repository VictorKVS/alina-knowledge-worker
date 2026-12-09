#!/usr/bin/env python3
"""Tests mathematical contracts only; they do not benchmark a deployed ALINA."""
import importlib.util
import pathlib
import unittest

ROOT=pathlib.Path(__file__).resolve().parents[2]
PATH=ROOT/"tools/architecture/capacity_model.py"
spec=importlib.util.spec_from_file_location("capacity_model",PATH)
model=importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)

BASE={"answers_per_day":1000,"output_tokens_per_answer":400,
      "active_hours_per_day":8,"peak_factor":5,"utilization":.7,
      "ocr_pages_per_day":1000,"ocr_seconds_per_page":1.5,
      "ocr_batch_hours":6,"ocr_utilization":.7}
class ModelContracts(unittest.TestCase):
    def test_s1_output_demand(self):
        out=model.compute(BASE)
        self.assertAlmostEqual(out["required_peak_output_tps_with_margin"],99.206,places=3)
        self.assertAlmostEqual(out["ocr_pages_per_worker_per_day"],10080,places=3)
        self.assertEqual(out["ocr_worker_lower_bound"],1)
        self.assertEqual(out["status"],"ILLUSTRATIVE_DEMAND_NOT_BENCHMARK")
    def test_s3_ocr_workers(self):
        out=model.compute({**BASE,"ocr_pages_per_day":100000})
        self.assertEqual(out["ocr_worker_lower_bound"],10)
    def test_no_unsubstantiated_gpu_count(self):
        self.assertNotIn("estimated_gpu_replicas_no_redundancy",model.compute(BASE))
    def test_reject_invalid_utilization(self):
        with self.assertRaises(ValueError):
            model.compute({**BASE,"utilization":1.0})
    def test_cost_undefined_if_no_accepted_answers(self):
        args={**BASE,"monthly_cash_opex_rub":12000,
              "capex_rub":120000,"depreciation_months":36,
              "accepted_answers_per_month":0}
        self.assertIsNone(model.compute(args)["cost_per_accepted_answer_rub"])
    def test_cost_formula_hypothetical(self):
        args={**BASE,"monthly_cash_opex_rub":12000,
              "capex_rub":120000,"depreciation_months":36,
              "accepted_answers_per_month":1000}
        self.assertAlmostEqual(model.compute(args)["cost_per_accepted_answer_rub"],15.33,places=2)

if __name__=="__main__":
    unittest.main()
