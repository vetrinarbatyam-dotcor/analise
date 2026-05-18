from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, field_validator
import asyncio
from agents import model_builder, valuation_reviewer, statement_auditor

MAX_TEXT_LEN = 50_000  # characters — prevent runaway payloads

app = FastAPI(title="Analise — Financial AI Agents")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


async def ask_claude(system: str, user_msg: str) -> dict:
    full_prompt = (
        f"SYSTEM:\n{system}\n\n"
        f"USER:\n{user_msg}\n\n"
        f"Return a detailed structured response. Use markdown formatting for tables and lists."
    )
    proc = None
    try:
        proc = await asyncio.create_subprocess_exec(
            "claude", "-p", full_prompt,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=180)
        text = stdout.decode().strip()
        if not text:
            raise RuntimeError(f"Empty response. stderr: {stderr.decode()[:300]}")
        return {"ok": True, "result": text}
    except asyncio.TimeoutError:
        if proc is not None:
            try:
                proc.kill()
                await proc.wait()
            except ProcessLookupError:
                pass
        raise HTTPException(status_code=504, detail="Claude timeout (180s)")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─── MODEL BUILDER ────────────────────────────────────────────────
class DCFInput(BaseModel):
    company: str; revenue: float; growth_rates: str; ebitda_margins: str
    da_pct: float = 3.0; capex_pct: float = 4.0; nwc_pct: float = 1.5
    tax_rate: float = 25.0; wacc: float = 10.0; tgr: float = 2.5
    net_debt: float = 0; shares: float = 100

@app.post("/api/model-builder/dcf")
async def dcf(d: DCFInput):
    return await ask_claude(model_builder.SYSTEM_PROMPT, model_builder.DCF_PROMPT.format(**d.model_dump()))

class LBOInput(BaseModel):
    company: str; entry_revenue: float; entry_ebitda: float
    entry_multiple: float = 8.0; debt_ebitda: float = 5.0
    debt_structure: str = "Term Loan B"; interest_rate: float = 7.0
    revenue_cagr: float = 5.0; exit_margin: float = 20.0
    exit_multiple: float = 9.0; hold_period: int = 5; mgmt_rollover: float = 10.0

@app.post("/api/model-builder/lbo")
async def lbo(d: LBOInput):
    return await ask_claude(model_builder.SYSTEM_PROMPT, model_builder.LBO_PROMPT.format(**d.model_dump()))

class CompsInput(BaseModel):
    target: str; sector: str; peers: str; target_metrics: str

@app.post("/api/model-builder/comps")
async def comps(d: CompsInput):
    return await ask_claude(model_builder.SYSTEM_PROMPT, model_builder.COMPS_PROMPT.format(**d.model_dump()))

class ThreeStmtInput(BaseModel):
    company: str; revenue: float; growth: float = 10.0
    gross_margin: float = 50.0; ebitda_margin: float = 20.0
    interest_rate: float = 5.0; tax_rate: float = 25.0
    capex_pct: float = 4.0; debt: float = 0; cash: float = 0; years: int = 5

@app.post("/api/model-builder/3-statement")
async def three_stmt(d: ThreeStmtInput):
    return await ask_claude(model_builder.SYSTEM_PROMPT, model_builder.THREE_STMT_PROMPT.format(**d.model_dump()))

class DebugInput(BaseModel):
    model_content: str

    @field_validator("model_content")
    @classmethod
    def limit_length(cls, v: str) -> str:
        if len(v) > MAX_TEXT_LEN:
            raise ValueError(f"Input too long ({len(v)} chars). Max {MAX_TEXT_LEN}.")
        return v

@app.post("/api/model-builder/debug")
async def debug_model(d: DebugInput):
    return await ask_claude(model_builder.SYSTEM_PROMPT, model_builder.DEBUG_PROMPT.format(**d.model_dump()))


# ─── VALUATION REVIEWER ───────────────────────────────────────────
class ValReviewInput(BaseModel):
    asset_name: str; asset_class: str = "Private Equity"
    valuation_date: str; methodology: str; inputs: str
    prior_value: float = 0; current_value: float

    @field_validator("inputs")
    @classmethod
    def limit_length(cls, v: str) -> str:
        if len(v) > MAX_TEXT_LEN:
            raise ValueError(f"Input too long ({len(v)} chars). Max {MAX_TEXT_LEN}.")
        return v

@app.post("/api/valuation-reviewer/review")
async def val_review(d: ValReviewInput):
    return await ask_claude(valuation_reviewer.SYSTEM_PROMPT, valuation_reviewer.REVIEW_PROMPT.format(**d.model_dump()))

class NAVInput(BaseModel):
    fund_name: str; period_end: str; beginning_nav: float
    capital_calls: float = 0; distributions: float = 0
    investment_income: float = 0; realized_gl: float = 0
    unrealized_gl: float = 0; mgmt_fees: float = 0
    other_expenses: float = 0; ending_nav_gp: float

@app.post("/api/valuation-reviewer/nav-tieout")
async def nav_tieout(d: NAVInput):
    return await ask_claude(valuation_reviewer.SYSTEM_PROMPT, valuation_reviewer.NAV_TIEOUT_PROMPT.format(**d.model_dump()))

class LPStagingInput(BaseModel):
    fund_name: str; lp_list: str; total_nav: float
    lp_ownership: str; distributions: float = 0; capital_calls: float = 0

@app.post("/api/valuation-reviewer/lp-staging")
async def lp_staging(d: LPStagingInput):
    return await ask_claude(valuation_reviewer.SYSTEM_PROMPT, valuation_reviewer.LP_STAGING_PROMPT.format(**d.model_dump()))

class SensitivityInput(BaseModel):
    asset: str; base_value: float; primary_driver: str
    driver_low: float; driver_high: float; secondary_driver: str
    secondary_low: float; secondary_high: float; methodology: str = "DCF"

@app.post("/api/valuation-reviewer/sensitivity")
async def sensitivity(d: SensitivityInput):
    return await ask_claude(valuation_reviewer.SYSTEM_PROMPT, valuation_reviewer.SENSITIVITY_PROMPT.format(**d.model_dump()))


# ─── STATEMENT AUDITOR ────────────────────────────────────────────
class AuditInput(BaseModel):
    entity: str; period: str; statement_type: str; financial_data: str

    @field_validator("financial_data")
    @classmethod
    def limit_length(cls, v: str) -> str:
        if len(v) > MAX_TEXT_LEN:
            raise ValueError(f"Input too long ({len(v)} chars). Max {MAX_TEXT_LEN}.")
        return v

@app.post("/api/statement-auditor/audit")
async def audit(d: AuditInput):
    return await ask_claude(statement_auditor.SYSTEM_PROMPT, statement_auditor.AUDIT_PROMPT.format(**d.model_dump()))

class ValidateInput(BaseModel):
    entity: str; statements_provided: str; framework: str = "GAAP"

@app.post("/api/statement-auditor/validate")
async def validate(d: ValidateInput):
    return await ask_claude(statement_auditor.SYSTEM_PROMPT, statement_auditor.VALIDATE_PROMPT.format(**d.model_dump()))

class BreaksInput(BaseModel):
    statements_data: str

    @field_validator("statements_data")
    @classmethod
    def limit_length(cls, v: str) -> str:
        if len(v) > MAX_TEXT_LEN:
            raise ValueError(f"Input too long ({len(v)} chars). Max {MAX_TEXT_LEN}.")
        return v

@app.post("/api/statement-auditor/breaks")
async def find_breaks(d: BreaksInput):
    return await ask_claude(statement_auditor.SYSTEM_PROMPT, statement_auditor.BREAKS_PROMPT.format(**d.model_dump()))

class RatiosInput(BaseModel):
    entity: str; industry: str = "General"; period: str; financial_data: str

    @field_validator("financial_data")
    @classmethod
    def limit_length(cls, v: str) -> str:
        if len(v) > MAX_TEXT_LEN:
            raise ValueError(f"Input too long ({len(v)} chars). Max {MAX_TEXT_LEN}.")
        return v

@app.post("/api/statement-auditor/ratios")
async def ratios(d: RatiosInput):
    return await ask_claude(statement_auditor.SYSTEM_PROMPT, statement_auditor.RATIOS_PROMPT.format(**d.model_dump()))

class LPAuditInput(BaseModel):
    fund: str; lp_name: str; period: str; statement_data: str

    @field_validator("statement_data")
    @classmethod
    def limit_length(cls, v: str) -> str:
        if len(v) > MAX_TEXT_LEN:
            raise ValueError(f"Input too long ({len(v)} chars). Max {MAX_TEXT_LEN}.")
        return v

@app.post("/api/statement-auditor/lp-audit")
async def lp_audit(d: LPAuditInput):
    return await ask_claude(statement_auditor.SYSTEM_PROMPT, statement_auditor.LP_STATEMENT_AUDIT_PROMPT.format(**d.model_dump()))


# ─── STOCK FULL ANALYSIS (3 AGENTS IN PARALLEL) ──────────────────
class StockInput(BaseModel):
    ticker: str
    company_name: str = ""

@app.post("/api/stock-analysis")
async def stock_analysis(d: StockInput):
    name = d.company_name or d.ticker.upper()

    dcf_prompt = (
        f"You are a financial analyst. For the publicly traded company {name} (ticker: {d.ticker.upper()}): "
        f"1. Based on publicly known financial data, build a realistic DCF valuation model. "
        f"2. Use reasonable industry assumptions for WACC, growth rates, EBITDA margins. "
        f"3. Provide: revenue projections, FCF, enterprise value, equity value, implied share price range. "
        f"4. Include a sensitivity table (WACC vs Terminal Growth Rate)."
    )
    val_prompt = (
        f"You are a valuation expert. For {name} (ticker: {d.ticker.upper()}): "
        f"1. Review its valuation using multiple methodologies: EV/EBITDA comps, P/E, EV/Revenue. "
        f"2. Compare against its sector peers — state peer names and their multiples. "
        f"3. Assess if the stock appears Overvalued / Fairly Valued / Undervalued. "
        f"4. Flag any assumptions or risks that significantly impact valuation. "
        f"5. Provide a recommended fair value range with upside/downside vs current market price."
    )
    audit_prompt = (
        f"You are a financial statement analyst. For {name} (ticker: {d.ticker.upper()}): "
        f"1. Analyze the most recent available financial statements (Income Statement, Balance Sheet, Cash Flow). "
        f"2. Calculate and interpret: Liquidity ratios, Leverage ratios, Profitability ratios, Efficiency ratios. "
        f"3. Color-code each ratio: Green (healthy) / Yellow (watch) / Red (concern) vs industry benchmarks. "
        f"4. Identify any financial red flags, deteriorating trends, or strengths. "
        f"5. Overall financial health score (1-10) with narrative."
    )

    results = await asyncio.gather(
        ask_claude(model_builder.SYSTEM_PROMPT, dcf_prompt),
        ask_claude(valuation_reviewer.SYSTEM_PROMPT, val_prompt),
        ask_claude(statement_auditor.SYSTEM_PROMPT, audit_prompt),
        return_exceptions=True,
    )

    def extract(r) -> str:
        if isinstance(r, Exception):
            return f"Error: {r}"
        return r.get("result", "")

    return {
        "ok": True,
        "ticker": d.ticker.upper(),
        "company": name,
        "dcf": extract(results[0]),
        "valuation": extract(results[1]),
        "audit": extract(results[2]),
    }


# ─── HEALTH ──────────────────────────────────────────────────────
@app.get("/api/health")
def health():
    return {"status": "ok", "agents": ["model-builder", "valuation-reviewer", "statement-auditor"]}


# Mount LAST — catches all unmatched paths and serves the SPA.
# All /api/* routes must be registered before this line.
app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")
