"""Three versions of the same research-assistant tool set (synthetic), and the requests used to test them.

  V0  two generic tools with minimal, near-identical descriptions (the anti-pattern);
  V1  the content tool gets a name and a description that confine it to web pages (extract_web_results);
  V2  the document tool becomes three tools, one job each, and each input schema says exactly what it accepts.
"""
from __future__ import annotations

from .router import KeywordRule, Tool

V0 = [
    Tool("analyze_content", "Analyzes content and returns the results."),
    Tool("analyze_document", "Analyzes a document and returns the results."),
]

_WEB = Tool(
    "extract_web_results",
    "Fetches a web page from a URL and extracts its main text and the figures it states, with the page title and the "
    "date it was published. Input: one http(s) URL in `url`. Example request: pull the pricing figures from "
    "https://example.com/pricing. Use it for pages on the web; for a document the user attached, use a document tool "
    "instead. If the page needs a login or returns no text, it returns an error that names the cause.",
    {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]})

V1 = [
    _WEB,
    Tool(
        "analyze_document",
        "Analyzes an attached document, whatever the job. Input: `document_id` of an uploaded document and an optional "
        "free-text `task`, for example extract the figures, summarise it or check a claim. Use it for any attached "
        "document; for pages on the web use extract_web_results instead. If the document has no text it returns an error.",
        {"type": "object", "properties": {"document_id": {"type": "string"}, "task": {"type": "string"}},
         "required": ["document_id"]}),
]

V2 = [
    _WEB,
    Tool(
        "extract_data_points",
        "Reads an attached document and extracts the numeric values it states, each with its label, unit and page. "
        "Input: `document_id` of an uploaded document and an optional list of labels to look for. Example request: "
        "list every revenue figure in the quarterly report. Use it to pull out figures, not to condense the text or to "
        "judge a claim; use summarize_content or verify_claim_against_source for those. If a label is not in the "
        "document it is returned as not found, and a scanned document without text returns an error.",
        {"type": "object", "properties": {"document_id": {"type": "string"}, "labels": {"type": "array"}},
         "required": ["document_id"]}),
    Tool(
        "summarize_content",
        "Condenses an attached document into a short summary of its main points. Input: `document_id` and `length`, "
        "one of short, medium or long. Example request: summarise the findings of the market study in a paragraph. "
        "Use it to shorten text, not to extract specific figures or to check a statement against evidence. "
        "An empty document returns an error, and a very long one is summarised section by section.",
        {"type": "object", "properties": {"document_id": {"type": "string"},
                                          "length": {"type": "string", "enum": ["short", "medium", "long"]}},
         "required": ["document_id", "length"]}),
    Tool(
        "verify_claim_against_source",
        "Checks one claim against a source document and returns supported, contradicted or not found, with the passage "
        "that decides it. Input: `claim` as one sentence and the `document_id` of the source. Example request: check "
        "whether the report supports the statement that revenue grew 12 %. Use it when there is a specific statement "
        "to test; it does not extract figures or summarise. If the source never mentions the claim, the verdict is "
        "not found, which is different from contradicted.",
        {"type": "object", "properties": {"claim": {"type": "string"}, "document_id": {"type": "string"}},
         "required": ["claim", "document_id"]}),
]

# (request, intent). The expected tool depends on the tool set; see `expected`.
REQUESTS = [
    ("Analyze this web page https://example.com/pricing and give me the plan prices.", "web"),
    ("Analyze the attached quarterly report and pull out every revenue figure.", "data"),
    ("Analyze the attached market study report and condense it into one paragraph.", "summary"),
    ("Analyze the attached report to check whether it supports the claim that revenue grew 12 %.", "verify"),
    ("Pull the shipping fees from the page at https://example.com/shipping.", "web"),
    ("Is the statement that churn fell last year supported by the attached annual report?", "verify"),
]

EXPECTED = {
    "v0": {"web": "analyze_content", "data": "analyze_document", "summary": "analyze_document", "verify": "analyze_document"},
    "v1": {"web": "extract_web_results", "data": "analyze_document", "summary": "analyze_document", "verify": "analyze_document"},
    "v2": {"web": "extract_web_results", "data": "extract_data_points", "summary": "summarize_content",
           "verify": "verify_claim_against_source"},
}


def cases(version: str) -> list[tuple[str, str]]:
    return [(q, EXPECTED[version][intent]) for q, intent in REQUESTS]


# System-prompt instructions. The first fires on one word; the second on the intent it means.
KEYWORD_RULE = KeywordRule(
    ("source", "report"), "verify_claim_against_source",
    "Whenever the user mentions a source or a report, verify it with verify_claim_against_source.")
INTENT_RULE = KeywordRule(
    ("is supported", "supports the claim", "check whether", "is the statement"), "verify_claim_against_source",
    "When the user asks whether a specific statement is supported by a document, use verify_claim_against_source.")


# A second pair, from a retail assistant: two thin descriptions, and the same pair rewritten.
STORE_BEFORE = [
    Tool("find_store", "Looks up a store."),
    Tool("check_stock", "Looks up stock."),
]
STORE_AFTER = [
    Tool(
        "find_store",
        "Finds stores by city or postcode and returns the ID, address and opening hours of each. Input: `city` or "
        "`postcode`, exactly one of them. Example request: which store in Leeds is open on Sunday? Use it to locate or "
        "describe a store; it does not report product availability, so use check_stock with a store ID for that. "
        "If several stores match it returns all of them and does not pick one.",
        {"type": "object", "properties": {"city": {"type": "string"}, "postcode": {"type": "string"}}}),
    Tool(
        "check_stock",
        "Returns on-hand quantity and next restock date for one product at one store. Input: `sku` in the form "
        "SKU-12345 and `store_id` in the form ST-042, taken from find_store or the user. Example request: is SKU-48213 "
        "in stock at ST-042? Use it for product availability, not for store hours or addresses; use find_store for that. "
        "An unknown SKU returns a not found error; a store that does not carry the product returns quantity 0 with "
        "carried: false.",
        {"type": "object", "properties": {"sku": {"type": "string"}, "store_id": {"type": "string"}},
         "required": ["sku", "store_id"]}),
]
