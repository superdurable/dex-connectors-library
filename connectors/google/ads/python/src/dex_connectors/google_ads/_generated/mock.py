# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AccessibleCustomers, Campaign, CampaignMetrics, CampaignMutationResult, CampaignPage, CampaignRow, CreateCampaignInput, GetCampaignInput, ListAccessibleCustomersInput, ListCampaignsInput, UpdateCampaignStatusInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_CAMPAIGN_DEFINITION, DEFECT, FOUND, GET_CAMPAIGN_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ACCESSIBLE_CUSTOMERS_DEFINITION, LIST_CAMPAIGNS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, REMOVED, REMOVE_CAMPAIGN_DEFINITION, UNCERTAIN, UPDATED, UPDATE_CAMPAIGN_STATUS_DEFINITION

def list_accessible_customers_listed(value: AccessibleCustomers, failure: Failure | None = None) -> Case[AccessibleCustomers]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_accessible_customers_listed, '__module__', "dex_connectors.google_ads.adsmock")

def list_accessible_customers_provider_rejected(value: AccessibleCustomers, failure: Failure | None = None) -> Case[AccessibleCustomers]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_accessible_customers_provider_rejected, '__module__', "dex_connectors.google_ads.adsmock")

def list_accessible_customers_invalid_response(value: AccessibleCustomers, failure: Failure | None = None) -> Case[AccessibleCustomers]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_accessible_customers_invalid_response, '__module__', "dex_connectors.google_ads.adsmock")

def list_accessible_customers_defect(value: AccessibleCustomers, failure: Failure | None = None) -> Case[AccessibleCustomers]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_accessible_customers_defect, '__module__', "dex_connectors.google_ads.adsmock")

def list_accessible_customers_retry(failure: Failure, after_seconds: float = 0) -> Case[AccessibleCustomers]:
    return Case.retry(failure, after_seconds)

setattr(list_accessible_customers_retry, '__module__', "dex_connectors.google_ads.adsmock")

def list_accessible_customers_listed_default() -> Case[AccessibleCustomers]:
    return Case.branch_result(LISTED, AccessibleCustomers(resource_names=('customers/1234567890',)))

setattr(list_accessible_customers_listed_default, '__module__', "dex_connectors.google_ads.adsmock")

def list_campaigns_listed(value: CampaignPage, failure: Failure | None = None) -> Case[CampaignPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_campaigns_listed, '__module__', "dex_connectors.google_ads.adsmock")

def list_campaigns_provider_rejected(value: CampaignPage, failure: Failure | None = None) -> Case[CampaignPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_campaigns_provider_rejected, '__module__', "dex_connectors.google_ads.adsmock")

def list_campaigns_invalid_response(value: CampaignPage, failure: Failure | None = None) -> Case[CampaignPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_campaigns_invalid_response, '__module__', "dex_connectors.google_ads.adsmock")

def list_campaigns_defect(value: CampaignPage, failure: Failure | None = None) -> Case[CampaignPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_campaigns_defect, '__module__', "dex_connectors.google_ads.adsmock")

def list_campaigns_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignPage]:
    return Case.retry(failure, after_seconds)

setattr(list_campaigns_retry, '__module__', "dex_connectors.google_ads.adsmock")

def list_campaigns_listed_default() -> Case[CampaignPage]:
    return Case.branch_result(LISTED, CampaignPage(rows=(CampaignRow(campaign=Campaign(resource_name='customers/1234567890/campaigns/7', id='7', name='Example campaign', status='PAUSED'), metrics=CampaignMetrics()),)))

setattr(list_campaigns_listed_default, '__module__', "dex_connectors.google_ads.adsmock")

def get_campaign_found(value: CampaignRow, failure: Failure | None = None) -> Case[CampaignRow]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_campaign_found, '__module__', "dex_connectors.google_ads.adsmock")

def get_campaign_not_found(value: CampaignRow, failure: Failure | None = None) -> Case[CampaignRow]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_campaign_not_found, '__module__', "dex_connectors.google_ads.adsmock")

def get_campaign_provider_rejected(value: CampaignRow, failure: Failure | None = None) -> Case[CampaignRow]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_campaign_provider_rejected, '__module__', "dex_connectors.google_ads.adsmock")

def get_campaign_invalid_response(value: CampaignRow, failure: Failure | None = None) -> Case[CampaignRow]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_campaign_invalid_response, '__module__', "dex_connectors.google_ads.adsmock")

def get_campaign_defect(value: CampaignRow, failure: Failure | None = None) -> Case[CampaignRow]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_campaign_defect, '__module__', "dex_connectors.google_ads.adsmock")

def get_campaign_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignRow]:
    return Case.retry(failure, after_seconds)

setattr(get_campaign_retry, '__module__', "dex_connectors.google_ads.adsmock")

def get_campaign_found_default() -> Case[CampaignRow]:
    return Case.branch_result(FOUND, CampaignRow(campaign=Campaign(resource_name='customers/1234567890/campaigns/7', id='7', name='Example campaign', status='PAUSED'), metrics=CampaignMetrics()))

setattr(get_campaign_found_default, '__module__', "dex_connectors.google_ads.adsmock")

def create_campaign_created(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_campaign_created, '__module__', "dex_connectors.google_ads.adsmock")

def create_campaign_provider_rejected(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_campaign_provider_rejected, '__module__', "dex_connectors.google_ads.adsmock")

def create_campaign_defect(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_campaign_defect, '__module__', "dex_connectors.google_ads.adsmock")

def create_campaign_uncertain(value: CampaignMutationResult, failure: Failure) -> Case[CampaignMutationResult]:
    return Case.uncertain(value, failure)

setattr(create_campaign_uncertain, '__module__', "dex_connectors.google_ads.adsmock")

def create_campaign_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignMutationResult]:
    return Case.retry(failure, after_seconds)

setattr(create_campaign_retry, '__module__', "dex_connectors.google_ads.adsmock")

def create_campaign_created_default() -> Case[CampaignMutationResult]:
    return Case.branch_result(CREATED, CampaignMutationResult(resource_name='customers/1234567890/campaigns/7'))

setattr(create_campaign_created_default, '__module__', "dex_connectors.google_ads.adsmock")

def update_campaign_status_updated(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_campaign_status_updated, '__module__', "dex_connectors.google_ads.adsmock")

def update_campaign_status_provider_rejected(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_campaign_status_provider_rejected, '__module__', "dex_connectors.google_ads.adsmock")

def update_campaign_status_invalid_response(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_campaign_status_invalid_response, '__module__', "dex_connectors.google_ads.adsmock")

def update_campaign_status_defect(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_campaign_status_defect, '__module__', "dex_connectors.google_ads.adsmock")

def update_campaign_status_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignMutationResult]:
    return Case.retry(failure, after_seconds)

setattr(update_campaign_status_retry, '__module__', "dex_connectors.google_ads.adsmock")

def update_campaign_status_updated_default() -> Case[CampaignMutationResult]:
    return Case.branch_result(UPDATED, CampaignMutationResult(resource_name='customers/1234567890/campaigns/7'))

setattr(update_campaign_status_updated_default, '__module__', "dex_connectors.google_ads.adsmock")

def remove_campaign_removed(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(REMOVED, value, failure)

setattr(remove_campaign_removed, '__module__', "dex_connectors.google_ads.adsmock")

def remove_campaign_provider_rejected(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(remove_campaign_provider_rejected, '__module__', "dex_connectors.google_ads.adsmock")

def remove_campaign_invalid_response(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(remove_campaign_invalid_response, '__module__', "dex_connectors.google_ads.adsmock")

def remove_campaign_defect(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(remove_campaign_defect, '__module__', "dex_connectors.google_ads.adsmock")

def remove_campaign_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignMutationResult]:
    return Case.retry(failure, after_seconds)

setattr(remove_campaign_retry, '__module__', "dex_connectors.google_ads.adsmock")

def remove_campaign_removed_default() -> Case[CampaignMutationResult]:
    return Case.branch_result(REMOVED, CampaignMutationResult(resource_name='customers/1234567890/campaigns/7'))

setattr(remove_campaign_removed_default, '__module__', "dex_connectors.google_ads.adsmock")


class Mock:

    def __init__(self, connection_name: str = "google-ads") -> None:
        self.list_accessible_customers_script: Query[ListAccessibleCustomersInput, AccessibleCustomers] = Query(LIST_ACCESSIBLE_CUSTOMERS_DEFINITION)
        self.list_accessible_customers_script.default(list_accessible_customers_listed_default())
        self.list_campaigns_script: Query[ListCampaignsInput, CampaignPage] = Query(LIST_CAMPAIGNS_DEFINITION)
        self.list_campaigns_script.default(list_campaigns_listed_default())
        self.get_campaign_script: Query[GetCampaignInput, CampaignRow] = Query(GET_CAMPAIGN_DEFINITION)
        self.get_campaign_script.default(get_campaign_found_default())
        self.create_campaign_script: Mutation[CreateCampaignInput, CampaignMutationResult] = Mutation(CREATE_CAMPAIGN_DEFINITION)
        self.create_campaign_script.default(create_campaign_created_default())
        self.update_campaign_status_script: Mutation[UpdateCampaignStatusInput, CampaignMutationResult] = Mutation(UPDATE_CAMPAIGN_STATUS_DEFINITION)
        self.update_campaign_status_script.default(update_campaign_status_updated_default())
        self.remove_campaign_script: Mutation[GetCampaignInput, CampaignMutationResult] = Mutation(REMOVE_CAMPAIGN_DEFINITION)
        self.remove_campaign_script.default(remove_campaign_removed_default())
        self._connection = new_connection_with_operations(
            list_accessible_customers=self.list_accessible_customers_script,
            list_campaigns=self.list_campaigns_script,
            get_campaign=self.get_campaign_script,
            create_campaign=self.create_campaign_script,
            update_campaign_status=self.update_campaign_status_script,
            remove_campaign=self.remove_campaign_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.google_ads.adsmock")

__all__ = [
    "Mock",
    "list_accessible_customers_listed",
    "list_accessible_customers_provider_rejected",
    "list_accessible_customers_invalid_response",
    "list_accessible_customers_defect",
    "list_accessible_customers_retry",
    "list_accessible_customers_listed_default",
    "list_campaigns_listed",
    "list_campaigns_provider_rejected",
    "list_campaigns_invalid_response",
    "list_campaigns_defect",
    "list_campaigns_retry",
    "list_campaigns_listed_default",
    "get_campaign_found",
    "get_campaign_not_found",
    "get_campaign_provider_rejected",
    "get_campaign_invalid_response",
    "get_campaign_defect",
    "get_campaign_retry",
    "get_campaign_found_default",
    "create_campaign_created",
    "create_campaign_provider_rejected",
    "create_campaign_defect",
    "create_campaign_uncertain",
    "create_campaign_retry",
    "create_campaign_created_default",
    "update_campaign_status_updated",
    "update_campaign_status_provider_rejected",
    "update_campaign_status_invalid_response",
    "update_campaign_status_defect",
    "update_campaign_status_retry",
    "update_campaign_status_updated_default",
    "remove_campaign_removed",
    "remove_campaign_provider_rejected",
    "remove_campaign_invalid_response",
    "remove_campaign_defect",
    "remove_campaign_retry",
    "remove_campaign_removed_default",
]
