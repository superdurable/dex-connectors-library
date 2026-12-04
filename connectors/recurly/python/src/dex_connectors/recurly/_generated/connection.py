# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CANCEL_SUBSCRIPTION_DEFINITION, CREATE_ACCOUNT_DEFINITION, CREATE_PLAN_DEFINITION, DELETE_PLAN_DEFINITION, GET_ACCOUNT_DEFINITION, GET_INVOICE_DEFINITION, GET_PLAN_DEFINITION, GET_SUBSCRIPTION_DEFINITION, LIST_ACCOUNTS_DEFINITION, LIST_INVOICES_DEFINITION, LIST_PLANS_DEFINITION, LIST_SUBSCRIPTIONS_DEFINITION, REACTIVATE_ACCOUNT_DEFINITION, REACTIVATE_SUBSCRIPTION_DEFINITION, RENAME_PLAN_DEFINITION, SET_ACCOUNT_TIME_ZONE_DEFINITION
from ..models import AccountIdentity, AccountLifecycle, AccountPage, AccountTimeZone, CancelSubscriptionInput, CreateAccountInput, CreatePlanInput, DeletePlanInput, DeletedPlan, GetAccountInput, GetInvoiceInput, GetPlanInput, GetSubscriptionInput, InvoicePage, InvoiceSummary, ListAccountsInput, ListInvoicesInput, ListPlansInput, ListSubscriptionsInput, PlanPage, PlanSummary, ReactivateAccountInput, ReactivateSubscriptionInput, RenamePlanInput, SetAccountTimeZoneInput, SubscriptionPage, SubscriptionSummary

class Connection:

    __slots__ = ('_list_invoices', '_get_invoice', '_list_plans', '_get_plan', '_create_plan', '_rename_plan', '_delete_plan', '_list_subscriptions', '_get_subscription', '_cancel_subscription', '_reactivate_subscription', '_list_accounts', '_set_account_time_zone', '_reactivate_account', '_create_account', '_get_account', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_invoices: Query[ListInvoicesInput, InvoicePage],
        get_invoice: Query[GetInvoiceInput, InvoiceSummary],
        list_plans: Query[ListPlansInput, PlanPage],
        get_plan: Query[GetPlanInput, PlanSummary],
        create_plan: Mutation[CreatePlanInput, PlanSummary],
        rename_plan: Mutation[RenamePlanInput, PlanSummary],
        delete_plan: Mutation[DeletePlanInput, DeletedPlan],
        list_subscriptions: Query[ListSubscriptionsInput, SubscriptionPage],
        get_subscription: Query[GetSubscriptionInput, SubscriptionSummary],
        cancel_subscription: Mutation[CancelSubscriptionInput, SubscriptionSummary],
        reactivate_subscription: Mutation[ReactivateSubscriptionInput, SubscriptionSummary],
        list_accounts: Query[ListAccountsInput, AccountPage],
        set_account_time_zone: Mutation[SetAccountTimeZoneInput, AccountTimeZone],
        reactivate_account: Mutation[ReactivateAccountInput, AccountLifecycle],
        create_account: Mutation[CreateAccountInput, AccountIdentity],
        get_account: Query[GetAccountInput, AccountIdentity],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_invoices is None or get_invoice is None or list_plans is None or get_plan is None or create_plan is None or rename_plan is None or delete_plan is None or list_subscriptions is None or get_subscription is None or cancel_subscription is None or reactivate_subscription is None or list_accounts is None or set_account_time_zone is None or reactivate_account is None or create_account is None or get_account is None:
            raise ValueError("Recurly connection provider and operations are required")
        if list_invoices.definition().operation != LIST_INVOICES_DEFINITION.operation:
            raise ValueError("Recurly connection operation identity differs")
        if get_invoice.definition().operation != GET_INVOICE_DEFINITION.operation:
            raise ValueError("Recurly connection operation identity differs")
        if list_plans.definition().operation != LIST_PLANS_DEFINITION.operation:
            raise ValueError("Recurly connection operation identity differs")
        if get_plan.definition().operation != GET_PLAN_DEFINITION.operation:
            raise ValueError("Recurly connection operation identity differs")
        if create_plan.definition().operation != CREATE_PLAN_DEFINITION.operation:
            raise ValueError("Recurly connection operation identity differs")
        if rename_plan.definition().operation != RENAME_PLAN_DEFINITION.operation:
            raise ValueError("Recurly connection operation identity differs")
        if delete_plan.definition().operation != DELETE_PLAN_DEFINITION.operation:
            raise ValueError("Recurly connection operation identity differs")
        if list_subscriptions.definition().operation != LIST_SUBSCRIPTIONS_DEFINITION.operation:
            raise ValueError("Recurly connection operation identity differs")
        if get_subscription.definition().operation != GET_SUBSCRIPTION_DEFINITION.operation:
            raise ValueError("Recurly connection operation identity differs")
        if cancel_subscription.definition().operation != CANCEL_SUBSCRIPTION_DEFINITION.operation:
            raise ValueError("Recurly connection operation identity differs")
        if reactivate_subscription.definition().operation != REACTIVATE_SUBSCRIPTION_DEFINITION.operation:
            raise ValueError("Recurly connection operation identity differs")
        if list_accounts.definition().operation != LIST_ACCOUNTS_DEFINITION.operation:
            raise ValueError("Recurly connection operation identity differs")
        if set_account_time_zone.definition().operation != SET_ACCOUNT_TIME_ZONE_DEFINITION.operation:
            raise ValueError("Recurly connection operation identity differs")
        if reactivate_account.definition().operation != REACTIVATE_ACCOUNT_DEFINITION.operation:
            raise ValueError("Recurly connection operation identity differs")
        if create_account.definition().operation != CREATE_ACCOUNT_DEFINITION.operation:
            raise ValueError("Recurly connection operation identity differs")
        if get_account.definition().operation != GET_ACCOUNT_DEFINITION.operation:
            raise ValueError("Recurly connection operation identity differs")
        self.reference = reference
        self._list_invoices = list_invoices
        self._get_invoice = get_invoice
        self._list_plans = list_plans
        self._get_plan = get_plan
        self._create_plan = create_plan
        self._rename_plan = rename_plan
        self._delete_plan = delete_plan
        self._list_subscriptions = list_subscriptions
        self._get_subscription = get_subscription
        self._cancel_subscription = cancel_subscription
        self._reactivate_subscription = reactivate_subscription
        self._list_accounts = list_accounts
        self._set_account_time_zone = set_account_time_zone
        self._reactivate_account = reactivate_account
        self._create_account = create_account
        self._get_account = get_account
        self._client = client

    def list_invoices(self) -> Query[ListInvoicesInput, InvoicePage]:
        return self._list_invoices

    def get_invoice(self) -> Query[GetInvoiceInput, InvoiceSummary]:
        return self._get_invoice

    def list_plans(self) -> Query[ListPlansInput, PlanPage]:
        return self._list_plans

    def get_plan(self) -> Query[GetPlanInput, PlanSummary]:
        return self._get_plan

    def create_plan(self) -> Mutation[CreatePlanInput, PlanSummary]:
        return self._create_plan

    def rename_plan(self) -> Mutation[RenamePlanInput, PlanSummary]:
        return self._rename_plan

    def delete_plan(self) -> Mutation[DeletePlanInput, DeletedPlan]:
        return self._delete_plan

    def list_subscriptions(self) -> Query[ListSubscriptionsInput, SubscriptionPage]:
        return self._list_subscriptions

    def get_subscription(self) -> Query[GetSubscriptionInput, SubscriptionSummary]:
        return self._get_subscription

    def cancel_subscription(self) -> Mutation[CancelSubscriptionInput, SubscriptionSummary]:
        return self._cancel_subscription

    def reactivate_subscription(self) -> Mutation[ReactivateSubscriptionInput, SubscriptionSummary]:
        return self._reactivate_subscription

    def list_accounts(self) -> Query[ListAccountsInput, AccountPage]:
        return self._list_accounts

    def set_account_time_zone(self) -> Mutation[SetAccountTimeZoneInput, AccountTimeZone]:
        return self._set_account_time_zone

    def reactivate_account(self) -> Mutation[ReactivateAccountInput, AccountLifecycle]:
        return self._reactivate_account

    def create_account(self) -> Mutation[CreateAccountInput, AccountIdentity]:
        return self._create_account

    def get_account(self) -> Query[GetAccountInput, AccountIdentity]:
        return self._get_account

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "recurly.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Recurly connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.recurly.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Recurly client is required")
    return Connection(reference, client.list_invoices(), client.get_invoice(), client.list_plans(), client.get_plan(), client.create_plan(), client.rename_plan(), client.delete_plan(), client.list_subscriptions(), client.get_subscription(), client.cancel_subscription(), client.reactivate_subscription(), client.list_accounts(), client.set_account_time_zone(), client.reactivate_account(), client.create_account(), client.get_account(), client)

setattr(new_connection, '__module__', 'dex_connectors.recurly.connection')


def new_connection_with_operations(
    list_invoices: Query[ListInvoicesInput, InvoicePage],
    get_invoice: Query[GetInvoiceInput, InvoiceSummary],
    list_plans: Query[ListPlansInput, PlanPage],
    get_plan: Query[GetPlanInput, PlanSummary],
    create_plan: Mutation[CreatePlanInput, PlanSummary],
    rename_plan: Mutation[RenamePlanInput, PlanSummary],
    delete_plan: Mutation[DeletePlanInput, DeletedPlan],
    list_subscriptions: Query[ListSubscriptionsInput, SubscriptionPage],
    get_subscription: Query[GetSubscriptionInput, SubscriptionSummary],
    cancel_subscription: Mutation[CancelSubscriptionInput, SubscriptionSummary],
    reactivate_subscription: Mutation[ReactivateSubscriptionInput, SubscriptionSummary],
    list_accounts: Query[ListAccountsInput, AccountPage],
    set_account_time_zone: Mutation[SetAccountTimeZoneInput, AccountTimeZone],
    reactivate_account: Mutation[ReactivateAccountInput, AccountLifecycle],
    create_account: Mutation[CreateAccountInput, AccountIdentity],
    get_account: Query[GetAccountInput, AccountIdentity],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_invoices, get_invoice, list_plans, get_plan, create_plan, rename_plan, delete_plan, list_subscriptions, get_subscription, cancel_subscription, reactivate_subscription, list_accounts, set_account_time_zone, reactivate_account, create_account, get_account)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.recurly.connection')


class CredentialMaterialError(ValueError):
    "Stored Recurly credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("Recurly stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Recurly stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Recurly credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Recurly credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Recurly connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Recurly project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Recurly project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.recurly.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Recurly configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Recurly configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Recurly configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Recurly configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
