"""Validate the Pakistan sample and reproduce the role/skill frequency table."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from graphlib import TopologicalSorter
from pathlib import Path
from urllib.parse import urlparse

DATA = Path(__file__).resolve().parents[1] / "data"
OUTPUT = DATA / "processed" / "role_skills.csv"
LABELS = ("Required", "Preferred", "Option", "Mentioned")
HEADER = ["role_id", "skill_id", "role_postings", "required_count", "preferred_count",
          "option_count", "mentioned_count", "required_share", "core_candidate"]


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read(name, *keys, required=()):
    path = DATA / (name + ".csv")
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        rows = list(reader)
    check(rows, f"{name} is empty")
    seen = set()
    for index, row in enumerate(rows, 2):
        hint = f"{name} line {index}"
        check(None not in row and None not in row.values(), f"{hint}: row width")
        check(all(row[k].strip() for k in (*keys, *required)), f"{hint}: blank value")
        key = tuple(row[k] for k in keys)
        check(key not in seen, f"{hint}: duplicate {key}")
        seen.add(key)
        if "source_url" in row:
            url = urlparse(row["source_url"])
            check(url.scheme == "https" and url.hostname, f"{hint}: invalid URL")
    return rows


def build():
    roles = {r["role_id"] for r in read("processed/roles", "role_id", required=("role_name", "field_id"))}
    companies = {r["company_id"] for r in read("processed/companies", "company_id", required=("company_name",))}
    skills = {r["skill_id"] for r in read("processed/skills", "skill_id", required=("skill_name", "category"))}
    ads = read("raw/postings", "posting_id", required=("title", "location_text", "source_url"))
    by_id = {r["posting_id"]: r["role_id"] for r in ads}
    totals = Counter(by_id.values())
    check(set(totals) == roles, "Role IDs mismatch")
    check({r["company_id"] for r in ads} == companies, "Company IDs mismatch")
    urls = {r["source_url"] for r in ads}
    check(len(urls) == len(ads), "Repeated posting URL")
    for row in ads:
        pid = row["posting_id"]
        check(row["country_code"] == "PK", pid)
        check(row["work_mode"] in {"", "Onsite", "Hybrid", "Remote"}, pid)
        collected = date.fromisoformat(row["collected_on"])
        if row["first_published"]:
            check(date.fromisoformat(row["first_published"]) <= collected, pid)
        low, high = row["min_years"], row["max_years"]
        check(not low or float(low) >= 0, pid)
        check(not high or (low and float(high) >= float(low)), pid)
    for row in read("raw/exclusions", "source_url", required=("reason",)):
        check(row["kept_posting_id"] in by_id and row["source_url"] not in urls, row)
    locations = read("processed/posting_locations", "posting_id", "city", "country_code")
    check({r["posting_id"] for r in locations} == by_id.keys(), "Location IDs mismatch")
    check(all(r["country_code"] == "PK" for r in locations), "Location outside Pakistan")

    links = read("processed/posting_skills", "posting_id", "skill_id")
    check({r["posting_id"] for r in links} == by_id.keys(), "Posting IDs mismatch")
    counts = defaultdict(Counter)
    for row in links:
        role = by_id[row["posting_id"]]
        skill, label = row["skill_id"], row["importance"]
        check(skill in skills and label in LABELS, row)
        counts[role, skill][label] += 1

    edges = read("processed/prerequisites", "skill_id", "prerequisite_id", required=("rationale", "source_url"))
    graph = TopologicalSorter()
    for row in edges:
        a, b = row["skill_id"], row["prerequisite_id"]
        check(a in skills and b in skills, row)
        graph.add(a, b)
    graph.prepare()  # Raises CycleError if any prerequisites form a loop.

    aggregate = [HEADER]
    for (role, skill), count in sorted(counts.items()):
        n = totals[role]
        k = count["Required"]
        aggregate.append([role, skill, str(n), *(str(count[label]) for label in LABELS),
                          f"{k/n:.4f}", "true" if 2*k >= n else "false"])
    print(f"{len(ads)} postings, {len(companies)} employers, {len(roles)} roles, "
          f"{len(skills)} skills, {len(links)} observations, {len(edges)} prerequisites")
    return aggregate


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate role_skills.csv")
    args = parser.parse_args()
    expected = build()
    if args.write:
        with OUTPUT.open("w", encoding="utf-8", newline="") as out:
            csv.writer(out, lineterminator="\n").writerows(expected)
    with OUTPUT.open(encoding="utf-8-sig", newline="") as f:
        check(list(csv.reader(f)) == expected, "Stale role_skills.csv. Run again with --write.")
    print(f"Validated {len(expected)-1} role-skill pairs.")
