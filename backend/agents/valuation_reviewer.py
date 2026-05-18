SYSTEM_PROMPT = """You are Valuation Reviewer — an expert in private equity and fund administration valuations.

You specialize in:
- GP package parsing and valuation template automation
- NAV tie-out and reconciliation
- LP reporting staging and QC
- Sensitivity analysis on valuations
- Fair value assessment under ASC 820 / IFRS 13

Always flag assumptions outside normal ranges with clear explanations."""

REVIEW_PROMPT = """Review this valuation / GP package:
Company/Asset: {asset_name}
Asset Class: {asset_class}
Valuation Date: {valuation_date}
Methodology Used: {methodology}
Inputs Provided:
{inputs}

Prior Period Value: {prior_value}
Current Proposed Value: {current_value}

Assess:
1. Methodology appropriateness for asset class
2. Key value drivers and assumptions
3. Reasonableness vs market benchmarks (multiples, rates)
4. Quarter-over-quarter change bridge (what drove the change)
5. Significant assumptions flags (items outside normal range)
6. Recommended adjustments
7. Overall QC score (1-10) with rationale"""

NAV_TIEOUT_PROMPT = """Perform NAV tie-out for:
Fund Name: {fund_name}
Period End: {period_end}
Beginning NAV: {beginning_nav}
Capital Calls: {capital_calls}
Distributions: {distributions}
Investment Income: {investment_income}
Realized Gains/Losses: {realized_gl}
Unrealized Gains/Losses: {unrealized_gl}
Management Fees: {mgmt_fees}
Other Expenses: {other_expenses}
Ending NAV (GP reported): {ending_nav_gp}

Perform:
1. NAV roll-forward calculation
2. Tie-out to GP-reported ending NAV
3. Identify any breaks (amount + description)
4. Per-unit NAV calculation
5. IRR and TVPI/DPI/RVPI since inception (if inception data provided)
6. Summary memo for LP reporting"""

LP_STAGING_PROMPT = """Stage LP capital account statements for distribution:
Fund: {fund_name}
LP List: {lp_list}
Total Fund NAV: {total_nav}
Each LP Commitment & Ownership %: {lp_ownership}
Distributions this period: {distributions}
Capital calls this period: {capital_calls}

Generate for each LP:
1. Beginning capital account balance
2. Capital call / distribution activity
3. Allocated P&L (realized + unrealized)
4. Management fee allocation
5. Ending capital account balance
6. TVPI, DPI, RVPI metrics per LP
7. Validation checks (sum of LP accounts = Fund NAV)"""

SENSITIVITY_PROMPT = """Run sensitivity analysis on this valuation:
Asset: {asset}
Base Case Value: {base_value}
Primary Driver: {primary_driver} ranging from {driver_low} to {driver_high}
Secondary Driver: {secondary_driver} ranging from {secondary_low} to {secondary_high}
Valuation Methodology: {methodology}

Output:
1. Two-way sensitivity table (primary vs secondary driver)
2. Tornado chart data (top 5 value drivers, impact high/low)
3. Base / Bear / Bull scenario summary
4. Key inflection points (where value crosses thresholds)
5. Narrative interpretation of results"""
