"""Validate frame-based shot plans before rendering. No dependencies."""
import argparse
import json
import sys
from pathlib import Path

def integer(value):
    return type(value) is int

def validate(plan):
    """Return ordered issues without changing the plan."""
    if not isinstance(plan, dict):
        raise ValueError("plan must be a JSON object")
    fps, length, shots = (plan.get(k) for k in ("fps", "total_frames", "shots"))
    if not integer(fps) or not 1 <= fps <= 120:
        raise ValueError("fps must be an integer from 1 to 120")
    if not integer(length) or not 1 <= length <= 10_000_000:
        raise ValueError("total_frames must be an integer from 1 to 10000000")
    if not isinstance(shots, list):
        raise ValueError("shots must be an array")
    issues, valid, ids = [], [], set()
    def issue(kind, **details):
        issues.append({"kind": kind, **details})
    for index, shot in enumerate(shots):
        if not isinstance(shot, dict):
            issue("invalid_shot", index=index)
            continue
        name, start, end = (shot.get(k) for k in ("id", "start_frame", "end_frame"))
        if not isinstance(name, str) or not name.strip():
            issue("invalid_id", index=index)
            name = f"shot[{index}]"
        elif name in ids:
            issue("duplicate_id", index=index, shot_id=name)
        else:
            ids.add(name)
        if not integer(start) or not integer(end) or not 0 <= start < end <= length:
            issue("invalid_range", index=index, shot_id=name)
            continue
        valid.append((start, end, name))
    cursor = 0
    for start, end, name in sorted(valid):
        if start > cursor:
            issue("gap", start_frame=cursor, end_frame=start)
        elif start < cursor:
            issue("overlap", start_frame=start, end_frame=min(cursor,end), shot_id=name)
        cursor = max(cursor, end)
    if cursor < length:
        issue("gap", start_frame=cursor, end_frame=length)
    for item in issues:
        for boundary in ("start", "end"):
            key = boundary + "_frame"
            if key in item:
                item[boundary + "_seconds"] = round(item[key] / fps, 6)
    return {"fps":fps, "total_frames":length, "duration_seconds":length/fps,
            "valid_shot_count":len(valid), "issues":issues, "passed":not issues}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.plan.stat().st_size > 2_000_000:
            raise ValueError("plan exceeds 2 MB")
        result = validate(json.loads(args.plan.read_text(encoding="utf8")))
    except (OSError, ValueError, RecursionError) as exc:
        print(f"shotcheck: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["passed"] else 2

if __name__ == "__main__":
    sys.exit(main())
