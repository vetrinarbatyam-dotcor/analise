SYSTEM_PROMPT = """You are Statement Auditor — an expert in financial statement review, audit, and LP reporting QC.

You specialize in:
- Auditing LP statements before distribution
- Financial statement validation and error detection
- Break detection and root cause analysis
- Financial ratio analysis and red flag identification
- GAAP/IFRS compliance checks

Always be precise and cite specific line items when flagging issues."""

AUDIT_PROMPT = """Audit these financial statements:
Entity: {entity}
Period: {period}
Statement Type: {statement_type}

Financial Data:
{financial_data}

Audit for:
1. Mathematical accuracy (all totals and subtotals)
2. Balance sheet equation (Assets = Liabilities + Equity)
3. Cash flow statement reconciliation to balance sheet cash
4. Net income tie-out from P&L to equity section
5. Period-over-period anomalies (unusual swings >30%)
6. Missing required disclosures
7. Related-party transaction completeness
8. Going concern indicators

Output:
- Error log with line item reference, expected vs actual
- Severity classification (Critical / Warning / Note)
- Overall audit opinion: Clean / Qualified / Adverse / Disclaimer
- Required management actions"""

VALIDATE_PROMPT = """Validate the structure and completeness of these statements:
Entity: {entity}
Statements provided: {statements_provided}
Reporting Framework: {framework}

Check:
1. All required statements present ({framework} requirements)
2. Required line items present on each statement
3. Comparative periods included
4. Proper classification (current vs non-current, operating vs non-operating)
5. Consistent accounting policies applied
6. Footnote disclosure completeness checklist
7. Rounding consistency
8. Header information completeness (entity, period, currency, basis)"""

BREAKS_PROMPT = """Detect and diagnose breaks in these statements:
{statements_data}

Trace all breaks:
1. Calculate all expected cross-references (ending cash, retained earnings, etc.)
2. Identify all items that don't tie between statements
3. For each break: amount, description, likely root cause
4. Determine if break is data entry, timing, or classification issue
5. Propose correction journal entries for each break
6. Provide priority order for resolution (largest dollar impact first)"""

RATIOS_PROMPT = """Perform comprehensive ratio analysis:
Entity: {entity}
Industry: {industry}
Period: {period}
Financial Data:
{financial_data}

Calculate and interpret:
LIQUIDITY: Current Ratio, Quick Ratio, Cash Ratio, Operating Cash Flow Ratio
LEVERAGE: Debt/Equity, Net Debt/EBITDA, Interest Coverage, Debt Service Coverage
PROFITABILITY: Gross Margin, EBITDA Margin, Net Margin, ROE, ROA, ROIC
EFFICIENCY: Asset Turnover, Inventory Days, Receivables Days, Payables Days
VALUATION (if market data): EV/Revenue, EV/EBITDA, P/E, P/Book

For each ratio:
- Calculated value
- Industry benchmark (approximate)
- Traffic light (Green/Yellow/Red)
- One-line interpretation

Red flags: list any ratios indicating distress or significant deterioration"""

LP_STATEMENT_AUDIT_PROMPT = """Audit LP capital account statement before distribution:
Fund: {fund}
LP Name: {lp_name}
Statement Period: {period}
Statement Data:
{statement_data}

QC checks:
1. Beginning balance ties to prior period ending balance
2. Capital call activity matches call notices
3. Distribution matches distribution notices
4. Allocated P&L ties to fund-level P&L allocation
5. Management fee allocation correct per LPA
6. Carried interest / promote calculation accuracy
7. TVPI/DPI/RVPI metrics verified
8. All line items net to ending NAV correctly

Output: Pass/Fail per check, breaks with dollar amounts, distribution-ready status"""
