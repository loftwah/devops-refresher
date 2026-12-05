"""Replay a synthetic ECS/EKS staged release without cloud credentials."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check(packet, target, case):
    candidate = packet["candidate"]
    previous = packet["lastGood"]
    probe = packet[target][case]
    expected = previous if case == "rollback" else candidate
    if (probe["revision"], probe["digest"]) != (expected["revision"], expected["digest"]):
        return "HOLD: service answered with a different revision or digest"
    if case == "rollback" and probe["observedAt"] <= packet["failedAt"]:
        return "HOLD: rollback evidence predates the fault"
    if not probe["ready"] or probe["status"] != 200 or probe["via"] != "service":
        return "HOLD: confirm a ready endpoint using the service URL"
    return "PASS: " + expected["revision"] + " verified through " + target.upper() + " service"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=["ecs", "eks"])
    parser.add_argument("case", choices=["ready", "stale", "wrong-image", "direct", "rollback"])
    args = parser.parse_args()
    result = check(json.loads((ROOT / "release.json").read_text()), args.target, args.case)
    print(result)
    raise SystemExit(0 if result.startswith("PASS") else 1)
