#!/usr/bin/env python3
"""
Tool 03: Sequential Multi-Segment CUSUM Regime-Drift Radar
Companion toolkit to: La IA Construye, el Humano Decide (Chapter 10)
Author: Mario Alberto Torres Cruz

Purpose:
  Monitor each operational segment independently (aggregated by event_id to prevent
  duplicate-row false alarms) and detect local calibration degradation weeks before
  aggregate portfolio performance turns negative.
"""

import csv
import sys
from collections import defaultdict


def run_cusum_by_segment(csv_path, k_slack=0.03, h_threshold=4.5, default_overround=1.065, verbose=True):
    """
    One-sided tabular CUSUM monitoring shortfall against margin-free expected hit rate:
      S_t = max(0, S_{t-1} + (p_expected - y_t - k_slack))
    Triggers ALARM when S_t >= h_threshold.
    """
    by_seg_events = defaultdict(dict)
    with open(csv_path, "r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            seg = r.get("segment", "global")
            ev = r.get("event_id")
            y = int(r["won"])
            p_exp = 1.0 / (float(r["odd"]) * default_overround)
            if ev not in by_seg_events[seg]:
                by_seg_events[seg][ev] = {"y_sum": 0.0, "p_sum": 0.0, "n": 0}
            by_seg_events[seg][ev]["y_sum"] += y
            by_seg_events[seg][ev]["p_sum"] += p_exp
            by_seg_events[seg][ev]["n"] += 1

    report = {}
    if verbose:
        print("=" * 78)
        print(f"MULTI-SEGMENT CUSUM DRIFT RADAR (k = {k_slack:.2f}, alarm threshold h = {h_threshold:.2f})")
        print("=" * 78)
        print(f"{'Segment':16s} | {'Events':8s} | {'Hit Rate':9s} | {'Current CUSUM':13s} | {'Peak CUSUM':11s} | {'Status'}")
        print("-" * 78)

    for seg, ev_map in sorted(by_seg_events.items()):
        s_val = 0.0
        s_peak = 0.0
        wins = 0.0
        total = len(ev_map)
        for _, d in ev_map.items():
            y_ev = d["y_sum"] / d["n"]
            p_ev = d["p_sum"] / d["n"]
            wins += y_ev
            deficit = (p_ev - y_ev) - k_slack
            s_val = max(0.0, s_val + deficit)
            if s_val > s_peak:
                s_peak = s_val
        hit_rate = (wins / total) * 100.0 if total > 0 else 0.0
        if s_val >= h_threshold:
            status = "ALARM_DRIFT_ACTIVE"
        elif s_val >= h_threshold * 0.65:
            status = "WATCH_ELEVATED"
        else:
            status = "STABLE_NOMINAL"

        report[seg] = {
            "events": total,
            "hit_rate_pct": hit_rate,
            "cusum_current": s_val,
            "cusum_peak": s_peak,
            "status": status,
        }
        if verbose:
            print(f"{seg:16s} | {total:8d} | {hit_rate:8.2f}% | {s_val:13.3f} | {s_peak:11.3f} | {status}")

    if verbose:
        print("=" * 78)

    return report


if __name__ == "__main__":
    target_csv = sys.argv[1] if len(sys.argv) > 1 else "quant_eval/data/synthetic_lab_dataset.csv"
    run_cusum_by_segment(target_csv)
