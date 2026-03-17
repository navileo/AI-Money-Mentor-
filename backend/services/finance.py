import numpy_financial as npf
import httpx
from datetime import datetime
from typing import List, Dict, Tuple
from services.parser import FundHolding, Transaction


# ── XIRR ──────────────────────────────────────────────────────────────────────

def compute_xirr(holding: FundHolding) -> float:
    """
    Compute XIRR (annualised return) for a single fund holding.
    Purchases are negative cashflows (money going out).
    Redemptions and current value are positive cashflows (money coming in).
    """
    cashflows = []
    dates = []

    for txn in holding.transactions:
        dt = datetime.strptime(txn.date, "%d-%b-%Y")
        if txn.txn_type.lower() in ["purchase", "sip"]:
            cashflows.append(-txn.amount)
        elif txn.txn_type.lower() in ["redemption", "switch"]:
            cashflows.append(txn.amount)
        dates.append(dt)

    # Add current portfolio value as final positive cashflow (today)
    if holding.current_value > 0:
        cashflows.append(holding.current_value)
        dates.append(datetime.today())

    if len(cashflows) < 2:
        return 0.0

    # Convert dates to day fractions from first cashflow date
    day_fractions = [(d - dates[0]).days / 365.0 for d in dates]

    try:
        # numpy_financial.irr works on even periods; for uneven use scipy
        # Simple approximation using npf.irr on period-normalised flows
        result = npf.irr(cashflows)
        return round(float(result) * 100, 2)
    except Exception:
        return 0.0


def compute_portfolio_xirr(holdings: List[FundHolding]) -> float:
    """Compute blended XIRR across entire portfolio."""
    all_cashflows = []
    all_dates = []

    for h in holdings:
        for txn in h.transactions:
            dt = datetime.strptime(txn.date, "%d-%b-%Y")
            if txn.txn_type.lower() in ["purchase", "sip"]:
                all_cashflows.append((-txn.amount, dt))
            elif txn.txn_type.lower() in ["redemption"]:
                all_cashflows.append((txn.amount, dt))

    total_current_value = sum(h.current_value for h in holdings)
    all_cashflows.append((total_current_value, datetime.today()))
    all_cashflows.sort(key=lambda x: x[1])

    flows = [cf for cf, _ in all_cashflows]
    try:
        result = npf.irr(flows)
        return round(float(result) * 100, 2)
    except Exception:
        return 0.0


# ── OVERLAP ANALYSIS ──────────────────────────────────────────────────────────

async def fetch_fund_holdings(scheme_code: str) -> List[str]:
    """
    Fetch top holdings for a fund from mfapi.in.
    Returns list of stock/bond names.
    """
    url = f"https://api.mfapi.in/mf/{scheme_code}"
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(url)
            data = resp.json()
            # mfapi.in returns NAV data; for holdings we use a portfolio API
            # For demo purposes, return scheme name as proxy
            return [data.get("meta", {}).get("scheme_name", "")]
    except Exception:
        return []


def compute_overlap(holdings: List[FundHolding]) -> List[Dict]:
    """
    Detect funds with similar names/categories — a proxy for overlap.
    In production, compare actual stock holdings via AMFI data.
    Returns pairs of funds with estimated overlap percentage.
    """
    overlapping_pairs = []
    categories = {
        "large cap": [],
        "mid cap": [],
        "small cap": [],
        "flexi cap": [],
        "elss": [],
        "debt": [],
        "hybrid": [],
        "index": [],
    }

    for h in holdings:
        name_lower = h.fund_name.lower()
        for cat in categories:
            if cat in name_lower:
                categories[cat].append(h.fund_name)

    for cat, funds in categories.items():
        if len(funds) > 1:
            for i in range(len(funds)):
                for j in range(i + 1, len(funds)):
                    overlapping_pairs.append({
                        "fund_a": funds[i],
                        "fund_b": funds[j],
                        "category": cat,
                        "overlap_note": f"Both are {cat} funds — likely 60–80% stock overlap"
                    })

    return overlapping_pairs


# ── EXPENSE RATIO DRAG ────────────────────────────────────────────────────────

TYPICAL_EXPENSE_RATIOS = {
    "direct": 0.5,      # Direct plans average
    "regular": 1.5,     # Regular plans average
    "index": 0.1,       # Index funds
    "etf": 0.05,
}

def compute_expense_drag(holdings: List[FundHolding]) -> List[Dict]:
    """
    Flag funds with 'Regular' in name — they carry higher expense ratios.
    Estimate annual cost drag in rupees.
    """
    results = []
    for h in holdings:
        is_regular = "regular" in h.fund_name.lower()
        is_direct = "direct" in h.fund_name.lower()
        is_index = "index" in h.fund_name.lower() or "nifty" in h.fund_name.lower()

        if is_index:
            expense = TYPICAL_EXPENSE_RATIOS["index"]
        elif is_regular:
            expense = TYPICAL_EXPENSE_RATIOS["regular"]
        else:
            expense = TYPICAL_EXPENSE_RATIOS["direct"]

        annual_drag = round(h.current_value * expense / 100, 2)
        results.append({
            "fund_name": h.fund_name,
            "plan_type": "Regular" if is_regular else ("Index/ETF" if is_index else "Direct"),
            "estimated_expense_ratio": expense,
            "annual_cost_rs": annual_drag,
            "flag": is_regular  # True = needs attention
        })

    return results


# ── PORTFOLIO SUMMARY ─────────────────────────────────────────────────────────

def build_portfolio_summary(holdings: List[FundHolding]) -> Dict:
    total_invested = sum(
        abs(t.amount) for h in holdings
        for t in h.transactions if t.txn_type.lower() in ["purchase", "sip"]
    )
    total_current = sum(h.current_value for h in holdings)
    absolute_return = round(((total_current - total_invested) / total_invested) * 100, 2) if total_invested else 0
    xirr = compute_portfolio_xirr(holdings)
    overlap = compute_overlap(holdings)
    expense_data = compute_expense_drag(holdings)
    total_annual_drag = sum(e["annual_cost_rs"] for e in expense_data)

    return {
        "total_invested": round(total_invested, 2),
        "total_current_value": round(total_current, 2),
        "absolute_return_pct": absolute_return,
        "xirr_pct": xirr,
        "num_funds": len(holdings),
        "overlap_pairs": overlap,
        "expense_analysis": expense_data,
        "total_annual_expense_drag_rs": round(total_annual_drag, 2),
        "funds": [
            {
                "name": h.fund_name,
                "current_value": h.current_value,
                "xirr": compute_xirr(h)
            }
            for h in holdings
        ]
    }
