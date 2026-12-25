"""Run the whole pipeline: read data, summarise, evaluate."""

import os
import sys

sys.path.append("src")  # so Python can find the files in src/

from data_loader import load_companies, pick_sample
from evaluation import check
from llm_generator import prompt_v1, prompt_v2, run

sample = pick_sample(load_companies())

# A Gemini client is only needed if some summaries are not saved yet
client = None
key = os.environ.get("GEMINI_API_KEY")
if key:
    from google import genai

    client = genai.Client(api_key=key)

run("v1", prompt_v1, sample, client)
run("v2", prompt_v2, sample, client)

check("v1", sample)
check("v2", sample)
