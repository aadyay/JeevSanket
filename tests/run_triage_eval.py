import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.rules import triage


def main():
    test_file = Path(__file__).with_name("triage_cases.json")
    cases = json.loads(test_file.read_text())

    passed = 0
    failed = 0

    for case in cases:
        result = triage(
            case["symptoms"],
            case["modifiers"],
            case["confidence"],
            case["days_unwell"],
        )

        level_ok = result["level"] == case["expected_level"]
        urgent_ok = result["urgent"] == case["expected_urgent"]

        if level_ok and urgent_ok:
            passed += 1
            print(f"PASS: {case['name']}")
        else:
            failed += 1
            print(f"FAIL: {case['name']}")
            print(f"  Expected: level={case['expected_level']}, urgent={case['expected_urgent']}")
            print(f"  Got:      level={result['level']}, urgent={result['urgent']}")

    print()
    print(f"Passed: {passed}/{len(cases)}")
    print(f"Failed: {failed}/{len(cases)}")

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
