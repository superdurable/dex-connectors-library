# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AccountIdentity, AccountLifecycle, AccountPage, AccountTimeZone, CancelSubscriptionInput, CreateAccountInput, CreatePlanInput, DeletePlanInput, DeletedPlan, GetAccountInput, GetInvoiceInput, GetPlanInput, GetSubscriptionInput, InvoicePage, InvoiceSummary, ListAccountsInput, ListInvoicesInput, ListPlansInput, ListSubscriptionsInput, PlanPage, PlanSummary, ReactivateAccountInput, ReactivateSubscriptionInput, RenamePlanInput, SetAccountTimeZoneInput, SubscriptionPage, SubscriptionSummary
from .definitions import CONNECTOR_ID, CANCELLED, CANCEL_SUBSCRIPTION_DEFINITION, CREATED, CREATE_ACCOUNT_DEFINITION, CREATE_PLAN_DEFINITION, DEFECT, DELETED, DELETE_PLAN_DEFINITION, FOUND, GET_ACCOUNT_DEFINITION, GET_INVOICE_DEFINITION, GET_PLAN_DEFINITION, GET_SUBSCRIPTION_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ACCOUNTS_DEFINITION, LIST_INVOICES_DEFINITION, LIST_PLANS_DEFINITION, LIST_SUBSCRIPTIONS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, REACTIVATED, REACTIVATE_ACCOUNT_DEFINITION, REACTIVATE_SUBSCRIPTION_DEFINITION, RENAMED, RENAME_PLAN_DEFINITION, SET_ACCOUNT_TIME_ZONE_DEFINITION, UPDATED

def list_invoices_listed(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_invoices_listed, '__module__', "dex_connectors.recurly.recurlymock")

def list_invoices_provider_rejected(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_invoices_provider_rejected, '__module__', "dex_connectors.recurly.recurlymock")

def list_invoices_invalid_response(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_invoices_invalid_response, '__module__', "dex_connectors.recurly.recurlymock")

def list_invoices_defect(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_invoices_defect, '__module__', "dex_connectors.recurly.recurlymock")

def list_invoices_retry(failure: Failure, after_seconds: float = 0) -> Case[InvoicePage]:
    return Case.retry(failure, after_seconds)

setattr(list_invoices_retry, '__module__', "dex_connectors.recurly.recurlymock")

def list_invoices_listed_default() -> Case[InvoicePage]:
    return Case.branch_result(LISTED, InvoicePage(invoices=(InvoiceSummary(id='e28zov4fw0v2', state='open'),), has_more=False))

setattr(list_invoices_listed_default, '__module__', "dex_connectors.recurly.recurlymock")

def get_invoice_found(value: InvoiceSummary, failure: Failure | None = None) -> Case[InvoiceSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_invoice_found, '__module__', "dex_connectors.recurly.recurlymock")

def get_invoice_not_found(value: InvoiceSummary, failure: Failure | None = None) -> Case[InvoiceSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_invoice_not_found, '__module__', "dex_connectors.recurly.recurlymock")

def get_invoice_provider_rejected(value: InvoiceSummary, failure: Failure | None = None) -> Case[InvoiceSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_invoice_provider_rejected, '__module__', "dex_connectors.recurly.recurlymock")

def get_invoice_invalid_response(value: InvoiceSummary, failure: Failure | None = None) -> Case[InvoiceSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_invoice_invalid_response, '__module__', "dex_connectors.recurly.recurlymock")

def get_invoice_defect(value: InvoiceSummary, failure: Failure | None = None) -> Case[InvoiceSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_invoice_defect, '__module__', "dex_connectors.recurly.recurlymock")

def get_invoice_retry(failure: Failure, after_seconds: float = 0) -> Case[InvoiceSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_invoice_retry, '__module__', "dex_connectors.recurly.recurlymock")

def get_invoice_found_default() -> Case[InvoiceSummary]:
    return Case.branch_result(FOUND, InvoiceSummary(id='e28zov4fw0v2', state='open'))

setattr(get_invoice_found_default, '__module__', "dex_connectors.recurly.recurlymock")

def list_plans_listed(value: PlanPage, failure: Failure | None = None) -> Case[PlanPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_plans_listed, '__module__', "dex_connectors.recurly.recurlymock")

def list_plans_provider_rejected(value: PlanPage, failure: Failure | None = None) -> Case[PlanPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_plans_provider_rejected, '__module__', "dex_connectors.recurly.recurlymock")

def list_plans_invalid_response(value: PlanPage, failure: Failure | None = None) -> Case[PlanPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_plans_invalid_response, '__module__', "dex_connectors.recurly.recurlymock")

def list_plans_defect(value: PlanPage, failure: Failure | None = None) -> Case[PlanPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_plans_defect, '__module__', "dex_connectors.recurly.recurlymock")

def list_plans_retry(failure: Failure, after_seconds: float = 0) -> Case[PlanPage]:
    return Case.retry(failure, after_seconds)

setattr(list_plans_retry, '__module__', "dex_connectors.recurly.recurlymock")

def list_plans_listed_default() -> Case[PlanPage]:
    return Case.branch_result(LISTED, PlanPage(plans=(PlanSummary(id='e28zov4fw0v2', code='standard', name='Standard'),), has_more=False))

setattr(list_plans_listed_default, '__module__', "dex_connectors.recurly.recurlymock")

def get_plan_found(value: PlanSummary, failure: Failure | None = None) -> Case[PlanSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_plan_found, '__module__', "dex_connectors.recurly.recurlymock")

def get_plan_not_found(value: PlanSummary, failure: Failure | None = None) -> Case[PlanSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_plan_not_found, '__module__', "dex_connectors.recurly.recurlymock")

def get_plan_provider_rejected(value: PlanSummary, failure: Failure | None = None) -> Case[PlanSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_plan_provider_rejected, '__module__', "dex_connectors.recurly.recurlymock")

def get_plan_invalid_response(value: PlanSummary, failure: Failure | None = None) -> Case[PlanSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_plan_invalid_response, '__module__', "dex_connectors.recurly.recurlymock")

def get_plan_defect(value: PlanSummary, failure: Failure | None = None) -> Case[PlanSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_plan_defect, '__module__', "dex_connectors.recurly.recurlymock")

def get_plan_retry(failure: Failure, after_seconds: float = 0) -> Case[PlanSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_plan_retry, '__module__', "dex_connectors.recurly.recurlymock")

def get_plan_found_default() -> Case[PlanSummary]:
    return Case.branch_result(FOUND, PlanSummary(id='e28zov4fw0v2', code='standard', name='Standard'))

setattr(get_plan_found_default, '__module__', "dex_connectors.recurly.recurlymock")

def create_plan_created(value: PlanSummary, failure: Failure | None = None) -> Case[PlanSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_plan_created, '__module__', "dex_connectors.recurly.recurlymock")

def create_plan_provider_rejected(value: PlanSummary, failure: Failure | None = None) -> Case[PlanSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_plan_provider_rejected, '__module__', "dex_connectors.recurly.recurlymock")

def create_plan_defect(value: PlanSummary, failure: Failure | None = None) -> Case[PlanSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_plan_defect, '__module__', "dex_connectors.recurly.recurlymock")

def create_plan_retry(failure: Failure, after_seconds: float = 0) -> Case[PlanSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_plan_retry, '__module__', "dex_connectors.recurly.recurlymock")

def create_plan_created_default() -> Case[PlanSummary]:
    return Case.branch_result(CREATED, PlanSummary(id='e28zov4fw0v2', code='standard_0123456789abcdef0123456789abcdef', name='Standard'))

setattr(create_plan_created_default, '__module__', "dex_connectors.recurly.recurlymock")

def rename_plan_renamed(value: PlanSummary, failure: Failure | None = None) -> Case[PlanSummary]:
    return Case.branch_result(RENAMED, value, failure)

setattr(rename_plan_renamed, '__module__', "dex_connectors.recurly.recurlymock")

def rename_plan_provider_rejected(value: PlanSummary, failure: Failure | None = None) -> Case[PlanSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(rename_plan_provider_rejected, '__module__', "dex_connectors.recurly.recurlymock")

def rename_plan_defect(value: PlanSummary, failure: Failure | None = None) -> Case[PlanSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(rename_plan_defect, '__module__', "dex_connectors.recurly.recurlymock")

def rename_plan_retry(failure: Failure, after_seconds: float = 0) -> Case[PlanSummary]:
    return Case.retry(failure, after_seconds)

setattr(rename_plan_retry, '__module__', "dex_connectors.recurly.recurlymock")

def rename_plan_renamed_default() -> Case[PlanSummary]:
    return Case.branch_result(RENAMED, PlanSummary(id='e28zov4fw0v2', code='standard', name='Standard Plus'))

setattr(rename_plan_renamed_default, '__module__', "dex_connectors.recurly.recurlymock")

def delete_plan_deleted(value: DeletedPlan, failure: Failure | None = None) -> Case[DeletedPlan]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_plan_deleted, '__module__', "dex_connectors.recurly.recurlymock")

def delete_plan_provider_rejected(value: DeletedPlan, failure: Failure | None = None) -> Case[DeletedPlan]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_plan_provider_rejected, '__module__', "dex_connectors.recurly.recurlymock")

def delete_plan_defect(value: DeletedPlan, failure: Failure | None = None) -> Case[DeletedPlan]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_plan_defect, '__module__', "dex_connectors.recurly.recurlymock")

def delete_plan_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedPlan]:
    return Case.retry(failure, after_seconds)

setattr(delete_plan_retry, '__module__', "dex_connectors.recurly.recurlymock")

def delete_plan_deleted_default() -> Case[DeletedPlan]:
    return Case.branch_result(DELETED, DeletedPlan(id='e28zov4fw0v2'))

setattr(delete_plan_deleted_default, '__module__', "dex_connectors.recurly.recurlymock")

def list_subscriptions_listed(value: SubscriptionPage, failure: Failure | None = None) -> Case[SubscriptionPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_subscriptions_listed, '__module__', "dex_connectors.recurly.recurlymock")

def list_subscriptions_provider_rejected(value: SubscriptionPage, failure: Failure | None = None) -> Case[SubscriptionPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_subscriptions_provider_rejected, '__module__', "dex_connectors.recurly.recurlymock")

def list_subscriptions_invalid_response(value: SubscriptionPage, failure: Failure | None = None) -> Case[SubscriptionPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_subscriptions_invalid_response, '__module__', "dex_connectors.recurly.recurlymock")

def list_subscriptions_defect(value: SubscriptionPage, failure: Failure | None = None) -> Case[SubscriptionPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_subscriptions_defect, '__module__', "dex_connectors.recurly.recurlymock")

def list_subscriptions_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriptionPage]:
    return Case.retry(failure, after_seconds)

setattr(list_subscriptions_retry, '__module__', "dex_connectors.recurly.recurlymock")

def list_subscriptions_listed_default() -> Case[SubscriptionPage]:
    return Case.branch_result(LISTED, SubscriptionPage(subscriptions=(SubscriptionSummary(id='e28zov4fw0v2', state='active'),), has_more=False))

setattr(list_subscriptions_listed_default, '__module__', "dex_connectors.recurly.recurlymock")

def get_subscription_found(value: SubscriptionSummary, failure: Failure | None = None) -> Case[SubscriptionSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_subscription_found, '__module__', "dex_connectors.recurly.recurlymock")

def get_subscription_not_found(value: SubscriptionSummary, failure: Failure | None = None) -> Case[SubscriptionSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_subscription_not_found, '__module__', "dex_connectors.recurly.recurlymock")

def get_subscription_provider_rejected(value: SubscriptionSummary, failure: Failure | None = None) -> Case[SubscriptionSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_subscription_provider_rejected, '__module__', "dex_connectors.recurly.recurlymock")

def get_subscription_invalid_response(value: SubscriptionSummary, failure: Failure | None = None) -> Case[SubscriptionSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_subscription_invalid_response, '__module__', "dex_connectors.recurly.recurlymock")

def get_subscription_defect(value: SubscriptionSummary, failure: Failure | None = None) -> Case[SubscriptionSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_subscription_defect, '__module__', "dex_connectors.recurly.recurlymock")

def get_subscription_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriptionSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_subscription_retry, '__module__', "dex_connectors.recurly.recurlymock")

def get_subscription_found_default() -> Case[SubscriptionSummary]:
    return Case.branch_result(FOUND, SubscriptionSummary(id='e28zov4fw0v2', state='active'))

setattr(get_subscription_found_default, '__module__', "dex_connectors.recurly.recurlymock")

def cancel_subscription_cancelled(value: SubscriptionSummary, failure: Failure | None = None) -> Case[SubscriptionSummary]:
    return Case.branch_result(CANCELLED, value, failure)

setattr(cancel_subscription_cancelled, '__module__', "dex_connectors.recurly.recurlymock")

def cancel_subscription_provider_rejected(value: SubscriptionSummary, failure: Failure | None = None) -> Case[SubscriptionSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(cancel_subscription_provider_rejected, '__module__', "dex_connectors.recurly.recurlymock")

def cancel_subscription_defect(value: SubscriptionSummary, failure: Failure | None = None) -> Case[SubscriptionSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(cancel_subscription_defect, '__module__', "dex_connectors.recurly.recurlymock")

def cancel_subscription_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriptionSummary]:
    return Case.retry(failure, after_seconds)

setattr(cancel_subscription_retry, '__module__', "dex_connectors.recurly.recurlymock")

def cancel_subscription_cancelled_default() -> Case[SubscriptionSummary]:
    return Case.branch_result(CANCELLED, SubscriptionSummary(id='e28zov4fw0v2', state='canceled'))

setattr(cancel_subscription_cancelled_default, '__module__', "dex_connectors.recurly.recurlymock")

def reactivate_subscription_reactivated(value: SubscriptionSummary, failure: Failure | None = None) -> Case[SubscriptionSummary]:
    return Case.branch_result(REACTIVATED, value, failure)

setattr(reactivate_subscription_reactivated, '__module__', "dex_connectors.recurly.recurlymock")

def reactivate_subscription_provider_rejected(value: SubscriptionSummary, failure: Failure | None = None) -> Case[SubscriptionSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(reactivate_subscription_provider_rejected, '__module__', "dex_connectors.recurly.recurlymock")

def reactivate_subscription_defect(value: SubscriptionSummary, failure: Failure | None = None) -> Case[SubscriptionSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(reactivate_subscription_defect, '__module__', "dex_connectors.recurly.recurlymock")

def reactivate_subscription_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriptionSummary]:
    return Case.retry(failure, after_seconds)

setattr(reactivate_subscription_retry, '__module__', "dex_connectors.recurly.recurlymock")

def reactivate_subscription_reactivated_default() -> Case[SubscriptionSummary]:
    return Case.branch_result(REACTIVATED, SubscriptionSummary(id='e28zov4fw0v2', state='active'))

setattr(reactivate_subscription_reactivated_default, '__module__', "dex_connectors.recurly.recurlymock")

def list_accounts_listed(value: AccountPage, failure: Failure | None = None) -> Case[AccountPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_accounts_listed, '__module__', "dex_connectors.recurly.recurlymock")

def list_accounts_provider_rejected(value: AccountPage, failure: Failure | None = None) -> Case[AccountPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_accounts_provider_rejected, '__module__', "dex_connectors.recurly.recurlymock")

def list_accounts_invalid_response(value: AccountPage, failure: Failure | None = None) -> Case[AccountPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_accounts_invalid_response, '__module__', "dex_connectors.recurly.recurlymock")

def list_accounts_defect(value: AccountPage, failure: Failure | None = None) -> Case[AccountPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_accounts_defect, '__module__', "dex_connectors.recurly.recurlymock")

def list_accounts_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountPage]:
    return Case.retry(failure, after_seconds)

setattr(list_accounts_retry, '__module__', "dex_connectors.recurly.recurlymock")

def list_accounts_listed_default() -> Case[AccountPage]:
    return Case.branch_result(LISTED, AccountPage(accounts=(AccountIdentity(id='e28zov4fw0v2', code='acme-corp'),), has_more=False))

setattr(list_accounts_listed_default, '__module__', "dex_connectors.recurly.recurlymock")

def set_account_time_zone_updated(value: AccountTimeZone, failure: Failure | None = None) -> Case[AccountTimeZone]:
    return Case.branch_result(UPDATED, value, failure)

setattr(set_account_time_zone_updated, '__module__', "dex_connectors.recurly.recurlymock")

def set_account_time_zone_provider_rejected(value: AccountTimeZone, failure: Failure | None = None) -> Case[AccountTimeZone]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(set_account_time_zone_provider_rejected, '__module__', "dex_connectors.recurly.recurlymock")

def set_account_time_zone_defect(value: AccountTimeZone, failure: Failure | None = None) -> Case[AccountTimeZone]:
    return Case.branch_result(DEFECT, value, failure)

setattr(set_account_time_zone_defect, '__module__', "dex_connectors.recurly.recurlymock")

def set_account_time_zone_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountTimeZone]:
    return Case.retry(failure, after_seconds)

setattr(set_account_time_zone_retry, '__module__', "dex_connectors.recurly.recurlymock")

def set_account_time_zone_updated_default() -> Case[AccountTimeZone]:
    return Case.branch_result(UPDATED, AccountTimeZone(id='e28zov4fw0v2', code='acme-corp', time_zone='America/Los_Angeles'))

setattr(set_account_time_zone_updated_default, '__module__', "dex_connectors.recurly.recurlymock")

def reactivate_account_reactivated(value: AccountLifecycle, failure: Failure | None = None) -> Case[AccountLifecycle]:
    return Case.branch_result(REACTIVATED, value, failure)

setattr(reactivate_account_reactivated, '__module__', "dex_connectors.recurly.recurlymock")

def reactivate_account_provider_rejected(value: AccountLifecycle, failure: Failure | None = None) -> Case[AccountLifecycle]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(reactivate_account_provider_rejected, '__module__', "dex_connectors.recurly.recurlymock")

def reactivate_account_defect(value: AccountLifecycle, failure: Failure | None = None) -> Case[AccountLifecycle]:
    return Case.branch_result(DEFECT, value, failure)

setattr(reactivate_account_defect, '__module__', "dex_connectors.recurly.recurlymock")

def reactivate_account_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountLifecycle]:
    return Case.retry(failure, after_seconds)

setattr(reactivate_account_retry, '__module__', "dex_connectors.recurly.recurlymock")

def reactivate_account_reactivated_default() -> Case[AccountLifecycle]:
    return Case.branch_result(REACTIVATED, AccountLifecycle(id='e28zov4fw0v2', code='acme-corp', state='active'))

setattr(reactivate_account_reactivated_default, '__module__', "dex_connectors.recurly.recurlymock")

def create_account_created(value: AccountIdentity, failure: Failure | None = None) -> Case[AccountIdentity]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_account_created, '__module__', "dex_connectors.recurly.recurlymock")

def create_account_provider_rejected(value: AccountIdentity, failure: Failure | None = None) -> Case[AccountIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_account_provider_rejected, '__module__', "dex_connectors.recurly.recurlymock")

def create_account_defect(value: AccountIdentity, failure: Failure | None = None) -> Case[AccountIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_account_defect, '__module__', "dex_connectors.recurly.recurlymock")

def create_account_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountIdentity]:
    return Case.retry(failure, after_seconds)

setattr(create_account_retry, '__module__', "dex_connectors.recurly.recurlymock")

def create_account_created_default() -> Case[AccountIdentity]:
    return Case.branch_result(CREATED, AccountIdentity(id='e28zov4fw0v2', code='dex_0123456789abcdef0123456789abcdef'))

setattr(create_account_created_default, '__module__', "dex_connectors.recurly.recurlymock")

def get_account_found(value: AccountIdentity, failure: Failure | None = None) -> Case[AccountIdentity]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_account_found, '__module__', "dex_connectors.recurly.recurlymock")

def get_account_not_found(value: AccountIdentity, failure: Failure | None = None) -> Case[AccountIdentity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_account_not_found, '__module__', "dex_connectors.recurly.recurlymock")

def get_account_provider_rejected(value: AccountIdentity, failure: Failure | None = None) -> Case[AccountIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_account_provider_rejected, '__module__', "dex_connectors.recurly.recurlymock")

def get_account_invalid_response(value: AccountIdentity, failure: Failure | None = None) -> Case[AccountIdentity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_account_invalid_response, '__module__', "dex_connectors.recurly.recurlymock")

def get_account_defect(value: AccountIdentity, failure: Failure | None = None) -> Case[AccountIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_account_defect, '__module__', "dex_connectors.recurly.recurlymock")

def get_account_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountIdentity]:
    return Case.retry(failure, after_seconds)

setattr(get_account_retry, '__module__', "dex_connectors.recurly.recurlymock")

def get_account_found_default() -> Case[AccountIdentity]:
    return Case.branch_result(FOUND, AccountIdentity(id='e28zov4fw0v2', code='acme-corp'))

setattr(get_account_found_default, '__module__', "dex_connectors.recurly.recurlymock")


class Mock:

    def __init__(self, connection_name: str = "recurly") -> None:
        self.list_invoices_script: Query[ListInvoicesInput, InvoicePage] = Query(LIST_INVOICES_DEFINITION)
        self.list_invoices_script.default(list_invoices_listed_default())
        self.get_invoice_script: Query[GetInvoiceInput, InvoiceSummary] = Query(GET_INVOICE_DEFINITION)
        self.get_invoice_script.default(get_invoice_found_default())
        self.list_plans_script: Query[ListPlansInput, PlanPage] = Query(LIST_PLANS_DEFINITION)
        self.list_plans_script.default(list_plans_listed_default())
        self.get_plan_script: Query[GetPlanInput, PlanSummary] = Query(GET_PLAN_DEFINITION)
        self.get_plan_script.default(get_plan_found_default())
        self.create_plan_script: Mutation[CreatePlanInput, PlanSummary] = Mutation(CREATE_PLAN_DEFINITION)
        self.create_plan_script.default(create_plan_created_default())
        self.rename_plan_script: Mutation[RenamePlanInput, PlanSummary] = Mutation(RENAME_PLAN_DEFINITION)
        self.rename_plan_script.default(rename_plan_renamed_default())
        self.delete_plan_script: Mutation[DeletePlanInput, DeletedPlan] = Mutation(DELETE_PLAN_DEFINITION)
        self.delete_plan_script.default(delete_plan_deleted_default())
        self.list_subscriptions_script: Query[ListSubscriptionsInput, SubscriptionPage] = Query(LIST_SUBSCRIPTIONS_DEFINITION)
        self.list_subscriptions_script.default(list_subscriptions_listed_default())
        self.get_subscription_script: Query[GetSubscriptionInput, SubscriptionSummary] = Query(GET_SUBSCRIPTION_DEFINITION)
        self.get_subscription_script.default(get_subscription_found_default())
        self.cancel_subscription_script: Mutation[CancelSubscriptionInput, SubscriptionSummary] = Mutation(CANCEL_SUBSCRIPTION_DEFINITION)
        self.cancel_subscription_script.default(cancel_subscription_cancelled_default())
        self.reactivate_subscription_script: Mutation[ReactivateSubscriptionInput, SubscriptionSummary] = Mutation(REACTIVATE_SUBSCRIPTION_DEFINITION)
        self.reactivate_subscription_script.default(reactivate_subscription_reactivated_default())
        self.list_accounts_script: Query[ListAccountsInput, AccountPage] = Query(LIST_ACCOUNTS_DEFINITION)
        self.list_accounts_script.default(list_accounts_listed_default())
        self.set_account_time_zone_script: Mutation[SetAccountTimeZoneInput, AccountTimeZone] = Mutation(SET_ACCOUNT_TIME_ZONE_DEFINITION)
        self.set_account_time_zone_script.default(set_account_time_zone_updated_default())
        self.reactivate_account_script: Mutation[ReactivateAccountInput, AccountLifecycle] = Mutation(REACTIVATE_ACCOUNT_DEFINITION)
        self.reactivate_account_script.default(reactivate_account_reactivated_default())
        self.create_account_script: Mutation[CreateAccountInput, AccountIdentity] = Mutation(CREATE_ACCOUNT_DEFINITION)
        self.create_account_script.default(create_account_created_default())
        self.get_account_script: Query[GetAccountInput, AccountIdentity] = Query(GET_ACCOUNT_DEFINITION)
        self.get_account_script.default(get_account_found_default())
        self._connection = new_connection_with_operations(
            list_invoices=self.list_invoices_script,
            get_invoice=self.get_invoice_script,
            list_plans=self.list_plans_script,
            get_plan=self.get_plan_script,
            create_plan=self.create_plan_script,
            rename_plan=self.rename_plan_script,
            delete_plan=self.delete_plan_script,
            list_subscriptions=self.list_subscriptions_script,
            get_subscription=self.get_subscription_script,
            cancel_subscription=self.cancel_subscription_script,
            reactivate_subscription=self.reactivate_subscription_script,
            list_accounts=self.list_accounts_script,
            set_account_time_zone=self.set_account_time_zone_script,
            reactivate_account=self.reactivate_account_script,
            create_account=self.create_account_script,
            get_account=self.get_account_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.recurly.recurlymock")

__all__ = [
    "Mock",
    "list_invoices_listed",
    "list_invoices_provider_rejected",
    "list_invoices_invalid_response",
    "list_invoices_defect",
    "list_invoices_retry",
    "list_invoices_listed_default",
    "get_invoice_found",
    "get_invoice_not_found",
    "get_invoice_provider_rejected",
    "get_invoice_invalid_response",
    "get_invoice_defect",
    "get_invoice_retry",
    "get_invoice_found_default",
    "list_plans_listed",
    "list_plans_provider_rejected",
    "list_plans_invalid_response",
    "list_plans_defect",
    "list_plans_retry",
    "list_plans_listed_default",
    "get_plan_found",
    "get_plan_not_found",
    "get_plan_provider_rejected",
    "get_plan_invalid_response",
    "get_plan_defect",
    "get_plan_retry",
    "get_plan_found_default",
    "create_plan_created",
    "create_plan_provider_rejected",
    "create_plan_defect",
    "create_plan_retry",
    "create_plan_created_default",
    "rename_plan_renamed",
    "rename_plan_provider_rejected",
    "rename_plan_defect",
    "rename_plan_retry",
    "rename_plan_renamed_default",
    "delete_plan_deleted",
    "delete_plan_provider_rejected",
    "delete_plan_defect",
    "delete_plan_retry",
    "delete_plan_deleted_default",
    "list_subscriptions_listed",
    "list_subscriptions_provider_rejected",
    "list_subscriptions_invalid_response",
    "list_subscriptions_defect",
    "list_subscriptions_retry",
    "list_subscriptions_listed_default",
    "get_subscription_found",
    "get_subscription_not_found",
    "get_subscription_provider_rejected",
    "get_subscription_invalid_response",
    "get_subscription_defect",
    "get_subscription_retry",
    "get_subscription_found_default",
    "cancel_subscription_cancelled",
    "cancel_subscription_provider_rejected",
    "cancel_subscription_defect",
    "cancel_subscription_retry",
    "cancel_subscription_cancelled_default",
    "reactivate_subscription_reactivated",
    "reactivate_subscription_provider_rejected",
    "reactivate_subscription_defect",
    "reactivate_subscription_retry",
    "reactivate_subscription_reactivated_default",
    "list_accounts_listed",
    "list_accounts_provider_rejected",
    "list_accounts_invalid_response",
    "list_accounts_defect",
    "list_accounts_retry",
    "list_accounts_listed_default",
    "set_account_time_zone_updated",
    "set_account_time_zone_provider_rejected",
    "set_account_time_zone_defect",
    "set_account_time_zone_retry",
    "set_account_time_zone_updated_default",
    "reactivate_account_reactivated",
    "reactivate_account_provider_rejected",
    "reactivate_account_defect",
    "reactivate_account_retry",
    "reactivate_account_reactivated_default",
    "create_account_created",
    "create_account_provider_rejected",
    "create_account_defect",
    "create_account_retry",
    "create_account_created_default",
    "get_account_found",
    "get_account_not_found",
    "get_account_provider_rejected",
    "get_account_invalid_response",
    "get_account_defect",
    "get_account_retry",
    "get_account_found_default",
]
