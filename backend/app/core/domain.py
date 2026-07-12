"""Shared domain vocabulary for the financial-services reference dataset.

Single source of truth used by the data generator, ORM models, and API
validation so the vocabulary can't drift between layers.
"""

PRODUCT_AREAS = [
    "payments",
    "mobile_banking",
    "fraud_detection",
    "account_opening",
    "lending",
    "customer_service",
]

SOURCES = [
    "customer_feedback",
    "support_ticket",
    "survey_response",
    "app_review",
    "feature_request",
]

SEGMENTS = [
    "retail",
    "small_business",
    "commercial",
    "wealth_management",
]

CHANNELS = ["mobile_app", "web", "phone", "branch", "email"]

SENTIMENTS = ["negative", "neutral", "positive"]

SEVERITIES = ["low", "medium", "high", "critical"]

TRENDS = ["rising", "flat", "declining"]
