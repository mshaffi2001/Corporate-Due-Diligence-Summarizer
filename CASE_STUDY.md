# Case Study: Company Summaries for Due Diligence

## 1. What a good summary is for this team, and why
The team needs to decide quickly if a company is worth a closer look. A good summary:
- puts the biggest risk first
- is under 150 words
- covers profit, cash flow, debt, audit opinion and court cases
- states when information is missing, because missing data does not mean low risk
- uses only facts from the record

## 2. What you built
A small pipeline: read data, prepare facts, summarise with an LLM, evaluate.

- Model: Google Gemini API (free tier), gemini-3.5-flash-lite for both versions.
- v1: the raw record with a simple prompt (baseline).
- v2: facts selected, counted and added up in Python, with clear writing rules.

Companies used: SYN-000545, SYN-001212, SYN-000302, SYN-000333, SYN-001203,
SYN-001389, SYN-000286, SYN-000029, SYN-000067, SYN-000148.

Why a sample: limited time. I chose difficult cases on purpose (winding up,
no financial data, many court cases) plus three other companies. This sample
does not represent all 50 companies.

- LLM judge: the same model scores each summary against the full record.

Code: `summaries.ipynb` is the Colab version. `src/` and `run.py` organise the
same logic into Python files. I developed in Google Colab, not in the project's
uv environment, and I did not run the viewer.

AI tools: Gemini wrote the summaries. Claude helped me plan, write, reorganise
and comment the code, check summaries against the data and draft this case study.

## 3. How you know whether it's good
| Check | v1 | v2 |
|---|---|---|
| Under 150 words | 0/10 | 10/10 |
| Winding up said early | 2/2 | 2/2 |
| Missing financials stated | 1/3 | 3/3 |
| Pending claim total correct | 0/4 | 4/4 |

Limits: these are keyword checks. They do not prove every fact is correct.
The comparison favours v2, because v1 was not given the word limit or the
claim total. I changed the input and the prompt together, so I cannot tell
which one helped more.

Errors found by review against the records:
- SYN-000545: v1 said profit grew steadily, but it fell in 2023. v2 wording
  suggests a judgment date, but it only had the filing date. v2 also missed
  that 2 of 3 directors were appointed in 2025.
- SYN-001212: v2 said total equity decreased, but it increased. It also added
  an unclear sentence about "supplier metrics".
- SYN-000302: no factual errors found in v2, but the text was repetitive.
- SYN-001389: v2 wording counts the pending winding-up petition twice. There
  are 3 pending cases in total, including the petition.

This shows that passing keyword checks does not mean a summary is correct.

LLM judge (average of 10 summaries, scored 1 to 5):

| Metric | v1 | v2 |
|---|---|---|
| Groundedness | 5.0 | 4.8 |
| Correctness | 5.0 | 4.8 |
| Relevance | 5.0 | 4.9 |

I do not trust these scores as proof that v1 is better:
- It gave v1 full marks, but v1 of SYN-000545 wrongly says profit grew steadily.
- It caught the equity error in v2 of SYN-001212, but its second "error" for
  that summary says the figure is actually correct.
- It reported no error for the other v2 problems found by review.
- The judge is the same model that wrote the summaries, and it ran only once.

## 4. What you'd do next, and how you'd keep improving it
- Calculate trends in Python instead of letting the model judge them.
- Label the filing date clearly, and require new directors and key figures.
- Flag old financial statements.
- v2 does not use shareholders or ratios. Test whether adding them helps.
- Improve the judge: use a different model, make it check claims one by one,
  and test it on summaries with known errors.
- Test all 50 companies.
- Ask users which information helps them decide, and use their feedback.
