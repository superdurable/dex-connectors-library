# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CampaignMetrics, CampaignSummary, CampaignsPage, CustomerLookupPage, GetCampaignInput, GetCampaignMetricsInput, GetCustomersByEmailInput, ListCampaignsInput
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_CAMPAIGN_DEFINITION, GET_CAMPAIGN_METRICS_DEFINITION, GET_CUSTOMERS_BY_EMAIL_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CAMPAIGNS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

def get_customers_by_email_found(value: CustomerLookupPage, failure: Failure | None = None) -> Case[CustomerLookupPage]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_customers_by_email_found, '__module__', "dex_connectors.customerio.customeriomock")

def get_customers_by_email_provider_rejected(value: CustomerLookupPage, failure: Failure | None = None) -> Case[CustomerLookupPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_customers_by_email_provider_rejected, '__module__', "dex_connectors.customerio.customeriomock")

def get_customers_by_email_invalid_response(value: CustomerLookupPage, failure: Failure | None = None) -> Case[CustomerLookupPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_customers_by_email_invalid_response, '__module__', "dex_connectors.customerio.customeriomock")

def get_customers_by_email_defect(value: CustomerLookupPage, failure: Failure | None = None) -> Case[CustomerLookupPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_customers_by_email_defect, '__module__', "dex_connectors.customerio.customeriomock")

def get_customers_by_email_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomerLookupPage]:
    return Case.retry(failure, after_seconds)

setattr(get_customers_by_email_retry, '__module__', "dex_connectors.customerio.customeriomock")

def get_customers_by_email_found_default() -> Case[CustomerLookupPage]:
    return Case.branch_result(FOUND, CustomerLookupPage(email='person@example.com', customer_ids=('a3000001',)))

setattr(get_customers_by_email_found_default, '__module__', "dex_connectors.customerio.customeriomock")

def get_campaign_found(value: CampaignSummary, failure: Failure | None = None) -> Case[CampaignSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_campaign_found, '__module__', "dex_connectors.customerio.customeriomock")

def get_campaign_not_found(value: CampaignSummary, failure: Failure | None = None) -> Case[CampaignSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_campaign_not_found, '__module__', "dex_connectors.customerio.customeriomock")

def get_campaign_provider_rejected(value: CampaignSummary, failure: Failure | None = None) -> Case[CampaignSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_campaign_provider_rejected, '__module__', "dex_connectors.customerio.customeriomock")

def get_campaign_invalid_response(value: CampaignSummary, failure: Failure | None = None) -> Case[CampaignSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_campaign_invalid_response, '__module__', "dex_connectors.customerio.customeriomock")

def get_campaign_defect(value: CampaignSummary, failure: Failure | None = None) -> Case[CampaignSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_campaign_defect, '__module__', "dex_connectors.customerio.customeriomock")

def get_campaign_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_campaign_retry, '__module__', "dex_connectors.customerio.customeriomock")

def get_campaign_found_default() -> Case[CampaignSummary]:
    return Case.branch_result(FOUND, CampaignSummary(id=5, name='Welcome series', active=True, state='running'))

setattr(get_campaign_found_default, '__module__', "dex_connectors.customerio.customeriomock")

def list_campaigns_listed(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_campaigns_listed, '__module__', "dex_connectors.customerio.customeriomock")

def list_campaigns_provider_rejected(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_campaigns_provider_rejected, '__module__', "dex_connectors.customerio.customeriomock")

def list_campaigns_invalid_response(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_campaigns_invalid_response, '__module__', "dex_connectors.customerio.customeriomock")

def list_campaigns_defect(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_campaigns_defect, '__module__', "dex_connectors.customerio.customeriomock")

def list_campaigns_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_campaigns_retry, '__module__', "dex_connectors.customerio.customeriomock")

def list_campaigns_listed_default() -> Case[CampaignsPage]:
    return Case.branch_result(LISTED, CampaignsPage(campaigns=(CampaignSummary(id=5, name='Welcome series', active=True, state='running'),)))

setattr(list_campaigns_listed_default, '__module__', "dex_connectors.customerio.customeriomock")

def get_campaign_metrics_found(value: CampaignMetrics, failure: Failure | None = None) -> Case[CampaignMetrics]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_campaign_metrics_found, '__module__', "dex_connectors.customerio.customeriomock")

def get_campaign_metrics_not_found(value: CampaignMetrics, failure: Failure | None = None) -> Case[CampaignMetrics]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_campaign_metrics_not_found, '__module__', "dex_connectors.customerio.customeriomock")

def get_campaign_metrics_provider_rejected(value: CampaignMetrics, failure: Failure | None = None) -> Case[CampaignMetrics]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_campaign_metrics_provider_rejected, '__module__', "dex_connectors.customerio.customeriomock")

def get_campaign_metrics_invalid_response(value: CampaignMetrics, failure: Failure | None = None) -> Case[CampaignMetrics]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_campaign_metrics_invalid_response, '__module__', "dex_connectors.customerio.customeriomock")

def get_campaign_metrics_defect(value: CampaignMetrics, failure: Failure | None = None) -> Case[CampaignMetrics]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_campaign_metrics_defect, '__module__', "dex_connectors.customerio.customeriomock")

def get_campaign_metrics_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignMetrics]:
    return Case.retry(failure, after_seconds)

setattr(get_campaign_metrics_retry, '__module__', "dex_connectors.customerio.customeriomock")

def get_campaign_metrics_found_default() -> Case[CampaignMetrics]:
    return Case.branch_result(FOUND, CampaignMetrics(campaign_id=5, series={'sent': (1,), 'delivered': (1,)}))

setattr(get_campaign_metrics_found_default, '__module__', "dex_connectors.customerio.customeriomock")


class Mock:

    def __init__(self, connection_name: str = "customerio") -> None:
        self.get_customers_by_email_script: Query[GetCustomersByEmailInput, CustomerLookupPage] = Query(GET_CUSTOMERS_BY_EMAIL_DEFINITION)
        self.get_customers_by_email_script.default(get_customers_by_email_found_default())
        self.get_campaign_script: Query[GetCampaignInput, CampaignSummary] = Query(GET_CAMPAIGN_DEFINITION)
        self.get_campaign_script.default(get_campaign_found_default())
        self.list_campaigns_script: Query[ListCampaignsInput, CampaignsPage] = Query(LIST_CAMPAIGNS_DEFINITION)
        self.list_campaigns_script.default(list_campaigns_listed_default())
        self.get_campaign_metrics_script: Query[GetCampaignMetricsInput, CampaignMetrics] = Query(GET_CAMPAIGN_METRICS_DEFINITION)
        self.get_campaign_metrics_script.default(get_campaign_metrics_found_default())
        self._connection = new_connection_with_operations(
            get_customers_by_email=self.get_customers_by_email_script,
            get_campaign=self.get_campaign_script,
            list_campaigns=self.list_campaigns_script,
            get_campaign_metrics=self.get_campaign_metrics_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.customerio.customeriomock")

__all__ = [
    "Mock",
    "get_customers_by_email_found",
    "get_customers_by_email_provider_rejected",
    "get_customers_by_email_invalid_response",
    "get_customers_by_email_defect",
    "get_customers_by_email_retry",
    "get_customers_by_email_found_default",
    "get_campaign_found",
    "get_campaign_not_found",
    "get_campaign_provider_rejected",
    "get_campaign_invalid_response",
    "get_campaign_defect",
    "get_campaign_retry",
    "get_campaign_found_default",
    "list_campaigns_listed",
    "list_campaigns_provider_rejected",
    "list_campaigns_invalid_response",
    "list_campaigns_defect",
    "list_campaigns_retry",
    "list_campaigns_listed_default",
    "get_campaign_metrics_found",
    "get_campaign_metrics_not_found",
    "get_campaign_metrics_provider_rejected",
    "get_campaign_metrics_invalid_response",
    "get_campaign_metrics_defect",
    "get_campaign_metrics_retry",
    "get_campaign_metrics_found_default",
]
