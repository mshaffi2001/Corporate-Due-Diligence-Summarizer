"""Read the company data and choose the sample."""

# json turns text into Python data. Path helps to find files.
import json
from pathlib import Path

# Location of the data file: go up from src/ to the project, then into data/.
DATA = Path(__file__).resolve().parent.parent / "data" / "companies.jsonl"


# PROCESS: read all companies.
# Input: none. Output: a list of 50 companies (each one is a dictionary).
def load_companies():
    # Open the file. Each non-empty line is one company, so convert line by line.
    with open(DATA, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


# PROCESS: choose which 10 companies to summarise.
# Input: all companies. Output: a list of 10, including difficult cases.
def pick_sample(companies):
    """Choose 10 companies, including difficult cases."""
    # Start with an empty list and fill it step by step.
    sample = []

    # Helper: take up to n companies from a group and add them to the sample.
    def pick(group, n):
        # Ignore companies already chosen, so there are no duplicates.
        new = [c for c in group if c not in sample]
        # Add only the first n of them.
        sample.extend(new[:n])

    # 1) Two companies that are winding up (closing down).
    pick([c for c in companies if c["profile"]["status"] == "Winding up"], 2)
    # 2) Three companies with no financial data.
    pick([c for c in companies if len(c["financials"]["years"]) == 0], 3)
    # 3) Two more with the most court cases (sorted from most to least).
    pick(sorted(companies, key=lambda c: len(c["litigation"]["cases"]), reverse=True), 2)
    # 4) Fill the remaining places with the next companies in the file.
    pick(companies, 10 - len(sample))
    return sample
