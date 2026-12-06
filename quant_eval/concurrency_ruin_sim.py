#!/usr/bin/env python3
"""
Tool 02: Monte Carlo Concurrent Exposure & Ruin-Risk Simulator
Companion toolkit to: La IA Construye, el Humano Decide (Chapter 7)
Author: Mario Alberto Torres Cruz

Purpose:
  Quantify severe drawdown risk (Drawdown >= 50%) under correlated daily clusters of
  simultaneous open positions (e.g., 40–62 concurrent events), comparing aggressive
  per-unit sizing (2%–5%) against the Concurrent Exposure Rule (0.5%–1.0%).
"""

import random


def simulate_concurrent_exposure(
    n_days=105,
    avg_positions_per_day=69,
    hit_rate=0.6998,
    avg_price=1.488,
    unit_pcts=(0.005, 0.01, 0.02, 0.03, 0.05),
    n_universes=1000,
    seed=42,
    verbose=True,
):
    rng = random.Random(seed)
    b = avg_price - 1.0

    days_pnl_units = []
    for d in range(n_days):
        is_peak_day = (d % 7) in (5, 6)
        n_pos = int(avg_positions_per_day * (1.65 if is_peak_day else 0.78))
        day_shock = rng.gauss(0.0, 0.045)
        p_day = max(0.45, min(0.85, hit_rate + day_shock))
        day_u = 0.0
        for _ in range(n_pos):
            alloc_u = rng.choice((1.0, 1.0, 1.25, 1.5))
            if rng.random() < p_day:
                day_u += alloc_u * b
            else:
                day_u -= alloc_u
        days_pnl_units.append(day_u)

    results = []
    if verbose:
        print("=" * 78)
        print(f"MONTE CARLO CONCURRENT EXPOSURE & RUIN SIMULATOR ({n_universes:,d} UNIVERSES)")
        print("=" * 78)
        print(f"{'Unit Size (% Capital)':22s} | {'Median DD':12s} | {'P95 Tail DD':14s} | {'Ruin Prob (DD >= 50%)':24s}")
        print("-" * 78)

    for u_pct in unit_pcts:
        max_dds = []
        ruin_count = 0
        for _ in range(n_universes):
            capital = 1.0
            peak = 1.0
            max_dd = 0.0
            for _ in range(n_days):
                day_u = rng.choice(days_pnl_units)
                capital = max(0.001, capital * (1.0 + day_u * u_pct))
                if capital > peak:
                    peak = capital
                dd = (peak - capital) / peak
                if dd > max_dd:
                    max_dd = dd
            max_dds.append(max_dd)
            if max_dd >= 0.50:
                ruin_count += 1
        max_dds.sort()
        med_dd = max_dds[len(max_dds) // 2] * 100.0
        p95_dd = max_dds[int(0.95 * len(max_dds))] * 100.0
        ruin_prob = (ruin_count / n_universes) * 100.0
        row = {
            "unit_pct": u_pct,
            "median_dd_pct": med_dd,
            "p95_dd_pct": p95_dd,
            "ruin_prob_pct": ruin_prob,
        }
        results.append(row)
        if verbose:
            print(f"{u_pct*100:18.2f}%    | {med_dd:10.1f}% | {p95_dd:12.1f}% | {ruin_prob:21.1f}%")

    if verbose:
        print("=" * 78)
        print("Engineering Rule: Under 60+ concurrent open positions, cap 1 unit at 0.50%–1.00%.")

    return results


if __name__ == "__main__":
    simulate_concurrent_exposure()
