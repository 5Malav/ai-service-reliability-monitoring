import logging

from app.observability.metrics import AI_REQUESTS_TOTAL
from app.services import sales_service

logger = logging.getLogger(__name__)


INTENT_KEYWORDS = {
    "sales_report": ["report", "summary", "overview"],
    "top_product": ["top", "best", "highest", "most"],
    "total_sales": ["total", "overall"],
}


class UnsupportedQuestionError(Exception):
    """Raised when a question does not match any supported intent."""


def detect_intent(question: str) -> str:
    text = question.lower()
    for intent, keywords in INTENT_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text:
                return intent
    return "unsupported"


def build_answer(intent: str) -> str:
    if intent == "total_sales":
        total = sales_service.get_total_sales()
        return f"Total sales were ${total:,.2f}."

    if intent == "top_product":
        product, revenue = sales_service.get_top_product()
        return f"The top product was {product} with ${revenue:,.2f} in revenue."

    if intent == "sales_report":
        report = sales_service.get_sales_report()
        parts = []
        for product, revenue in report["revenue_by_product"].items():
            parts.append(f"{product} ${revenue:,.2f}")
        breakdown = ", ".join(parts)
        return (
            f"Sales report: total sales were ${report['total_sales']:,.2f}. "
            f"Top product: {report['top_product']}. "
            f"Revenue by product: {breakdown}."
        )

    raise UnsupportedQuestionError(f"Unsupported intent: {intent}")


def process_question(question: str) -> str:
    intent = detect_intent(question)
    AI_REQUESTS_TOTAL.labels(intent=intent).inc()
    logger.info(
        "intent_detected",
        extra={"fields": {"intent": intent, "question_length": len(question)}},
    )
    if intent == "unsupported":
        logger.warning(
            "unsupported_question",
            extra={"fields": {"question_length": len(question)}},
        )
    return build_answer(intent)

