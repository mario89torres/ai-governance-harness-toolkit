#!/usr/bin/env python3
"""
Tool 01: Margin-Free Market Probability (De-Vig) & Shannon Information Gain Auditor
Companion toolkit to: La IA Construye, el Humano Decide (Chapters 2 & 6)
Author: Mario Alberto Torres Cruz

Purpose:
  1. Remove intermediary overround / margin from binary price pairs to recover clean
     implied probability (`p_devig`).
  2. Measure whether a predictive model (`p_model`) adds genuine Shannon information
     over the public market baseline (`Delta_LogLoss > 0`) and compute Brier Skill Score.
  3. Estimate a 95% confidence interval via event-cluster block bootstrap (1,000 replicas)
     so correlated observations inside the same event never inflate significance.
"""

import csv
import math
import random
import sys
from collections import defaultdict

EPS = 1e-6


def clip_prob(p):
    return max(EPS, min(1.0 - EPS, float(p)))


def devig_pair(price_target, price_complement=None, default_overround=1.065):
    """Remove intermediary margin using complementary price or baseline overround."""
    inv_t = 1.0 / float(price_target)
    if price_complement and float(price_complement) > 1.0:
        inv_c = 1.0 / float(price_complement)
        return clip_prob(inv_t / (inv_t + inv_c))
    return clip_prob(inv_t / default_overround)


def log_loss(y, p):
    p = clip_prob(p)
    return -(y * math.log(p) + (1.0 - y) * math.log(1.0 - p))


def brier_score(y, p):
    p = clip_prob(p)
    return (y - p) ** 2


def evaluate_dataset(csv_path, n_boot=1000, seed=42, verbose=True):
    rows = []
    by_event = defaultdict(list)

    with open(csv_path, "r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            y = int(r["won"])
            price = float(r["odd"])
            price_comp = float(r.get("odd_complement") or 0.0)
            p_mkt = devig_pair(price, price_comp if price_comp > 1.0 else None)
            p_mod = clip_prob(float(r["p_model"]))
            ev_id = r.get("event_id") or str(len(rows))
            item = {
                "event_id": ev_id,
                "segment": r.get("segment", "global"),
                "y": y,
                "price": price,
                "p_mkt": p_mkt,
                "p_mod": p_mod,
                "ll_mkt": log_loss(y, p_mkt),
                "ll_mod": log_loss(y, p_mod),
                "bs_mkt": brier_score(y, p_mkt),
                "bs_mod": brier_score(y, p_mod),
                "pnl_flat": (price - 1.0) if y == 1 else -1.0,
            }
            rows.append(item)
            by_event[ev_id].append(item)

    n = len(rows)
    if n == 0:
        raise ValueError("Dataset is empty.")

    ll_mkt_mean = sum(x["ll_mkt"] for x in rows) / n
    ll_mod_mean = sum(x["ll_mod"] for x in rows) / n
    delta_ll = ll_mkt_mean - ll_mod_mean

    bs_mkt_mean = sum(x["bs_mkt"] for x in rows) / n
    bs_mod_mean = sum(x["bs_mod"] for x in rows) / n
    bss_pct = (1.0 - (bs_mod_mean / bs_mkt_mean)) * 100.0 if bs_mkt_mean > 0 else 0.0

    hit_rate_pct = sum(x["y"] for x in rows) * 100.0 / n
    roi_pct = sum(x["pnl_flat"] for x in rows) * 100.0 / n

    rng = random.Random(seed)
    event_keys = list(by_event.keys())
    m_events = len(event_keys)
    boot_deltas = []
    for _ in range(n_boot):
        sampled_evs = [rng.choice(event_keys) for _ in range(m_events)]
        s_mkt, s_mod, cnt = 0.0, 0.0, 0
        for ev in sampled_evs:
            for item in by_event[ev]:
                s_mkt += item["ll_mkt"]
                s_mod += item["ll_mod"]
                cnt += 1
        if cnt > 0:
            boot_deltas.append((s_mkt - s_mod) / cnt)
    boot_deltas.sort()
    ci_lo = boot_deltas[int(0.025 * len(boot_deltas))]
    ci_hi = boot_deltas[int(0.975 * len(boot_deltas))]

    if ci_lo > 0:
        verdict = "VERIFIED_INFORMATION_GAIN"
    elif delta_ll > 0:
        verdict = "SHADOW_CANDIDATE"
    else:
        verdict = "NOISE_OR_MISCALIBRATION"

    summary = {
        "n_rows": n,
        "n_events": m_events,
        "hit_rate_pct": hit_rate_pct,
        "roi_flat_pct": roi_pct,
        "ll_market": ll_mkt_mean,
        "ll_model": ll_mod_mean,
        "delta_log_loss": delta_ll,
        "ci95_lo": ci_lo,
        "ci95_hi": ci_hi,
        "brier_skill_score_pct": bss_pct,
        "verdict": verdict,
    }

    if verbose:
        print("=" * 76)
        print("SHANNON INFORMATION GAIN AUDIT (Delta Log-Loss vs. Margin-Free Baseline)")
        print("=" * 76)
        print(f"Sample audited (N)         : {n:,d} decisions across {m_events:,d} unique events")
        print(f"Observed Hit Rate          : {hit_rate_pct:.2f}%")
        print(f"Flat Unit Return (1.0u)    : {roi_pct:+.2f}%")
        print("-" * 76)
        print(f"Market Log-Loss (p_devig)  : {ll_mkt_mean:.5f} nats")
        print(f"Model Log-Loss (p_model)   : {ll_mod_mean:.5f} nats")
        print(f"Delta Log-Loss (Shannon)   : {delta_ll:+.5f} nats  [95% CI: {ci_lo:+.5f}, {ci_hi:+.5f}]")
        print(f"Brier Skill Score (BSS)    : {bss_pct:+.2f}%")
        print("-" * 76)
        print(f"VERDICT                    : {verdict}")
        print("=" * 76)

    return summary


if __name__ == "__main__":
    target_csv = sys.argv[1] if len(sys.argv) > 1 else "quant_eval/data/synthetic_lab_dataset.csv"
    evaluate_dataset(target_csv)
