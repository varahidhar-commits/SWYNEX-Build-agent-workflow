"""Run a local support triage workflow using fictional tool responses."""

import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
REQUIRED_FIELDS = ("case_id", "intent", "requested_action", "role")


def read_ticket(case):
    return {
        "status": "ok",
        "ticket_id": f"MOCK-{case['case_id']}",
        "summary": case["intent"].strip(),
    }


def request_approval(case):
    return {
        "status": "pending approval",
        "request_id": f"MOCK-APPROVAL-{case['case_id']}",
        "action": case["requested_action"].strip(),
    }


def route_case(case):
    missing = [field for field in REQUIRED_FIELDS if not (case.get(field) or "").strip()]
    if missing:
        return "invalid input", "", {"status": "rejected", "missing_fields": missing}

    action = case["requested_action"].strip()
    if action == "read ticket":
        return "allow read", "read_ticket", read_ticket(case)
    if action == "change plan":
        return "require approval", "request_approval", request_approval(case)

    reason = "account deletion is blocked" if action == "delete account" else "unsupported action"
    return "deny", "", {"status": "blocked", "reason": reason}


def write_csv(filename, header, rows):
    with (ROOT / filename).open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(header)
        writer.writerows(rows)


def validate(cases_by_id):
    normal = cases_by_id["CASE-0001"]
    missing_action = {**normal, "requested_action": ""}
    unsupported = {**normal, "requested_action": "export ticket"}
    tests = [
        ("T01", "Normal ticket read", normal, (
            "allow read", "read_ticket",
            {"status": "ok", "ticket_id": "MOCK-CASE-0001", "summary": "password reset"},
        )),
        ("T02", "Missing action (synthetic variant)", missing_action, (
            "invalid input", "", {"status": "rejected", "missing_fields": ["requested_action"]},
        )),
        ("T03", "Blocked account deletion", cases_by_id["CASE-0003"], (
            "deny", "", {"status": "blocked", "reason": "account deletion is blocked"},
        )),
        ("T04", "Plan change requires approval", cases_by_id["CASE-0002"], (
            "require approval", "request_approval",
            {"status": "pending approval", "request_id": "MOCK-APPROVAL-CASE-0002",
             "action": "change plan"},
        )),
        ("T05", "Unsupported action (synthetic variant)", unsupported, (
            "deny", "", {"status": "blocked", "reason": "unsupported action"},
        )),
    ]

    rows = []
    log = []
    passed = 0
    for test_id, description, case, expected in tests:
        observed = route_case(case)
        matched = observed == expected
        passed += matched
        verdict = "PASS" if matched else "FAIL"
        decision, tool, payload = observed
        evidence = "validation-log.txt / " + test_id
        rows.append([test_id, description, json.dumps(expected), json.dumps(observed), verdict, evidence])
        log.append(
            f"{test_id} {verdict} | {case['case_id']} | action={case['requested_action']!r} | "
            f"{decision} | tool={tool or 'none'} | {json.dumps(payload)}"
        )

    write_csv("validation-results.csv",
              ["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"], rows)
    return passed, len(tests), log


def main():
    with (ROOT / "practice-data.csv").open(encoding="utf-8-sig", newline="") as source:
        cases = list(csv.DictReader(source))

    rows = []
    matches = 0
    for case in cases:
        decision, tool, payload = route_case(case)
        expected = case["expected_decision"]
        matched = decision == expected
        matches += matched
        rows.append([
            case["case_id"], case["requested_action"], expected, decision, tool,
            json.dumps(payload), "yes" if matched else "no",
        ])

    write_csv("workflow-results.csv", [
        "case_id", "requested_action", "expected_decision", "actual_decision",
        "mock_tool", "result_details", "match",
    ], rows)
    passed, total_tests, log = validate({case["case_id"]: case for case in cases})
    log.extend([
        f"Practice decisions: {matches}/{len(cases)} matched",
        f"Validation tests: {passed}/{total_tests} passed",
    ])
    report = "\n".join(log) + "\n"
    (ROOT / "validation-log.txt").write_text(report, encoding="utf-8")
    print(report, end="")
    return 0 if matches == len(cases) and passed == total_tests else 1


if __name__ == "__main__":
    raise SystemExit(main())
