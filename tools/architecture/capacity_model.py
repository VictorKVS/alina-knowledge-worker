#!/usr/bin/env python3
"""ALINA analytical capacity and cost model. NOT empirical throughput evidence.
Run: python3 tools/architecture/capacity_model.py --scenario docs/architecture/models/capacity_scenarios_v0.1.json
"""
import argparse
import json
import math
from pathlib import Path

def compute(s):
    required = ("answers_per_day", "output_tokens_per_answer", "active_hours_per_day",
                "peak_factor", "utilization", "ocr_pages_per_day", "ocr_seconds_per_page",
                "ocr_batch_hours", "ocr_utilization")
    for k in required:
        if k not in s or not isinstance(s[k], (int,float)) or s[k] <= 0:
            raise ValueError(f"Missing/invalid positive parameter: {k}")
    if s["utilization"] >= 1 or s["ocr_utilization"] >= 1:
        raise ValueError("Utilization must be less than 1, to retain margin")
    seconds=s["active_hours_per_day"]*3600
    avg_output_tps=s["answers_per_day"]*s["output_tokens_per_answer"]/seconds
    required_peak_tps=avg_output_tps*s["peak_factor"]/s["utilization"]
    worker_capacity=s["ocr_batch_hours"]*3600*s["ocr_utilization"]/s["ocr_seconds_per_page"]
    workers=math.ceil(s["ocr_pages_per_day"]/worker_capacity)
    result={"scenario":s.get("id","unnamed"),"status":"ILLUSTRATIVE_DEMAND_NOT_BENCHMARK",
            "avg_output_tokens_per_s":round(avg_output_tps,3),
            "required_peak_output_tps_with_margin":round(required_peak_tps,3),
            "ocr_pages_per_worker_per_day":round(worker_capacity,3),
            "ocr_worker_lower_bound":workers,
            "ocr_loading_per_worker_at_lower_bound":round(s["ocr_pages_per_day"]/(workers*worker_capacity),4)}
    if "measured_sustainable_tps_per_gpu" in s:
        t=s["measured_sustainable_tps_per_gpu"]
        if not isinstance(t,(int,float)) or t <= 0: raise ValueError("Invalid tps/gpu")
        result["estimated_gpu_replicas_no_redundancy"]=math.ceil(required_peak_tps/t)
        result["caution"]="Number only valid for same model, quant, context, batch and measured profile"
    money=("monthly_cash_opex_rub","capex_rub","depreciation_months","accepted_answers_per_month")
    if any(k in s for k in money):
        if not all(k in s for k in money): raise ValueError("Incomplete cost inputs")
        if s["monthly_cash_opex_rub"] < 0 or s["capex_rub"] < 0 or s["depreciation_months"] <= 0 or s["accepted_answers_per_month"] < 0:
            raise ValueError("Invalid cost input")
        allocated=s["monthly_cash_opex_rub"]+s["capex_rub"]/s["depreciation_months"]
        result["allocated_monthly_cost_rub"]=round(allocated,2)
        result["cost_per_accepted_answer_rub"]= (round(allocated/s["accepted_answers_per_month"],2) if s["accepted_answers_per_month"]>0 else None)
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--scenario",required=True,type=Path)
    args=p.parse_args()
    data=json.loads(args.scenario.read_text(encoding="utf-8"))
    if data.get("assumptions_only") is not True:
        raise ValueError("Refuse unlabelled models: set assumptions_only=true")
    print(json.dumps({"model_id":data.get("model_id"),"results":[compute(x) for x in data["scenarios"]]},
                     ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
