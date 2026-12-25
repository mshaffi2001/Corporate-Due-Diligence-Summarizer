"""Select, count and add up the important facts."""


# PROCESS: turn one long company record into a short list of facts.
# Python does the counting and adding here, so the AI does not have to.
# Input: one company. Output: a dictionary of facts.
def get_facts(company):
    # Shortcuts to three parts of the record.
    profile = company["profile"]
    cases = company["litigation"]["cases"]
    directors = company["relationships"]["directors"]

    # 1. Financial numbers for each year
    # Make one small record per year.
    financial_years = []
    for year in company["financials"]["years"]:
        # The money figures for this year (in RM).
        money = year["statements"]
        # Keep the audit opinion and seven figures. .get() gives None if one is missing.
        financial_years.append({
            "year": year["financialYear"],
            "audit_opinion": year["audit"]["opinion"],
            "revenue": money.get("revenue"),
            "profitAfterTax": money.get("profitAfterTax"),
            "operatingCashFlow": money.get("operatingCashFlow"),
            "cash": money.get("cash"),
            "borrowings": money.get("borrowings"),
            "totalLiabilities": money.get("totalLiabilities"),
            "totalEquity": money.get("totalEquity"),
        })

    # 2. Court cases where the company is being sued
    # Start the counters at zero.
    pending_count = 0
    pending_amount = 0
    winding_up = []
    # Check every court case.
    for case in cases:
        # Skip cases where the company is not the one being sued.
        if case["role"] != "defendant":
            continue
        # Pending = not finished. Count it and add its claim (0 if empty).
        if case["status"] == "Pending":
            pending_count = pending_count + 1
            pending_amount = pending_amount + (case["claimAmount"] or 0)
        # A winding-up petition asks the court to close the company, so keep its details.
        # Note: 'filed' is the filing date, not the judgment date.
        if case["caseType"] == "Winding-up petition":
            winding_up.append({"status": case["status"], "filed": case["filedOn"]})

    # 3. Directors who joined in 2025
    # Count directors whose appointment date starts with 2025.
    new_directors = 0
    for director in directors:
        if director["appointedOn"].startswith("2025"):
            new_directors = new_directors + 1

    # Send back only the selected facts. Shareholders and ratios are not included.
    return {
        "name": profile["companyName"],
        "status": profile["status"],
        "business": profile["natureOfBusiness"],
        "financial_years": financial_years,
        "total_court_cases": len(cases),
        "pending_cases_as_defendant": pending_count,
        "pending_claims_RM": pending_amount,
        "winding_up_petitions": winding_up,
        "directors_total": len(directors),
        "directors_appointed_in_2025": new_directors,
    }
