#!/usr/bin/env python3
"""Generate organization.json from CSV data according to schema.json."""

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from collections import defaultdict

DATA_DIR = Path(__file__).parent / "data"
OUTPUT_PATH = Path(__file__).parent / "organization.json"

def parse_list(value: str) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(";") if item.strip()]

def main() -> None:
    # Load departments
    departments = {}
    with open(DATA_DIR / "departments.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            dept_id = row["id"]
            departments[dept_id] = {
                "id": dept_id,
                "name": row["name"],
                "budget": float(row["budget"]),
                "employees": [],
                "projects": [],
            }

    # Load employees
    all_employees = []
    with open(DATA_DIR / "employees.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            emp = {
                "id": row["id"],
                "name": row["name"],
                "position": row["position"],
                "skills": parse_list(row["skills"]),
                "years_of_service": int(row["years_of_service"]),
            }
            dept_id = row["department_id"]
            if dept_id in departments:
                departments[dept_id]["employees"].append(emp)
            all_employees.append(emp)

    # Load projects
    with open(DATA_DIR / "projects.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            proj = {
                "name": row["name"],
                "status": row["status"],
                "members": parse_list(row["member_ids"]),
                "deadline": row["deadline"],
            }
            dept_id = row["department_id"]
            if dept_id in departments:
                departments[dept_id]["projects"].append(proj)

    # Build statistics
    budgets = [d["budget"] for d in departments.values()]
    avg_budget = sum(budgets) / len(budgets) if budgets else 0

    total_employees = len(all_employees)

    skill_dist = defaultdict(int)
    for emp in all_employees:
        for skill in emp["skills"]:
            skill_dist[skill] += 1

    dept_sizes = {d["name"]: len(d["employees"]) for d in departments.values()}

    status_dist = defaultdict(int)
    for d in departments.values():
        for proj in d["projects"]:
            status_dist[proj["status"]] += 1

    years = [emp["years_of_service"] for emp in all_employees]
    avg_years = sum(years) / len(years) if years else 0

    # Assemble output
    output = {
        "metadata": {
            "version": "1.0.0",
            "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "generator": "orgjson/generate_organization.py",
        },
        "organization": {
            "name": "Global Innovations Inc.",
            "founded": "2015-03-15",
            "departments": list(departments.values()),
        },
        "statistics": {
            "averageDepartmentBudget": round(avg_budget, 2),
            "totalEmployees": total_employees,
            "skillDistribution": dict(skill_dist),
            "departmentSizes": dept_sizes,
            "projectStatusDistribution": dict(status_dist),
            "averageYearsOfService": round(avg_years, 2),
        },
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f"Generated {OUTPUT_PATH}")

if __name__ == "__main__":
    main()
