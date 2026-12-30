#!/usr/bin/env python3
"""Deterministic informational simulations for the SDPAP protocol.

This is not a physical model of memristors, photons, or quantum hardware.
It demonstrates tri-state uncertainty, append-only records, and error handling.
"""

import argparse
import hashlib
import json
import random


TRITS = (-1, 0, 1)


def balanced_ternary_observation(raw: float, tolerance: float = 0.15) -> int:
    if raw < -tolerance:
        return -1
    if raw > tolerance:
        return 1
    return 0


def simulate_sensor(seed: int = 1, steps: int = 20, noise: float = 0.12) -> list[dict]:
    rng = random.Random(seed)
    records = []
    previous = 0
    for index in range(steps):
        measurement = previous * 0.35 + rng.uniform(-noise, noise)
        trit = balanced_ternary_observation(measurement)
        records.append({
            "step": index,
            "measurement": round(measurement, 6),
            "trit": trit,
        })
        previous = trit
    return records


def chain_hash(previous_hash: str, event: dict) -> str:
    payload = previous_hash + json.dumps(event, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def simulate_error_handling(seed: int = 2, channels: int = 3, rounds: int = 12) -> dict:
    rng = random.Random(seed)
    failures = [0] * channels
    quarantined = set()
    history = []
    previous_hash = "0" * 64

    for round_number in range(rounds):
        active = []
        for channel in range(channels):
            if channel in quarantined:
                continue
            false_read = rng.random() < (0.24 if channel == 0 else 0.03)
            event = {
                "round": round_number,
                "channel": channel,
                "result": "false" if false_read else "valid",
                "state": "-1" if false_read else "0",
            }
            event_hash = chain_hash(previous_hash, event)
            history.append({
                "prev_hash": previous_hash,
                "event_hash": event_hash,
                "event": event,
            })
            previous_hash = event_hash

            if false_read:
                failures[channel] += 1
                if failures[channel] == 1:
                    event_status = "isolated_pending_review"
                else:
                    event_status = "quarantined"
                    quarantined.add(channel)
            else:
                event_status = "accepted"
                if failures[channel] == 1:
                    failures[channel] = 0
            active.append({"channel": channel, "status": event_status})

    return {
        "chain_root": previous_hash,
        "entries": history,
        "quarantined_channels": sorted(quarantined),
        "active_steps": len(history),
    }


def simulate_compensation(seed: int = 3, first_amount: float = 100.0) -> dict:
    rng = random.Random(seed)
    remaining = first_amount
    compensation = 0.0
    events = []

    for day in range(1, 8):
        loss = rng.uniform(0.0, 12.0)
        remaining -= loss
        events.append({
            "day": day,
            "loss": round(loss, 3),
            "remaining": round(remaining, 3),
        })
        if day == 2:
            compensation = loss
            remaining += compensation
            events[-1]["compensation"] = round(compensation, 3)

    return {
        "opening_amount": first_amount,
        "final_remaining": round(remaining, 3),
        "events": events,
        "repeat_loss_rule": "second proven loss requires review before compensation",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run informational SDPAP protocol simulations")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--steps", type=int, default=20)
    args = parser.parse_args()

    report = {
        "sensor": simulate_sensor(seed=args.seed, steps=args.steps),
        "errors": simulate_error_handling(seed=args.seed + 1),
        "compensation": simulate_compensation(seed=args.seed + 2),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
