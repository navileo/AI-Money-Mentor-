import google.generativeai as genai
import os
from dotenv import load_dotenv
from typing import Dict
import asyncio

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
# Using gemini-2.0-flash-lite as it is available in the current environment and may have better rate limits
model = genai.GenerativeModel("gemini-2.0-flash-lite")

def build_portfolio_prompt(summary: Dict, health_score: Dict = None) -> str:
    funds_text = "\n".join([
        f"  - {f['name']}: ₹{f['current_value']:,.0f} (XIRR: {f['xirr']}%)"
        for f in summary["funds"]
    ])

    overlap_text = ""
    if summary["overlap_pairs"]:
        overlap_text = "\nOverlapping fund pairs detected:\n" + "\n".join([
            f"  - {p['fund_a']} and {p['fund_b']} ({p['overlap_note']})"
            for p in summary["overlap_pairs"]
        ])

    expensive_funds = [e for e in summary["expense_analysis"] if e["flag"]]
    expense_text = ""
    if expensive_funds:
        expense_text = "\nHigh-expense regular plan funds:\n" + "\n".join([
            f"  - {e['fund_name']} (est. {e['estimated_expense_ratio']}% p.a., costing ₹{e['annual_cost_rs']:,.0f}/year)"
            for e in expensive_funds
        ])

    health_text = ""
    if health_score:
        health_text = f"""
User's Money Health Score: {health_score.get('total_score', 'N/A')}/100
Weak areas: {', '.join(health_score.get('weak_dimensions', []))}
"""

    prompt = f"""You are an expert Indian mutual fund advisor. Analyse this portfolio and give a clear, actionable rebalancing recommendation.

Portfolio summary:
- Total invested: ₹{summary['total_invested']:,.0f}
- Current value: ₹{summary['total_current_value']:,.0f}
- Absolute return: {summary['absolute_return_pct']}%
- XIRR (annualised return): {summary['xirr_pct']}%
- Number of funds: {summary['num_funds']}
- Total annual expense drag: ₹{summary['total_annual_expense_drag_rs']:,.0f}

Individual fund breakdown:
{funds_text}
{overlap_text}
{expense_text}
{health_text}

Give your response in this exact structure:
1. OVERALL ASSESSMENT (2–3 sentences on portfolio health)
2. TOP 3 ISSUES (bullet points — be specific, name the funds)
3. RECOMMENDED ACTIONS (numbered list — specific steps the investor should take)
4. FUNDS TO EXIT (if any — explain why briefly)
5. FUNDS TO ADD (suggest 1–2 fund categories missing from this portfolio)

Use plain English. Avoid jargon. All amounts in Indian Rupees. Keep total response under 400 words.
"""
    return prompt


async def get_ai_recommendation(summary: Dict, health_score: Dict = None, retries: int = 3) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or "paste_your_key_here" in api_key:
        return "AI recommendation unavailable: Please add a valid GEMINI_API_KEY in backend/.env"

    prompt = build_portfolio_prompt(summary, health_score)
    
    for attempt in range(retries):
        try:
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            error_msg = str(e)
            if "400" in error_msg and "API key not valid" in error_msg:
                 return "AI recommendation unavailable: Invalid API Key. Please get a new key from https://aistudio.google.com/app/apikey and update backend/.env"
            elif "429" in error_msg:
                 if attempt < retries - 1:
                     await asyncio.sleep(18) # Wait for rate limit to reset
                     continue
                 return "AI recommendation unavailable: Rate limit exceeded. Please try again later."
            return f"AI recommendation unavailable: {error_msg}"
    
    return "AI recommendation unavailable: Rate limit exceeded after retries."


def compute_health_score(answers: Dict) -> Dict:
    """
    Score the user across 6 financial health dimensions.
    Each dimension scored 0–17 points (total = 100 approx).
    """
    scores = {}
    weak = []

    # 1. Emergency fund (0–17)
    ef = answers.get("emergency_months", 0)
    scores["emergency_fund"] = min(17, int(ef) * 2)
    if scores["emergency_fund"] < 10:
        weak.append("Emergency fund")

    # 2. Insurance coverage (0–17)
    has_term = answers.get("has_term_insurance", False)
    has_health = answers.get("has_health_insurance", False)
    scores["insurance"] = (9 if has_term else 0) + (8 if has_health else 0)
    if scores["insurance"] < 10:
        weak.append("Insurance coverage")

    # 3. Investment diversification (0–17)
    asset_classes = answers.get("num_asset_classes", 1)
    scores["diversification"] = min(17, int(asset_classes) * 4)
    if scores["diversification"] < 10:
        weak.append("Diversification")

    # 4. Debt health (0–17)
    emi_ratio = answers.get("emi_to_income_pct", 50)
    scores["debt_health"] = max(0, 17 - int(emi_ratio) // 3)
    if scores["debt_health"] < 10:
        weak.append("Debt health")

    # 5. Tax efficiency (0–16)
    uses_80c = answers.get("uses_80c", False)
    uses_nps = answers.get("uses_nps", False)
    scores["tax_efficiency"] = (8 if uses_80c else 0) + (8 if uses_nps else 0)
    if scores["tax_efficiency"] < 8:
        weak.append("Tax efficiency")

    # 6. Retirement readiness (0–16)
    age = answers.get("age", 30)
    has_retirement_fund = answers.get("has_retirement_fund", False)
    scores["retirement"] = (10 if has_retirement_fund else 0) + (6 if int(age) < 35 else 2)
    if scores["retirement"] < 8:
        weak.append("Retirement readiness")

    total = sum(scores.values())

    return {
        "total_score": total,
        "dimension_scores": scores,
        "weak_dimensions": weak,
        "grade": "A" if total >= 80 else "B" if total >= 60 else "C" if total >= 40 else "D"
    }
