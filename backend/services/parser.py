import pdfplumber
import re
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class Transaction:
    fund_name: str
    date: str
    txn_type: str        # "Purchase", "Redemption", "Dividend"
    amount: float
    units: float
    nav: float
    balance_units: float


@dataclass
class FundHolding:
    fund_name: str
    isin: Optional[str]
    current_units: float
    current_nav: float
    current_value: float
    transactions: List[Transaction] = field(default_factory=list)


def parse_cams_pdf(file_path: str) -> List[FundHolding]:
    holdings = []
    current_fund = None
    current_transactions = []
    current_isin = None

    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if not text:
                continue

            for line in text.split("\n"):
                line = line.strip()
                if not line:
                    continue

                # Detect new fund section — CAMS fund headers are usually
                # in the format "Scheme Name (ISIN: INF...)"
                fund_match = re.match(
                    r"^(.+?(?:Fund|Scheme|Plan|Option|Growth|IDCW).+?)\s*"
                    r"(?:\(ISIN[:\s]*([A-Z0-9]+)\))?$",
                    line, re.IGNORECASE
                )
                if fund_match and not re.search(r"\d{2}[-/]\w{3}[-/]\d{4}", line):
                    # Save previous fund before starting new one
                    if current_fund and current_transactions:
                        holdings.append(FundHolding(
                            fund_name=current_fund,
                            isin=current_isin,
                            current_units=0,
                            current_nav=0,
                            current_value=0,
                            transactions=current_transactions
                        ))
                    current_fund = fund_match.group(1).strip()
                    current_isin = fund_match.group(2)
                    current_transactions = []
                    continue

                # Detect transaction rows — format: DD-Mon-YYYY  type  amount  units  nav  balance
                txn_match = re.match(
                    r"(\d{2}-\w{3}-\d{4})\s+"
                    r"(Purchase|Redemption|Dividend|SIP|Switch|Bonus)\s+"
                    r"([\d,]+\.?\d*)\s+"
                    r"([\d,]+\.?\d*)\s+"
                    r"([\d,]+\.?\d*)\s+"
                    r"([\d,]+\.?\d*)",
                    line, re.IGNORECASE
                )
                if txn_match and current_fund:
                    date, txn_type, amount, units, nav, balance = txn_match.groups()
                    current_transactions.append(Transaction(
                        fund_name=current_fund,
                        date=date,
                        txn_type=txn_type,
                        amount=float(amount.replace(",", "")),
                        units=float(units.replace(",", "")),
                        nav=float(nav.replace(",", "")),
                        balance_units=float(balance.replace(",", ""))
                    ))

                # Detect closing balance line — "Closing Balance: X units  NAV: Y  Value: Z"
                closing_match = re.match(
                    r"Closing Balance.*?([\d,]+\.?\d*)\s+units.*?NAV.*?([\d,]+\.?\d*)"
                    r".*?Value.*?([\d,]+\.?\d*)",
                    line, re.IGNORECASE
                )
                if closing_match and holdings:
                    units_val, nav_val, value_val = closing_match.groups()
                    holdings[-1].current_units = float(units_val.replace(",", ""))
                    holdings[-1].current_nav = float(nav_val.replace(",", ""))
                    holdings[-1].current_value = float(value_val.replace(",", ""))

    # Save last fund
    if current_fund and current_transactions:
        holdings.append(FundHolding(
            fund_name=current_fund,
            isin=current_isin,
            current_units=0,
            current_nav=0,
            current_value=0,
            transactions=current_transactions
        ))

    return holdings
