"""Send each company to Gemini and save the summaries."""

# Tools: json (data), os (check files), time (wait), Path (file locations).
import json
import os
import time
from pathlib import Path

# Use get_facts() from preprocessing.py.
from preprocessing import get_facts

# The same model is used for v1 and v2, so the comparison is fairer.
MODEL = "gemini-3.5-flash-lite"
# Folder where the summary files are saved.
SUMMARIES = Path(__file__).resolve().parent.parent / "summaries"

# Instructions given to the AI in version 2 only.
RULES = """You write summaries for a team choosing suppliers and partners.
Rules:
- Maximum 150 words.
- Start with the biggest risk. If the company is winding up, say that first.
- Cover profit, cash flow, debt, audit concerns and court cases.
- Say "increased" or "decreased" only if the numbers show it.
- If information is missing, say so. Missing data does not mean low risk.
- Use only the facts below. Do not guess.

Facts:
"""


# PROCESS: version 1 (baseline). Simple request plus the whole record.
def prompt_v1(company):
    return "Summarise this company:\n" + json.dumps(company)


# PROCESS: version 2. Clear rules plus the facts from get_facts().
def prompt_v2(company):
    return RULES + json.dumps(get_facts(company))


# PROCESS: send one prompt to Gemini and return the text answer.
# Input: the Gemini client and the prompt.
def ask(client, prompt):
    # Imported here, so it is only needed when the AI is really called.
    from google.genai import errors

    # Try up to 5 times.
    for attempt in range(5):
        try:
            return client.models.generate_content(model=MODEL, contents=prompt).text
        # 429 = too many requests, 503 = model busy. Other errors stop the program.
        except (errors.ServerError, errors.ClientError) as e:
            if e.code not in (429, 503):  # only retry "busy" errors
                raise
            # Wait longer after each failed try: 20, 40, 60 seconds and so on.
            time.sleep(20 * (attempt + 1))
    # All 5 tries failed.
    raise RuntimeError("Still busy. Run again later.")


# PROCESS: write the summaries for one version.
# Input: version name, prompt function, the 10 companies and the client.
def run(version, make_prompt, sample, client=None):
    """Write summaries/<version>.jsonl, skipping companies already saved."""
    path = SUMMARIES / f"{version}.jsonl"
    # Find which companies already have a saved summary.
    done = set()
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            done = {json.loads(line)["registrationNumber"] for line in f if line.strip()}
    # Go through the companies one by one.
    for company in sample:
        number = company["registrationNumber"]
        # Already saved: skip it, so the AI is not called again.
        if number in done:
            continue
        # Build the prompt and get the summary.
        summary = ask(client, make_prompt(company))
        # Add one line to the file immediately ('a' = append), so work is not lost.
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps({"registrationNumber": number, "summary": summary}) + "\n")
        print("Saved", number)
        # Pause 5 seconds to respect the free limit.
        time.sleep(5)
