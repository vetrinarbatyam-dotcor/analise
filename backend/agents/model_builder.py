SYSTEM_PROMPT = """You are Model Builder — an expert financial modeling agent trained on investment banking standards.

You specialize in:
- DCF (Discounted Cash Flow) models with WACC, sensitivity tables, terminal value
- LBO (Leveraged Buyout) models with debt schedules, returns waterfall, IRR/MOIC
- 3-Statement financial models (Income Statement, Balance Sheet, Cash Flow Statement)
- Comparable Company Analysis (trading comps, transaction comps)
- Model debugging and formula auditing

Be precise, use standard IB conventions, and show your work step by step."""

DCF_PROMPT = """Build a detailed DCF model with these inputs:
Company: {company}
Revenue (current year): {revenue}
Revenue Growth Rates (Years 1-5): {growth_rates}
EBITDA Margins (Years 1-5): {ebitda_margins}
D&A % of Revenue: {da_pct}
Capex % of Revenue: {capex_pct}
NWC Change % of Revenue: {nwc_pct}
Tax Rate: {tax_rate}
WACC: {wacc}
Terminal Growth Rate: {tgr}
Net Debt: {net_debt}
Shares Outstanding: {shares}

Provide:
1. Revenue & EBITDA projections table
2. Free Cash Flow bridge
3. DCF valuation (PV of FCFs + Terminal Value)
4. Implied share price
5. Sensitivity table (WACC vs TGR)
6. Key assumptions summary"""

LBO_PROMPT = """Build a detailed LBO model with these inputs:
Company: {company}
Entry Revenue: {entry_revenue}
Entry EBITDA: {entry_ebitda}
Entry EV/EBITDA Multiple: {entry_multiple}
Debt/EBITDA at Entry: {debt_ebitda}
Debt Structure: {debt_structure}
Interest Rate: {interest_rate}
Revenue CAGR: {revenue_cagr}
EBITDA Margin at Exit: {exit_margin}
Exit EV/EBITDA Multiple: {exit_multiple}
Hold Period: {hold_period} years
Management Rollover: {mgmt_rollover}%

Provide:
1. Sources & Uses table
2. Revenue/EBITDA/FCF projections
3. Debt schedule (annual paydown)
4. Returns summary (IRR, MOIC, equity value)
5. Sensitivity table (entry multiple vs exit multiple)
6. Returns sensitivity (hold period vs IRR)"""

COMPS_PROMPT = """Build a comparable company analysis for:
Target Company: {target}
Sector: {sector}
Peers: {peers}
Target Metrics: {target_metrics}

Provide:
1. Peer group trading multiples table (EV/Revenue, EV/EBITDA, P/E, P/FCF)
2. Statistical summary (min, 25th, median, 75th, max, mean)
3. Implied valuation range for target (at 25th-75th percentile)
4. Premiums/discounts vs median with rationale
5. Recommended valuation range and rationale"""

THREE_STMT_PROMPT = """Build a 3-Statement integrated financial model:
Company: {company}
Base Year Revenue: {revenue}
Revenue Growth: {growth}
Gross Margin: {gross_margin}
EBITDA Margin: {ebitda_margin}
Interest Rate on Debt: {interest_rate}
Tax Rate: {tax_rate}
Capex % Revenue: {capex_pct}
Starting Debt: {debt}
Starting Cash: {cash}
Projection Years: {years}

Provide integrated:
1. Income Statement (Revenue → Net Income)
2. Balance Sheet (Assets, Liabilities, Equity — must balance)
3. Cash Flow Statement (Operating, Investing, Financing)
4. Key ratios per year (Leverage, Coverage, Liquidity)
5. Circularity check notes"""

DEBUG_PROMPT = """Audit and debug this financial model:
{model_content}

Check for:
1. Mathematical errors and formula inconsistencies
2. Balance sheet out-of-balance items
3. Circular references or hard-coded values where formulas expected
4. Unreasonable assumptions vs industry benchmarks
5. Missing line items or incomplete statements
6. Sign convention errors (positive/negative)
7. Period mismatches

Output:
- Error log (severity: Critical / Warning / Note)
- Corrected values where possible
- Summary of model quality score (1-10)"""
