"""Invented research findings for the TS 5.6 teaching model. Every source, figure and date here is made up.

A claim is one statement that a research subagent returns: what was measured, the value, which period it describes,
and the three pointers that make it checkable (document name, URL, an excerpt). Two dates are kept apart on purpose:
`period` is the time the figure is about, `published` is when the document appeared. The URLs use the reserved
`.example` domain, so none of them points at a real page.
"""
from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Claim:
    cid: str
    topic: str                       # what is measured
    kind: str                        # "statistic" | "financial" | "news" | "technical" (decides how it is rendered)
    value: float | None
    unit: str
    period: str | None               # the time the figure describes (None = the subagent did not say)
    published: str | None            # ISO date of the document (None = not given)
    document: str                    # document name
    url: str
    excerpt: str                     # the passage that supports the value
    method: str                      # how the number was produced (short, comparable)
    found_by: tuple[str, ...] = ()

    def with_agents(self, *agents: str) -> "Claim":
        return replace(self, found_by=tuple(agents))


TOPIC_LABEL = {
    "commuter_share": "Share of commuters who ride an e-bike",
    "retail_price_median": "Median retail price of an e-bike",
    "battery_fire_incidents": "Reported e-bike battery fires",
    "charging_points": "Public charging points",
    "subsidy_rate": "Purchase subsidy rate",
    "subsidy_pause": "Status of the purchase subsidy",
    "cell_cycle_rating": "Rated charge cycles of the pack cells",
    "insurance_claims": "E-bike theft insurance claims",
}

U = "https://sources.example/"
SURVEY_23 = ("Riverton Household Travel Survey 2023", U + "riverton-travel-survey-2023", "2024-03-14")
SURVEY_24 = ("Riverton Household Travel Survey 2024", U + "riverton-travel-survey-2024", "2025-03-11")
TRADE_23 = ("Cycling Trade Association Market Review, 2023 edition", U + "cycling-trade-review-2023", "2024-06-02")
TRADE_24 = ("Cycling Trade Association Market Review, 2024 edition", U + "cycling-trade-review-2024", "2025-06-10")
FIRE = ("Riverton Fire Service Annual Statement 2024", U + "fire-service-2024", "2025-02-20")
GAZETTE_FIRE = ("Riverton Gazette: Battery fires reach a new high", U + "gazette-battery-fires", "2025-03-02")
GAZETTE_SUBSIDY = ("Riverton Gazette: Council pauses e-bike subsidy", U + "gazette-subsidy-pause", "2025-03-30")
INFRA = ("City Infrastructure Report 2024", U + "city-infrastructure-2024", "2025-04-08")
INFRA_DRAFT = ("City Infrastructure Report 2024 (working copy)", U + "city-infrastructure-2024", "2025-04-08")
SAFETY = ("Pack Safety Summary, edition 3", U + "pack-safety-summary-3", "2024-09-01")
COUNCIL = ("Council briefing note (no date on the page)", U + "council-briefing-note", None)

M_SURVEY = "household survey, main mode of the commuting trip"
M_TRADE = "trade body estimate, at least one commuting trip a week"
M_SALES = "member sales, median list price"
M_STATS = "official count"
M_NEWS = "newspaper report or count"
M_STD = "manufacturer test summary"


def _c(cid, topic, kind, value, unit, period, doc, method, excerpt):
    name, url, published = doc
    return Claim(cid, topic, kind, value, unit, period, published, name, url, excerpt, method)


def ebike_outputs() -> dict[str, list[Claim]]:
    """What four subagents hand back for the question: how widely are e-bikes used in Riverton, and how safe are their batteries?"""
    survey = [
        _c("c01", "commuter_share", "statistic", 12.0, "%", "2023", SURVEY_23, M_SURVEY,
           "E-bikes were the main mode for 12.0% of commuting trips in 2023."),
        _c("c02", "commuter_share", "statistic", 15.0, "%", "2024", SURVEY_24, M_SURVEY,
           "In 2024 e-bikes were the main mode for 15.0% of commuting trips."),
    ]
    trade = [
        _c("c03", "commuter_share", "statistic", 17.5, "%", "2023", TRADE_23, M_TRADE,
           "17.5% of employed residents rode an e-bike to work at least once a week in 2023."),
        _c("c04", "retail_price_median", "financial", 1720, "USD", "2023", TRADE_23, M_SALES,
           "The median list price of an e-bike sold by members was USD 1,720 in 2023."),
        _c("c05", "retail_price_median", "financial", 1850, "USD", "2024", TRADE_24, M_SALES,
           "The median list price of an e-bike sold by members was USD 1,850 in 2024."),
    ]
    news = [
        _c("c06", "battery_fire_incidents", "statistic", 31, "incidents", "2024", GAZETTE_FIRE, M_NEWS,
           "A Gazette review of incident notices found 31 e-bike battery fires in 2024."),
        _c("c07", "subsidy_pause", "news", None, "", "2025", GAZETTE_SUBSIDY, M_NEWS,
           "The council paused the purchase subsidy at the end of March 2025 while the budget is reviewed."),
        _c("c08", "subsidy_rate", "statistic", 20.0, "%", None, COUNCIL, M_NEWS,
           "The briefing note describes a subsidy of 20% of the purchase price."),
    ]
    infra = [
        _c("c09", "battery_fire_incidents", "statistic", 31, "incidents", "2024", FIRE, M_STATS,
           "Incidents attributed to e-bike batteries in 2024: 31."),
        _c("c10", "charging_points", "statistic", 240, "points", "2024", INFRA, M_STATS,
           "The city operated 240 public charging points for e-bikes at the end of 2024."),
        _c("c11", "charging_points", "statistic", 420, "points", "2024", INFRA_DRAFT, M_STATS,
           "The city operated 420 public charging points for e-bikes at the end of 2024."),
        _c("c12", "cell_cycle_rating", "technical", 500, "cycles", "2024", SAFETY, M_STD,
           "Cells in packs covered by the summary are rated for 500 full charge cycles."),
        _c("c13", "insurance_claims", "statistic", 88, "claims", "2024", INFRA, M_STATS, ""),
        _c("c14", "insurance_claims", "statistic", 89, "claims", "2024", INFRA, M_STATS,
           "Theft claims for e-bikes numbered 98 in 2024."),
    ]
    # the same Fire Service figure reached the coordinator twice, through two subagents
    news_dup = [c.with_agents("news-agent") for c in [_c("c09", "battery_fire_incidents", "statistic", 31, "incidents", "2024", FIRE, M_STATS,
                "Incidents attributed to e-bike batteries in 2024: 31.")]]
    return {
        "survey-agent": [c.with_agents("survey-agent") for c in survey],
        "trade-agent": [c.with_agents("trade-agent") for c in trade],
        "news-agent": [c.with_agents("news-agent") for c in news] + news_dup,
        "infra-agent": [c.with_agents("infra-agent") for c in infra],
    }


# --- a second, unrelated setting for the transfer example -------------------------------------------------------------

def tariff_outputs() -> dict[str, list[Claim]]:
    """Two subagents researching household electricity: tariffs from a regulator and a comparison site, and a grid report."""
    R = ("Regional Energy Regulator Price Bulletin, Q1 2025", U + "regulator-bulletin-q1-2025", "2025-04-15")
    R2 = ("Regional Energy Regulator Price Bulletin, Q1 2026", U + "regulator-bulletin-q1-2026", "2026-04-14")
    C = ("PriceCompare site, tariff table", U + "pricecompare-tariffs", "2026-05-02")
    G = ("Grid Operator Outlook 2026", U + "grid-outlook-2026", "2026-02-10")
    a = [
        _c("t01", "unit_price", "financial", 0.21, "USD/kWh", "2025-Q1", R, "regulator average, all suppliers",
           "The average unit price in Q1 2025 was USD 0.21 per kWh."),
        _c("t02", "unit_price", "financial", 0.24, "USD/kWh", "2026-Q1", R2, "regulator average, all suppliers",
           "The average unit price in Q1 2026 was USD 0.24 per kWh."),
        _c("t03", "unit_price", "financial", 0.19, "USD/kWh", "2026-Q1", C, "cheapest listed fixed tariff",
           "Cheapest fixed tariff listed: USD 0.19 per kWh."),
    ]
    b = [
        _c("t04", "peak_demand", "technical", 6.4, "GW", "2025", G, "operator forecast",
           "Winter peak demand is forecast at 6.4 GW."),
        _c("t05", "peak_demand", "technical", 6.4, "GW", "2025", ("Energy Weekly: Grid braces for winter", U + "energy-weekly-winter", "2026-02-20"), M_NEWS,
           "According to the grid operator's Outlook 2026, peak demand is expected to reach 6.4 GW this winter."),
    ]
    return {"price-agent": [c.with_agents("price-agent") for c in a], "grid-agent": [c.with_agents("grid-agent") for c in b]}


TARIFF_LABEL = {"unit_price": "Household unit price", "peak_demand": "Winter peak demand"}
