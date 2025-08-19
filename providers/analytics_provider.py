import os
import json
from typing import List, Dict, Any, Optional
from statistics import median
from .base_provider import BaseProvider
from .alphavantage_provider import AlphaVantageProvider
from .robinhood_provider import RobinhoodProvider


class ValuationError(RuntimeError):
    pass


class AnalyticsProvider(BaseProvider):
    """Analytics provider for high-level analytical functions that aggregate data from multiple sources"""
    
    def __init__(self):
        self.authenticated = False
        # Initialize available data providers
        self.av_provider = AlphaVantageProvider()
        self.rh_provider = RobinhoodProvider()
        self.available_providers = {
            'alphavantage': self.av_provider,
            'robinhood': self.rh_provider
        }
    
    def authenticate(self) -> bool:
        """Authenticate with available data providers"""
        print("Analytics provider: Checking available data sources...")
        
        # Try to authenticate with Alpha Vantage (primary source for DCF)
        av_auth = self.av_provider.authenticate()
        if av_auth:
            print("✓ Alpha Vantage provider authenticated")
        else:
            print("✗ Alpha Vantage provider not available")
        
        # Robinhood is optional for analytics
        rh_auth = self.rh_provider.authenticate()
        if rh_auth:
            print("✓ Robinhood provider authenticated")
        else:
            print("✗ Robinhood provider not available")
        
        # Analytics requires at least one provider
        if av_auth or rh_auth:
            self.authenticated = True
            return True
        else:
            print("Error: No data providers available for analytics")
            return False
    
    def logout(self) -> None:
        """Logout from all data providers"""
        self.av_provider.logout()
        self.rh_provider.logout()
        self.authenticated = False
        print("Analytics provider: All data sources closed")
    
    def get_supported_actions(self) -> List[str]:
        """Return list of supported analytical actions"""
        return ['dcf_valuation']
    
    def execute_action(self, action: str, stocks: List[str] = None, **kwargs) -> Optional[Any]:
        """Execute the specified analytical action for the given stocks"""
        if not self.authenticated:
            print("Error: Analytics provider not authenticated")
            return None
        
        if action == 'dcf_valuation':
            return self._get_dcf_valuation(stocks, **kwargs)
        else:
            print(f"Error: Unsupported action '{action}' for Analytics provider")
            return None
    
    def is_market_wide_action(self, action: str) -> bool:
        """Return True if the action doesn't require stock symbols"""
        return False  # All current analytics actions require stock symbols
    
    @property
    def provider_name(self) -> str:
        """Return the name/identifier of this provider"""
        return "analytics"
    
    def _get_dcf_valuation(self, stocks: List[str], **kwargs) -> Optional[Dict]:
        """Get DCF fair value calculation for a single stock"""
        if not stocks or len(stocks) != 1:
            return {"error": "DCF valuation requires exactly one stock symbol"}
        
        stock = stocks[0]
        print(f"Calculating DCF fair value for {stock}...")
        
        # Check if Alpha Vantage is available (primary data source for DCF)
        if not self.av_provider.authenticated:
            return {"error": "DCF valuation requires Alpha Vantage data provider"}
        
        try:
            # Fetch required data from Alpha Vantage API
            print(f"Fetching required data for {stock}...")
            
            # 1. Company overview for beta, shares outstanding (REQUIRED)
            overview_result = self.av_provider.execute_action('overview', [stock])
            if not overview_result or 'error' in overview_result[0].get(stock, {}):
                error_msg = overview_result[0].get(stock, {}).get('error', 'Unknown error') if overview_result else 'No data returned'
                return {"error": f"Failed to get company overview: {error_msg}"}
            overview_data = overview_result[0][stock]
            
            # 2. Cash flow for FCF calculation (REQUIRED)
            cash_flow_result = self.av_provider.execute_action('cash_flow', [stock])
            if not cash_flow_result or 'error' in cash_flow_result[0].get(stock, {}):
                error_msg = cash_flow_result[0].get(stock, {}).get('error', 'Unknown error') if cash_flow_result else 'No data returned'
                return {"error": f"Failed to get cash flow data: {error_msg}"}
            cash_flow_data = cash_flow_result[0][stock]
            
            # 3. Earnings estimates for growth projections (OPTIONAL)
            earnings_estimates_data = None
            try:
                earnings_result = self.av_provider.execute_action('earnings_estimates', [stock])
                if earnings_result and 'error' not in earnings_result[0].get(stock, {}):
                    earnings_estimates_data = earnings_result[0][stock]
                    print("✓ Earnings estimates data retrieved")
                else:
                    print("✗ Earnings estimates not available, will use historical FCF growth")
            except Exception as e:
                print(f"✗ Earnings estimates failed: {e}, will use historical FCF growth")
            
            # 4. Treasury yield for risk-free rate (OPTIONAL)
            treasury_yield_data = None
            try:
                treasury_result = self.av_provider.execute_action('treasury_yield', maturity='10year', interval='monthly')
                if treasury_result and 'error' not in treasury_result:
                    treasury_yield_data = treasury_result
                    print("✓ Treasury yield data retrieved")
                else:
                    print("✗ Treasury yield not available, will use default 4% risk-free rate")
            except Exception as e:
                print(f"✗ Treasury yield failed: {e}, will use default 4% risk-free rate")
            
            # 5. Balance sheet for net debt calculation (OPTIONAL)
            balance_sheet_data = None
            try:
                balance_result = self.av_provider.execute_action('balance_sheet', [stock])
                if balance_result and 'error' not in balance_result[0].get(stock, {}):
                    balance_sheet_data = balance_result[0][stock]
                    print("✓ Balance sheet data retrieved")
                else:
                    print("✗ Balance sheet not available, will assume no net debt")
            except Exception as e:
                print(f"✗ Balance sheet failed: {e}, will assume no net debt")
            
            # Calculate DCF using the fetched data
            print(f"Running DCF calculation for {stock}...")
            dcf_result = self.fair_value_dcf_from_av(
                overview=overview_data,
                cash_flow=cash_flow_data,
                earnings_estimates=earnings_estimates_data,
                treasury_yield=treasury_yield_data,
                balance_sheet=balance_sheet_data,
                **kwargs  # Allow user to override default parameters
            )
            
            # Format the result with additional metadata
            return {
                stock: {
                    "status": "success",
                    "fair_value_per_share": dcf_result["fair_value_per_share"],
                    "components": dcf_result["components"],
                    "assumptions": dcf_result["assumptions"],
                    "notes": dcf_result["notes"],
                    "data_sources": {
                        "overview": "✓ Alpha Vantage",
                        "cash_flow": "✓ Alpha Vantage",
                        "earnings_estimates": "✓ Alpha Vantage" if earnings_estimates_data else "✗ Not available",
                        "treasury_yield": "✓ Alpha Vantage" if treasury_yield_data else "✗ Not available (using default)",
                        "balance_sheet": "✓ Alpha Vantage" if balance_sheet_data else "✗ Not available (assuming no debt)"
                    }
                }
            }
            
        except ValuationError as e:
            print(f"DCF valuation error for {stock}: {e}")
            return {"error": f"DCF valuation error: {str(e)}"}
        except Exception as e:
            print(f"Error calculating DCF for {stock}: {e}")
            return {"error": f"DCF calculation error: {str(e)}"}
    
    def _to_float(self, x, default=0.0) -> float:
        """Helper method to safely convert values to float"""
        try:
            if x is None:
                return default
            return float(str(x).replace(",", ""))
        except Exception:
            return default
    
    def _cagr(self, vals: List[float]) -> Optional[float]:
        """Approx CAGR using first/last over up to ~5 years of history."""
        if len(vals) < 2:
            return None
        # vals expected newest first (Alpha Vantage annualReports are newest first).
        first, last = vals[-1], vals[0]
        n = min(len(vals) - 1, 5)
        try:
            return (last / first) ** (1 / n) - 1
        except Exception:
            return None
    
    def fair_value_dcf_from_av(
        self,
        *,
        overview: Dict[str, Any],
        cash_flow: Dict[str, Any],
        earnings_estimates: Optional[Dict[str, Any]] = None,
        treasury_yield: Optional[Dict[str, Any]] = None,
        balance_sheet: Optional[Dict[str, Any]] = None,
        years: int = 5,
        equity_risk_premium: float = 0.05,          # CAPM ERP
        terminal_growth: Optional[float] = None,
        use_net_debt: bool = True,
        assume_no_debt_if_missing: bool = True,
        # --- NEW knobs ---
        base_fcf_method: str = "ttm",               # "ttm" | "last" | "median3"
        allow_negative_net_debt: bool = True,       # credit net cash if present
        fade_years: Optional[int] = None,           # fade growth to terminal over this many yrs (default: = years)
        rf_fallback: float = 0.04,                  # fallback risk-free if TREASURY_YIELD missing
        shares_override: Optional[float] = None,    # pass diluted shares if you have them
    ) -> Dict[str, Any]:
        """
        Compute a rough DCF fair value per share using pre-fetched Alpha Vantage payloads.
        """

        # ---- Shares & beta ----
        shares_out = shares_override or self._to_float(overview.get("SharesOutstanding"))
        if shares_out <= 0:
            raise ValuationError("overview.SharesOutstanding is missing/invalid; pass shares_override if needed.")
        beta = self._to_float(overview.get("Beta"), 1.0)
        beta = max(0.4, min(beta, 2.5))  # clamp to mitigate outliers

        # ---- Risk-free rate (10y) ----
        rf = rf_fallback
        if treasury_yield:
            data = treasury_yield.get("data") or []
            if data:
                rf_val = self._to_float(data[0].get("value"))
                if rf_val > 0:
                    rf = rf_val / 100.0

        # ---- Cost of equity via CAPM; keep debt out to be robust ----
        wacc = rf + beta * equity_risk_premium

        # ---- Terminal growth default: conservative function of 10y yield ----
        if terminal_growth is None:
            # keep below rf, but allow up to ~3% in higher-rate regimes
            terminal_growth = max(0.01, min(0.03, rf - 0.005))

        if wacc <= terminal_growth:
            wacc = terminal_growth + 0.01  # ensure positive TV denominator

        # ---- Build FCF series (annual) ----
        annual = (cash_flow or {}).get("annualReports") or []
        fcf_series = []
        for rep in annual[:6]:  # newest first in AV
            ocf = self._to_float(rep.get("operatingCashflow"))
            capex = self._to_float(rep.get("capitalExpenditures"))
            fcf = ocf - capex  # capex often negative; ocf - capex handles sign
            if fcf != 0:
                fcf_series.append(fcf)
        if not fcf_series:
            raise ValuationError("Could not compute FCF from cash_flow.annualReports.")

        # ---- TTM FCF (optional) from quarterly ----
        fcf_ttm = None
        q = (cash_flow or {}).get("quarterlyReports") or []
        if len(q) >= 4:
            ocf_sum = sum(self._to_float(r.get("operatingCashflow")) for r in q[:4])
            capex_sum = sum(self._to_float(r.get("capitalExpenditures")) for r in q[:4])
            fcf_ttm = ocf_sum - capex_sum

        # ---- Choose base FCF ----
        method_used = base_fcf_method.lower()
        if method_used == "ttm" and fcf_ttm and fcf_ttm > 0:
            base_fcf = fcf_ttm
        elif method_used == "last" and len(fcf_series) >= 1:
            base_fcf = fcf_series[0]
        else:  # "median3"
            base_fcf = median(fcf_series[:3]) if len(fcf_series) >= 3 else median(fcf_series)
            method_used = "median3"

        # ---- Near-term growth: estimates -> fallback to FCF CAGR ----
        eps_growth = None
        if earnings_estimates:
            rows = (earnings_estimates.get("annualEarningsEstimates")
                    or earnings_estimates.get("annualEstimates")
                    or [])
            future = []
            for r in rows:
                y = str(r.get("fiscalYear") or r.get("year") or "").strip()
                eps = self._to_float(r.get("consensusEPS"))
                if len(y) == 4 and eps > 0:
                    future.append((int(y), eps))
            future.sort()
            if len(future) >= 2 and future[0][1] > 0:
                eps_growth = (future[1][1] / future[0][1]) - 1.0

        hist_g = self._cagr(fcf_series)
        near_term_g = eps_growth if eps_growth is not None else (hist_g if hist_g is not None else 0.04)
        near_term_g = max(-0.10, min(near_term_g, 0.25))  # allow a bit more headroom for rebounders

        # ---- Fade growth to terminal over fade_years (>= years for wide moats) ----
        fade_n = fade_years if (fade_years and fade_years > 1) else years
        growths = []
        for i in range(1, years + 1):
            # interpolate linearly toward terminal over fade_n steps
            t = min(i, fade_n)
            g = near_term_g + (terminal_growth - near_term_g) * (t - 1) / max(1, (fade_n - 1))
            growths.append(g)

        # ---- Net debt (allow negative for net-cash) ----
        net_debt = 0.0
        if use_net_debt and balance_sheet:
            try:
                brep = (balance_sheet.get("annualReports") or [{}])[0]

                print({
                "totalDebt": brep.get("totalDebt"),
                "shortLongTermDebtTotal": brep.get("shortLongTermDebtTotal"),
                "longTermDebt": brep.get("longTermDebt"),
                "longTermDebtNoncurrent": brep.get("longTermDebtNoncurrent"),
                "currentPortionOfLongTermDebt": brep.get("currentPortionOfLongTermDebt"),
                "cashAndShortTermInvestments": brep.get("cashAndShortTermInvestments"),
                "cashAndCashEquivalentsAtCarryingValue": brep.get("cashAndCashEquivalentsAtCarryingValue"),
                "cashAndCashEquivalents": brep.get("cashAndCashEquivalents"),
                "shortTermInvestments": brep.get("shortTermInvestments"),
                })


                total_debt = (
                    self._to_float(brep.get("totalDebt"))
                    or (self._to_float(brep.get("shortLongTermDebtTotal")) + self._to_float(brep.get("longTermDebt")))
                    or self._to_float(brep.get("shortLongTermDebt"))
                    or (self._to_float(brep.get("longTermDebtNoncurrent")) + self._to_float(brep.get("currentPortionOfLongTermDebt")))
                    or 0.0
                )

                # Broaden cash-like fallbacks (order matters)
                cash_like = (
                    self._to_float(brep.get("cashAndShortTermInvestments"))
                    or self._to_float(brep.get("cashAndCashEquivalentsAtCarryingValue"))
                    or self._to_float(brep.get("cashAndCashEquivalents"))            # <-- add
                    or (self._to_float(brep.get("cashAndCashEquivalentsAtCarryingValue")) + self._to_float(brep.get("shortTermInvestments")))  # <-- add
                    or 0.0
                )

                raw = total_debt - cash_like
                net_debt = raw if allow_negative_net_debt else max(0.0, raw)

            except Exception:
                if not assume_no_debt_if_missing:
                    raise

        # ---- Discount FCFs and terminal ----
        pv_sum = 0.0
        fcf_t = base_fcf
        pv_years = []
        for i, g in enumerate(growths, start=1):
            fcf_t *= (1.0 + g)
            pv = fcf_t / ((1.0 + wacc) ** i)
            pv_sum += pv
            pv_years.append({"year": i, "growth": g, "fcf": fcf_t, "pv": pv})

        tv = fcf_t * (1.0 + terminal_growth) / (wacc - terminal_growth)
        pv_tv = tv / ((1.0 + wacc) ** years)

        enterprise_value = pv_sum + pv_tv
        equity_value = enterprise_value - net_debt
        fair_value_per_share = max(0.0, equity_value / shares_out)

        return {
            "fair_value_per_share": fair_value_per_share,
            "components": {
                "pv_explicit_fcfs": pv_sum,
                "pv_terminal_value": pv_tv,
                "enterprise_value": enterprise_value,
                "equity_value": equity_value,
                "net_debt": net_debt,
                "pv_by_year": pv_years,
            },
            "assumptions": {
                "years": years,
                "fade_years": fade_n,
                "base_fcf": base_fcf,
                "base_fcf_method": method_used,
                "near_term_growth": near_term_g,
                "terminal_growth": terminal_growth,
                "risk_free_rate_10y": rf,
                "equity_risk_premium": equity_risk_premium,
                "beta": beta,
                "wacc_used": wacc,
                "shares_outstanding": shares_out,
            },
            "notes": "Educational DCF; highly sensitive to growth and discount-rate assumptions.",
        }