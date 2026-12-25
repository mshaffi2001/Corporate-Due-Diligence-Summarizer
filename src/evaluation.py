"""Rough keyword checks on the saved summaries."""

# json reads the saved summary files.
import json

# Reuse the folder location and get_facts().
from llm_generator import SUMMARIES
from preprocessing import get_facts


# PROCESS: score one version with four simple keyword checks.
# Input: version name and the 10 companies. Output: printed scores.
def check(version, sample):
    # Load the summaries into a dictionary: company ID -> summary text.
    rows = {}
    with open(SUMMARIES / f"{version}.jsonl", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            rows[r["registrationNumber"]] = r["summary"]
    # One list per check. Each gets True (pass) or False (fail).
    results = {"under 150 words": [], "winding up said early": [],
               "missing financials stated": [], "pending total correct": []}
    # Check every company.
    for c in sample:
        # Use lowercase so that capital letters do not matter.
        text = rows[c["registrationNumber"]].lower()
        facts = get_facts(c)
        # Check 1: count the words.
        results["under 150 words"].append(len(text.split()) <= 150)
        # Check 2: for closing companies, is 'winding up' in the first 200 characters?
        if facts["status"] == "Winding up":
            results["winding up said early"].append("winding up" in text[:200])
        # Check 3: for companies with no financials, does the summary say so?
        if not facts["financial_years"]:
            words = ["missing", "no financial", "not available", "unavailable", "not provided"]
            results["missing financials stated"].append(any(w in text for w in words))
        # Check 4: if money is claimed in pending cases, is the total written?
        total = facts["pending_claims_RM"]
        if total:
            # Remove commas, then look for the full number or the amount in millions.
            plain = text.replace(",", "")
            results["pending total correct"].append(str(int(total)) in plain or f"{total/1e6:.2f}" in plain)
    # Print passes / number of companies the check applies to.
    print(version)
    for name, r in results.items():
        print(f"  {name}: {sum(r)}/{len(r)}")
