"""Use an LLM as a judge: score each summary against the full company record."""

import json
import time

from llm_generator import MODEL, SUMMARIES

METRICS = ["groundedness", "correctness", "relevance"]

# Saved outside summaries/, so the viewer does not treat it as a summary version
RESULTS = SUMMARIES.parent / "evaluation_results" / "judge.jsonl"

# The judge's instructions. The same ones are used for v1 and v2.
JUDGE_PROMPT = """You check a company summary against the company record.
The record is the only source of truth.

Score each item from 1 (very poor) to 5 (no problems):
- groundedness: every claim is supported by the record
- correctness: numbers, counts, dates and trends are right
- relevance: covers what matters when choosing a supplier or partner

Check every trend (increased or decreased) against the yearly figures.
Reply in JSON only:
{"groundedness": 0, "correctness": 0, "relevance": 0, "errors": ["short description"]}
"""


# PROCESS: ask the judge about one summary and return its scores.
# Input: Gemini client, full company record, summary text.
def judge_one(client, company, summary):
    from google.genai import errors

    # Give the judge the FULL record, so it can find what the summary left out
    prompt = f"{JUDGE_PROMPT}\nRECORD:\n{json.dumps(company)}\n\nSUMMARY:\n{summary}"

    for attempt in range(5):
        try:
            # temperature 0 makes the scores more consistent; ask for JSON
            response = client.models.generate_content(
                model=MODEL,
                contents=prompt,
                config={"response_mime_type": "application/json", "temperature": 0},
            )
            result = json.loads(response.text)
            # Accept the answer only if every score is a whole number from 1 to 5
            if all(result.get(m) in [1, 2, 3, 4, 5] for m in METRICS):
                return result
            print("Invalid scores, trying again...")
        except json.JSONDecodeError:
            print("Reply was not JSON, trying again...")
        except (errors.ServerError, errors.ClientError) as e:
            if e.code not in (429, 503):  # only retry "busy" errors
                raise
            print("Busy or rate limited, waiting...")
        time.sleep(20 * (attempt + 1))
    raise RuntimeError("Judge failed 5 times. Run again later.")


# PROCESS: judge all summaries of one version and print the average scores.
# Input: version name, the 10 companies, and the client.
def judge(version, sample, client=None):
    with open(SUMMARIES / f"{version}.jsonl", encoding="utf-8") as f:
        summaries = {r["registrationNumber"]: r["summary"] for r in map(json.loads, f)}

    # Load results already saved, so the same summary is not judged twice
    RESULTS.parent.mkdir(exist_ok=True)
    saved = {}
    if RESULTS.exists():
        with open(RESULTS, encoding="utf-8") as f:
            saved = {(r["version"], r["registrationNumber"]): r for r in map(json.loads, f)}

    rows = []
    for company in sample:
        number = company["registrationNumber"]
        row = saved.get((version, number))
        if row is None:
            result = judge_one(client, company, summaries[number])
            row = {"version": version, "registrationNumber": number, **result}
            with open(RESULTS, "a", encoding="utf-8") as f:
                f.write(json.dumps(row) + "\n")
            time.sleep(5)
        rows.append(row)

    # Show the averages, then every error the judge reported
    print(f"\n{version}")
    for metric in METRICS:
        print(f"  {metric}: {sum(r[metric] for r in rows) / len(rows):.1f} / 5")
    for r in rows:
        if r.get("errors"):
            print(" ", r["registrationNumber"], r["errors"])
