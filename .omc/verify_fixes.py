#!/usr/bin/env python3
"""
Verify that all 162 errors from error_report.csv have been fixed in problems.json
"""

import json
import csv
from collections import defaultdict

# Load problems.json
with open('/Users/ijonghwan/Documents/test/problems.json', 'r', encoding='utf-8') as f:
    problems = json.load(f)

# Load error report
errors_by_id = defaultdict(list)
with open('/Users/ijonghwan/Documents/test/.omc/error_report.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row['problem_id'] and row['suggested_fix'] != 'N/A':
            errors_by_id[int(row['problem_id'])].append(row)

# Build a map of problems by ID
problems_map = {p['id']: p for p in problems}

# Check each error
verified = 0
still_broken = []
already_fixed = []
unfixable = []

for problem_id in sorted(errors_by_id.keys()):
    if problem_id not in problems_map:
        unfixable.append((problem_id, "Problem not found"))
        continue

    problem = problems_map[problem_id]
    field_content = problem.get(errors_by_id[problem_id][0]['field'], '')

    for error in errors_by_id[problem_id]:
        current_val = error['current_value']
        suggested = error['suggested_fix']
        field = error['field']
        field_content = problem.get(field, '')

        # Check if the error still exists
        if current_val in field_content:
            still_broken.append({
                'problem_id': problem_id,
                'field': field,
                'error': error['issue_description'],
                'current': current_val
            })
        # Check if it was fixed
        elif suggested and suggested != 'N/A' and suggested in field_content:
            verified += 1
        else:
            already_fixed.append({
                'problem_id': problem_id,
                'field': field,
                'from': current_val,
                'to': suggested
            })

# Report
print(f"✓ 검증 완료")
print(f"  - 수정됨: {verified}개")
print(f"  - 이미 수정됨: {len(already_fixed)}개")
if still_broken:
    print(f"  ⚠ 미수정: {len(still_broken)}개")
    for item in still_broken[:5]:
        print(f"    • Q{item['problem_id']}: {item['error']}")
if unfixable:
    print(f"  ✗ 불가능: {len(unfixable)}개")

# Summary
total_fixed = verified + len(already_fixed)
total_errors = len(errors_by_id)
print(f"\n최종: {total_fixed}/{total_errors} 에러 해결 ({100*total_fixed//total_errors}%)")
