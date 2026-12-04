# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CANCEL_TRANSFER_DEFINITION, CREATE_BALANCE_DEFINITION, CREATE_QUOTE_DEFINITION, CREATE_TRANSFER_DEFINITION, GET_BALANCE_DEFINITION, GET_EXCHANGE_RATES_DEFINITION, GET_PROFILE_DEFINITION, GET_QUOTE_DEFINITION, GET_TRANSFER_DEFINITION, LIST_AVAILABLE_BALANCE_CURRENCIES_DEFINITION, LIST_BALANCES_DEFINITION, LIST_PAYIN_CURRENCIES_DEFINITION, LIST_PROFILES_DEFINITION, LIST_RECIPIENTS_DEFINITION
from ..models import BalanceSummary, BalancesOutput, CancelTransferInput, CreateBalanceInput, CreateQuoteInput, CreateTransferInput, ExchangeRatesOutput, GetBalanceInput, GetExchangeRatesInput, GetProfileInput, GetQuoteInput, GetTransferInput, ListBalancesInput, ListPayinCurrenciesInput, ListProfilesInput, ListRecipientsInput, PayinCurrenciesOutput, ProfileSummary, ProfilesOutput, QuoteSummary, RecipientsOutput, TransferStatus

class Connection:

    __slots__ = ('_list_profiles', '_get_profile', '_get_balance', '_create_balance', '_list_balances', '_list_available_balance_currencies', '_list_payin_currencies', '_list_recipients', '_get_exchange_rates', '_create_quote', '_get_quote', '_create_transfer', '_cancel_transfer', '_get_transfer', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_profiles: Query[ListProfilesInput, ProfilesOutput],
        get_profile: Query[GetProfileInput, ProfileSummary],
        get_balance: Query[GetBalanceInput, BalanceSummary],
        create_balance: Mutation[CreateBalanceInput, BalanceSummary],
        list_balances: Query[ListBalancesInput, BalancesOutput],
        list_available_balance_currencies: Query[ListPayinCurrenciesInput, PayinCurrenciesOutput],
        list_payin_currencies: Query[ListPayinCurrenciesInput, PayinCurrenciesOutput],
        list_recipients: Query[ListRecipientsInput, RecipientsOutput],
        get_exchange_rates: Query[GetExchangeRatesInput, ExchangeRatesOutput],
        create_quote: Mutation[CreateQuoteInput, QuoteSummary],
        get_quote: Query[GetQuoteInput, QuoteSummary],
        create_transfer: Mutation[CreateTransferInput, TransferStatus],
        cancel_transfer: Mutation[CancelTransferInput, TransferStatus],
        get_transfer: Query[GetTransferInput, TransferStatus],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_profiles is None or get_profile is None or get_balance is None or create_balance is None or list_balances is None or list_available_balance_currencies is None or list_payin_currencies is None or list_recipients is None or get_exchange_rates is None or create_quote is None or get_quote is None or create_transfer is None or cancel_transfer is None or get_transfer is None:
            raise ValueError("Wise Platform connection provider and operations are required")
        if list_profiles.definition().operation != LIST_PROFILES_DEFINITION.operation:
            raise ValueError("Wise Platform connection operation identity differs")
        if get_profile.definition().operation != GET_PROFILE_DEFINITION.operation:
            raise ValueError("Wise Platform connection operation identity differs")
        if get_balance.definition().operation != GET_BALANCE_DEFINITION.operation:
            raise ValueError("Wise Platform connection operation identity differs")
        if create_balance.definition().operation != CREATE_BALANCE_DEFINITION.operation:
            raise ValueError("Wise Platform connection operation identity differs")
        if list_balances.definition().operation != LIST_BALANCES_DEFINITION.operation:
            raise ValueError("Wise Platform connection operation identity differs")
        if list_available_balance_currencies.definition().operation != LIST_AVAILABLE_BALANCE_CURRENCIES_DEFINITION.operation:
            raise ValueError("Wise Platform connection operation identity differs")
        if list_payin_currencies.definition().operation != LIST_PAYIN_CURRENCIES_DEFINITION.operation:
            raise ValueError("Wise Platform connection operation identity differs")
        if list_recipients.definition().operation != LIST_RECIPIENTS_DEFINITION.operation:
            raise ValueError("Wise Platform connection operation identity differs")
        if get_exchange_rates.definition().operation != GET_EXCHANGE_RATES_DEFINITION.operation:
            raise ValueError("Wise Platform connection operation identity differs")
        if create_quote.definition().operation != CREATE_QUOTE_DEFINITION.operation:
            raise ValueError("Wise Platform connection operation identity differs")
        if get_quote.definition().operation != GET_QUOTE_DEFINITION.operation:
            raise ValueError("Wise Platform connection operation identity differs")
        if create_transfer.definition().operation != CREATE_TRANSFER_DEFINITION.operation:
            raise ValueError("Wise Platform connection operation identity differs")
        if cancel_transfer.definition().operation != CANCEL_TRANSFER_DEFINITION.operation:
            raise ValueError("Wise Platform connection operation identity differs")
        if get_transfer.definition().operation != GET_TRANSFER_DEFINITION.operation:
            raise ValueError("Wise Platform connection operation identity differs")
        self.reference = reference
        self._list_profiles = list_profiles
        self._get_profile = get_profile
        self._get_balance = get_balance
        self._create_balance = create_balance
        self._list_balances = list_balances
        self._list_available_balance_currencies = list_available_balance_currencies
        self._list_payin_currencies = list_payin_currencies
        self._list_recipients = list_recipients
        self._get_exchange_rates = get_exchange_rates
        self._create_quote = create_quote
        self._get_quote = get_quote
        self._create_transfer = create_transfer
        self._cancel_transfer = cancel_transfer
        self._get_transfer = get_transfer
        self._client = client

    def list_profiles(self) -> Query[ListProfilesInput, ProfilesOutput]:
        return self._list_profiles

    def get_profile(self) -> Query[GetProfileInput, ProfileSummary]:
        return self._get_profile

    def get_balance(self) -> Query[GetBalanceInput, BalanceSummary]:
        return self._get_balance

    def create_balance(self) -> Mutation[CreateBalanceInput, BalanceSummary]:
        return self._create_balance

    def list_balances(self) -> Query[ListBalancesInput, BalancesOutput]:
        return self._list_balances

    def list_available_balance_currencies(self) -> Query[ListPayinCurrenciesInput, PayinCurrenciesOutput]:
        return self._list_available_balance_currencies

    def list_payin_currencies(self) -> Query[ListPayinCurrenciesInput, PayinCurrenciesOutput]:
        return self._list_payin_currencies

    def list_recipients(self) -> Query[ListRecipientsInput, RecipientsOutput]:
        return self._list_recipients

    def get_exchange_rates(self) -> Query[GetExchangeRatesInput, ExchangeRatesOutput]:
        return self._get_exchange_rates

    def create_quote(self) -> Mutation[CreateQuoteInput, QuoteSummary]:
        return self._create_quote

    def get_quote(self) -> Query[GetQuoteInput, QuoteSummary]:
        return self._get_quote

    def create_transfer(self) -> Mutation[CreateTransferInput, TransferStatus]:
        return self._create_transfer

    def cancel_transfer(self) -> Mutation[CancelTransferInput, TransferStatus]:
        return self._cancel_transfer

    def get_transfer(self) -> Query[GetTransferInput, TransferStatus]:
        return self._get_transfer

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "wise.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Wise Platform connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.wise.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Wise Platform client is required")
    return Connection(reference, client.list_profiles(), client.get_profile(), client.get_balance(), client.create_balance(), client.list_balances(), client.list_available_balance_currencies(), client.list_payin_currencies(), client.list_recipients(), client.get_exchange_rates(), client.create_quote(), client.get_quote(), client.create_transfer(), client.cancel_transfer(), client.get_transfer(), client)

setattr(new_connection, '__module__', 'dex_connectors.wise.connection')


def new_connection_with_operations(
    list_profiles: Query[ListProfilesInput, ProfilesOutput],
    get_profile: Query[GetProfileInput, ProfileSummary],
    get_balance: Query[GetBalanceInput, BalanceSummary],
    create_balance: Mutation[CreateBalanceInput, BalanceSummary],
    list_balances: Query[ListBalancesInput, BalancesOutput],
    list_available_balance_currencies: Query[ListPayinCurrenciesInput, PayinCurrenciesOutput],
    list_payin_currencies: Query[ListPayinCurrenciesInput, PayinCurrenciesOutput],
    list_recipients: Query[ListRecipientsInput, RecipientsOutput],
    get_exchange_rates: Query[GetExchangeRatesInput, ExchangeRatesOutput],
    create_quote: Mutation[CreateQuoteInput, QuoteSummary],
    get_quote: Query[GetQuoteInput, QuoteSummary],
    create_transfer: Mutation[CreateTransferInput, TransferStatus],
    cancel_transfer: Mutation[CancelTransferInput, TransferStatus],
    get_transfer: Query[GetTransferInput, TransferStatus],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_profiles, get_profile, get_balance, create_balance, list_balances, list_available_balance_currencies, list_payin_currencies, list_recipients, get_exchange_rates, create_quote, get_quote, create_transfer, cancel_transfer, get_transfer)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.wise.connection')


class CredentialMaterialError(ValueError):
    "Stored Wise Platform credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Wise Platform stored credential does not match the connector credential fields")
        if set(material) - set(('api_token',)):
            raise CredentialMaterialError("Wise Platform stored credential does not match the connector credential fields")
        api_token = material.get("api_token")
        if api_token is not None and not (isinstance(api_token, str)):
            raise CredentialMaterialError("Wise Platform credential api_token has an invalid type")
        if not api_token:
            raise CredentialMaterialError("Wise Platform credential api_token is required")
        return Credentials(SecretString(api_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Wise Platform connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Wise Platform project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Wise Platform project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.wise.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Wise Platform configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Wise Platform configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Wise Platform configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Wise Platform configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
