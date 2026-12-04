# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import BalanceSummary, BalancesOutput, CancelTransferInput, CreateBalanceInput, CreateQuoteInput, CreateTransferInput, ExchangeRate, ExchangeRatesOutput, GetBalanceInput, GetExchangeRatesInput, GetProfileInput, GetQuoteInput, GetTransferInput, ListBalancesInput, ListPayinCurrenciesInput, ListProfilesInput, ListRecipientsInput, PayinCurrenciesOutput, ProfileSummary, ProfilesOutput, QuoteSummary, RecipientSummary, RecipientsOutput, TransferStatus
from .definitions import CONNECTOR_ID, CANCELLED, CANCEL_TRANSFER_DEFINITION, CREATED, CREATE_BALANCE_DEFINITION, CREATE_QUOTE_DEFINITION, CREATE_TRANSFER_DEFINITION, DEFECT, FOUND, GET_BALANCE_DEFINITION, GET_EXCHANGE_RATES_DEFINITION, GET_PROFILE_DEFINITION, GET_QUOTE_DEFINITION, GET_TRANSFER_DEFINITION, INVALID_RESPONSE, LISTED, LIST_AVAILABLE_BALANCE_CURRENCIES_DEFINITION, LIST_BALANCES_DEFINITION, LIST_PAYIN_CURRENCIES_DEFINITION, LIST_PROFILES_DEFINITION, LIST_RECIPIENTS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UNCERTAIN

def list_profiles_listed(value: ProfilesOutput, failure: Failure | None = None) -> Case[ProfilesOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_profiles_listed, '__module__', "dex_connectors.wise.wisemock")

def list_profiles_provider_rejected(value: ProfilesOutput, failure: Failure | None = None) -> Case[ProfilesOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_profiles_provider_rejected, '__module__', "dex_connectors.wise.wisemock")

def list_profiles_invalid_response(value: ProfilesOutput, failure: Failure | None = None) -> Case[ProfilesOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_profiles_invalid_response, '__module__', "dex_connectors.wise.wisemock")

def list_profiles_defect(value: ProfilesOutput, failure: Failure | None = None) -> Case[ProfilesOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_profiles_defect, '__module__', "dex_connectors.wise.wisemock")

def list_profiles_retry(failure: Failure, after_seconds: float = 0) -> Case[ProfilesOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_profiles_retry, '__module__', "dex_connectors.wise.wisemock")

def list_profiles_default_list_profiles() -> Case[ProfilesOutput]:
    return Case.branch_result(LISTED, ProfilesOutput(profiles=(ProfileSummary(id='101', type='business'),)))

setattr(list_profiles_default_list_profiles, '__module__', "dex_connectors.wise.wisemock")

def get_profile_found(value: ProfileSummary, failure: Failure | None = None) -> Case[ProfileSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_profile_found, '__module__', "dex_connectors.wise.wisemock")

def get_profile_not_found(value: ProfileSummary, failure: Failure | None = None) -> Case[ProfileSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_profile_not_found, '__module__', "dex_connectors.wise.wisemock")

def get_profile_provider_rejected(value: ProfileSummary, failure: Failure | None = None) -> Case[ProfileSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_profile_provider_rejected, '__module__', "dex_connectors.wise.wisemock")

def get_profile_invalid_response(value: ProfileSummary, failure: Failure | None = None) -> Case[ProfileSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_profile_invalid_response, '__module__', "dex_connectors.wise.wisemock")

def get_profile_defect(value: ProfileSummary, failure: Failure | None = None) -> Case[ProfileSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_profile_defect, '__module__', "dex_connectors.wise.wisemock")

def get_profile_retry(failure: Failure, after_seconds: float = 0) -> Case[ProfileSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_profile_retry, '__module__', "dex_connectors.wise.wisemock")

def get_profile_default_get_profile() -> Case[ProfileSummary]:
    return Case.branch_result(FOUND, ProfileSummary(id='101', type='business'))

setattr(get_profile_default_get_profile, '__module__', "dex_connectors.wise.wisemock")

def get_balance_found(value: BalanceSummary, failure: Failure | None = None) -> Case[BalanceSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_balance_found, '__module__', "dex_connectors.wise.wisemock")

def get_balance_not_found(value: BalanceSummary, failure: Failure | None = None) -> Case[BalanceSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_balance_not_found, '__module__', "dex_connectors.wise.wisemock")

def get_balance_provider_rejected(value: BalanceSummary, failure: Failure | None = None) -> Case[BalanceSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_balance_provider_rejected, '__module__', "dex_connectors.wise.wisemock")

def get_balance_invalid_response(value: BalanceSummary, failure: Failure | None = None) -> Case[BalanceSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_balance_invalid_response, '__module__', "dex_connectors.wise.wisemock")

def get_balance_defect(value: BalanceSummary, failure: Failure | None = None) -> Case[BalanceSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_balance_defect, '__module__', "dex_connectors.wise.wisemock")

def get_balance_retry(failure: Failure, after_seconds: float = 0) -> Case[BalanceSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_balance_retry, '__module__', "dex_connectors.wise.wisemock")

def get_balance_default_get_balance() -> Case[BalanceSummary]:
    return Case.branch_result(FOUND, BalanceSummary(id='301', currency='EUR', type='STANDARD', available_amount=12.5))

setattr(get_balance_default_get_balance, '__module__', "dex_connectors.wise.wisemock")

def create_balance_created(value: BalanceSummary, failure: Failure | None = None) -> Case[BalanceSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_balance_created, '__module__', "dex_connectors.wise.wisemock")

def create_balance_provider_rejected(value: BalanceSummary, failure: Failure | None = None) -> Case[BalanceSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_balance_provider_rejected, '__module__', "dex_connectors.wise.wisemock")

def create_balance_invalid_response(value: BalanceSummary, failure: Failure | None = None) -> Case[BalanceSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_balance_invalid_response, '__module__', "dex_connectors.wise.wisemock")

def create_balance_defect(value: BalanceSummary, failure: Failure | None = None) -> Case[BalanceSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_balance_defect, '__module__', "dex_connectors.wise.wisemock")

def create_balance_retry(failure: Failure, after_seconds: float = 0) -> Case[BalanceSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_balance_retry, '__module__', "dex_connectors.wise.wisemock")

def create_balance_default_create_balance() -> Case[BalanceSummary]:
    return Case.branch_result(CREATED, BalanceSummary(id='301', currency='EUR', type='STANDARD', available_amount=0))

setattr(create_balance_default_create_balance, '__module__', "dex_connectors.wise.wisemock")

def list_balances_listed(value: BalancesOutput, failure: Failure | None = None) -> Case[BalancesOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_balances_listed, '__module__', "dex_connectors.wise.wisemock")

def list_balances_provider_rejected(value: BalancesOutput, failure: Failure | None = None) -> Case[BalancesOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_balances_provider_rejected, '__module__', "dex_connectors.wise.wisemock")

def list_balances_invalid_response(value: BalancesOutput, failure: Failure | None = None) -> Case[BalancesOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_balances_invalid_response, '__module__', "dex_connectors.wise.wisemock")

def list_balances_defect(value: BalancesOutput, failure: Failure | None = None) -> Case[BalancesOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_balances_defect, '__module__', "dex_connectors.wise.wisemock")

def list_balances_retry(failure: Failure, after_seconds: float = 0) -> Case[BalancesOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_balances_retry, '__module__', "dex_connectors.wise.wisemock")

def list_balances_default_list_balances() -> Case[BalancesOutput]:
    return Case.branch_result(LISTED, BalancesOutput(balances=(BalanceSummary(id='301', currency='EUR', type='STANDARD', available_amount=12.5),)))

setattr(list_balances_default_list_balances, '__module__', "dex_connectors.wise.wisemock")

def list_available_balance_currencies_listed(value: PayinCurrenciesOutput, failure: Failure | None = None) -> Case[PayinCurrenciesOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_available_balance_currencies_listed, '__module__', "dex_connectors.wise.wisemock")

def list_available_balance_currencies_provider_rejected(value: PayinCurrenciesOutput, failure: Failure | None = None) -> Case[PayinCurrenciesOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_available_balance_currencies_provider_rejected, '__module__', "dex_connectors.wise.wisemock")

def list_available_balance_currencies_invalid_response(value: PayinCurrenciesOutput, failure: Failure | None = None) -> Case[PayinCurrenciesOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_available_balance_currencies_invalid_response, '__module__', "dex_connectors.wise.wisemock")

def list_available_balance_currencies_defect(value: PayinCurrenciesOutput, failure: Failure | None = None) -> Case[PayinCurrenciesOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_available_balance_currencies_defect, '__module__', "dex_connectors.wise.wisemock")

def list_available_balance_currencies_retry(failure: Failure, after_seconds: float = 0) -> Case[PayinCurrenciesOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_available_balance_currencies_retry, '__module__', "dex_connectors.wise.wisemock")

def list_available_balance_currencies_default_list_available_balance_currencies() -> Case[PayinCurrenciesOutput]:
    return Case.branch_result(LISTED, PayinCurrenciesOutput(currencies=('EUR', 'GBP', 'USD')))

setattr(list_available_balance_currencies_default_list_available_balance_currencies, '__module__', "dex_connectors.wise.wisemock")

def list_payin_currencies_listed(value: PayinCurrenciesOutput, failure: Failure | None = None) -> Case[PayinCurrenciesOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_payin_currencies_listed, '__module__', "dex_connectors.wise.wisemock")

def list_payin_currencies_provider_rejected(value: PayinCurrenciesOutput, failure: Failure | None = None) -> Case[PayinCurrenciesOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_payin_currencies_provider_rejected, '__module__', "dex_connectors.wise.wisemock")

def list_payin_currencies_invalid_response(value: PayinCurrenciesOutput, failure: Failure | None = None) -> Case[PayinCurrenciesOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_payin_currencies_invalid_response, '__module__', "dex_connectors.wise.wisemock")

def list_payin_currencies_defect(value: PayinCurrenciesOutput, failure: Failure | None = None) -> Case[PayinCurrenciesOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_payin_currencies_defect, '__module__', "dex_connectors.wise.wisemock")

def list_payin_currencies_retry(failure: Failure, after_seconds: float = 0) -> Case[PayinCurrenciesOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_payin_currencies_retry, '__module__', "dex_connectors.wise.wisemock")

def list_payin_currencies_default_list_payin_currencies() -> Case[PayinCurrenciesOutput]:
    return Case.branch_result(LISTED, PayinCurrenciesOutput(currencies=('EUR', 'GBP', 'USD')))

setattr(list_payin_currencies_default_list_payin_currencies, '__module__', "dex_connectors.wise.wisemock")

def list_recipients_listed(value: RecipientsOutput, failure: Failure | None = None) -> Case[RecipientsOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_recipients_listed, '__module__', "dex_connectors.wise.wisemock")

def list_recipients_provider_rejected(value: RecipientsOutput, failure: Failure | None = None) -> Case[RecipientsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_recipients_provider_rejected, '__module__', "dex_connectors.wise.wisemock")

def list_recipients_invalid_response(value: RecipientsOutput, failure: Failure | None = None) -> Case[RecipientsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_recipients_invalid_response, '__module__', "dex_connectors.wise.wisemock")

def list_recipients_defect(value: RecipientsOutput, failure: Failure | None = None) -> Case[RecipientsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_recipients_defect, '__module__', "dex_connectors.wise.wisemock")

def list_recipients_retry(failure: Failure, after_seconds: float = 0) -> Case[RecipientsOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_recipients_retry, '__module__', "dex_connectors.wise.wisemock")

def list_recipients_default_list_recipients() -> Case[RecipientsOutput]:
    return Case.branch_result(LISTED, RecipientsOutput(recipients=(RecipientSummary(id='201', currency='EUR', active=True),)))

setattr(list_recipients_default_list_recipients, '__module__', "dex_connectors.wise.wisemock")

def get_exchange_rates_listed(value: ExchangeRatesOutput, failure: Failure | None = None) -> Case[ExchangeRatesOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(get_exchange_rates_listed, '__module__', "dex_connectors.wise.wisemock")

def get_exchange_rates_provider_rejected(value: ExchangeRatesOutput, failure: Failure | None = None) -> Case[ExchangeRatesOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_exchange_rates_provider_rejected, '__module__', "dex_connectors.wise.wisemock")

def get_exchange_rates_invalid_response(value: ExchangeRatesOutput, failure: Failure | None = None) -> Case[ExchangeRatesOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_exchange_rates_invalid_response, '__module__', "dex_connectors.wise.wisemock")

def get_exchange_rates_defect(value: ExchangeRatesOutput, failure: Failure | None = None) -> Case[ExchangeRatesOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_exchange_rates_defect, '__module__', "dex_connectors.wise.wisemock")

def get_exchange_rates_retry(failure: Failure, after_seconds: float = 0) -> Case[ExchangeRatesOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_exchange_rates_retry, '__module__', "dex_connectors.wise.wisemock")

def get_exchange_rates_default_get_exchange_rates() -> Case[ExchangeRatesOutput]:
    return Case.branch_result(LISTED, ExchangeRatesOutput(rates=(ExchangeRate(source='EUR', target='USD', rate=1.1, time='2026-11-17T00:00:00Z'),)))

setattr(get_exchange_rates_default_get_exchange_rates, '__module__', "dex_connectors.wise.wisemock")

def create_quote_created(value: QuoteSummary, failure: Failure | None = None) -> Case[QuoteSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_quote_created, '__module__', "dex_connectors.wise.wisemock")

def create_quote_provider_rejected(value: QuoteSummary, failure: Failure | None = None) -> Case[QuoteSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_quote_provider_rejected, '__module__', "dex_connectors.wise.wisemock")

def create_quote_uncertain(value: QuoteSummary, failure: Failure) -> Case[QuoteSummary]:
    return Case.uncertain(value, failure)

setattr(create_quote_uncertain, '__module__', "dex_connectors.wise.wisemock")

def create_quote_defect(value: QuoteSummary, failure: Failure | None = None) -> Case[QuoteSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_quote_defect, '__module__', "dex_connectors.wise.wisemock")

def create_quote_retry(failure: Failure, after_seconds: float = 0) -> Case[QuoteSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_quote_retry, '__module__', "dex_connectors.wise.wisemock")

def create_quote_default_create_quote() -> Case[QuoteSummary]:
    return Case.branch_result(CREATED, QuoteSummary(id='11144c35-9fe8-4c32-b7fd-d05c2a7734bf', source_currency='GBP', target_currency='USD'))

setattr(create_quote_default_create_quote, '__module__', "dex_connectors.wise.wisemock")

def get_quote_found(value: QuoteSummary, failure: Failure | None = None) -> Case[QuoteSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_quote_found, '__module__', "dex_connectors.wise.wisemock")

def get_quote_not_found(value: QuoteSummary, failure: Failure | None = None) -> Case[QuoteSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_quote_not_found, '__module__', "dex_connectors.wise.wisemock")

def get_quote_provider_rejected(value: QuoteSummary, failure: Failure | None = None) -> Case[QuoteSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_quote_provider_rejected, '__module__', "dex_connectors.wise.wisemock")

def get_quote_invalid_response(value: QuoteSummary, failure: Failure | None = None) -> Case[QuoteSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_quote_invalid_response, '__module__', "dex_connectors.wise.wisemock")

def get_quote_defect(value: QuoteSummary, failure: Failure | None = None) -> Case[QuoteSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_quote_defect, '__module__', "dex_connectors.wise.wisemock")

def get_quote_retry(failure: Failure, after_seconds: float = 0) -> Case[QuoteSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_quote_retry, '__module__', "dex_connectors.wise.wisemock")

def get_quote_default_get_quote() -> Case[QuoteSummary]:
    return Case.branch_result(FOUND, QuoteSummary(id='11144c35-9fe8-4c32-b7fd-d05c2a7734bf', source_currency='GBP', target_currency='USD'))

setattr(get_quote_default_get_quote, '__module__', "dex_connectors.wise.wisemock")

def create_transfer_created(value: TransferStatus, failure: Failure | None = None) -> Case[TransferStatus]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_transfer_created, '__module__', "dex_connectors.wise.wisemock")

def create_transfer_provider_rejected(value: TransferStatus, failure: Failure | None = None) -> Case[TransferStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_transfer_provider_rejected, '__module__', "dex_connectors.wise.wisemock")

def create_transfer_invalid_response(value: TransferStatus, failure: Failure | None = None) -> Case[TransferStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_transfer_invalid_response, '__module__', "dex_connectors.wise.wisemock")

def create_transfer_defect(value: TransferStatus, failure: Failure | None = None) -> Case[TransferStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_transfer_defect, '__module__', "dex_connectors.wise.wisemock")

def create_transfer_retry(failure: Failure, after_seconds: float = 0) -> Case[TransferStatus]:
    return Case.retry(failure, after_seconds)

setattr(create_transfer_retry, '__module__', "dex_connectors.wise.wisemock")

def create_transfer_default_create_transfer() -> Case[TransferStatus]:
    return Case.branch_result(CREATED, TransferStatus(id='16521632', source_currency='EUR', status='incoming_payment_waiting'))

setattr(create_transfer_default_create_transfer, '__module__', "dex_connectors.wise.wisemock")

def cancel_transfer_cancelled(value: TransferStatus, failure: Failure | None = None) -> Case[TransferStatus]:
    return Case.branch_result(CANCELLED, value, failure)

setattr(cancel_transfer_cancelled, '__module__', "dex_connectors.wise.wisemock")

def cancel_transfer_not_found(value: TransferStatus, failure: Failure | None = None) -> Case[TransferStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(cancel_transfer_not_found, '__module__', "dex_connectors.wise.wisemock")

def cancel_transfer_provider_rejected(value: TransferStatus, failure: Failure | None = None) -> Case[TransferStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(cancel_transfer_provider_rejected, '__module__', "dex_connectors.wise.wisemock")

def cancel_transfer_invalid_response(value: TransferStatus, failure: Failure | None = None) -> Case[TransferStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(cancel_transfer_invalid_response, '__module__', "dex_connectors.wise.wisemock")

def cancel_transfer_defect(value: TransferStatus, failure: Failure | None = None) -> Case[TransferStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(cancel_transfer_defect, '__module__', "dex_connectors.wise.wisemock")

def cancel_transfer_retry(failure: Failure, after_seconds: float = 0) -> Case[TransferStatus]:
    return Case.retry(failure, after_seconds)

setattr(cancel_transfer_retry, '__module__', "dex_connectors.wise.wisemock")

def cancel_transfer_default_cancel_transfer() -> Case[TransferStatus]:
    return Case.branch_result(CANCELLED, TransferStatus(id='16521632', source_currency='EUR', status='cancelled'))

setattr(cancel_transfer_default_cancel_transfer, '__module__', "dex_connectors.wise.wisemock")

def get_transfer_found(value: TransferStatus, failure: Failure | None = None) -> Case[TransferStatus]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_transfer_found, '__module__', "dex_connectors.wise.wisemock")

def get_transfer_not_found(value: TransferStatus, failure: Failure | None = None) -> Case[TransferStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_transfer_not_found, '__module__', "dex_connectors.wise.wisemock")

def get_transfer_provider_rejected(value: TransferStatus, failure: Failure | None = None) -> Case[TransferStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_transfer_provider_rejected, '__module__', "dex_connectors.wise.wisemock")

def get_transfer_invalid_response(value: TransferStatus, failure: Failure | None = None) -> Case[TransferStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_transfer_invalid_response, '__module__', "dex_connectors.wise.wisemock")

def get_transfer_defect(value: TransferStatus, failure: Failure | None = None) -> Case[TransferStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_transfer_defect, '__module__', "dex_connectors.wise.wisemock")

def get_transfer_retry(failure: Failure, after_seconds: float = 0) -> Case[TransferStatus]:
    return Case.retry(failure, after_seconds)

setattr(get_transfer_retry, '__module__', "dex_connectors.wise.wisemock")

def get_transfer_found_default() -> Case[TransferStatus]:
    return Case.branch_result(FOUND, TransferStatus(id='16521632', source_currency='EUR', status='incoming_payment_waiting'))

setattr(get_transfer_found_default, '__module__', "dex_connectors.wise.wisemock")


class Mock:

    def __init__(self, connection_name: str = "wise") -> None:
        self.list_profiles_script: Query[ListProfilesInput, ProfilesOutput] = Query(LIST_PROFILES_DEFINITION)
        self.list_profiles_script.default(list_profiles_default_list_profiles())
        self.get_profile_script: Query[GetProfileInput, ProfileSummary] = Query(GET_PROFILE_DEFINITION)
        self.get_profile_script.default(get_profile_default_get_profile())
        self.get_balance_script: Query[GetBalanceInput, BalanceSummary] = Query(GET_BALANCE_DEFINITION)
        self.get_balance_script.default(get_balance_default_get_balance())
        self.create_balance_script: Mutation[CreateBalanceInput, BalanceSummary] = Mutation(CREATE_BALANCE_DEFINITION)
        self.create_balance_script.default(create_balance_default_create_balance())
        self.list_balances_script: Query[ListBalancesInput, BalancesOutput] = Query(LIST_BALANCES_DEFINITION)
        self.list_balances_script.default(list_balances_default_list_balances())
        self.list_available_balance_currencies_script: Query[ListPayinCurrenciesInput, PayinCurrenciesOutput] = Query(LIST_AVAILABLE_BALANCE_CURRENCIES_DEFINITION)
        self.list_available_balance_currencies_script.default(list_available_balance_currencies_default_list_available_balance_currencies())
        self.list_payin_currencies_script: Query[ListPayinCurrenciesInput, PayinCurrenciesOutput] = Query(LIST_PAYIN_CURRENCIES_DEFINITION)
        self.list_payin_currencies_script.default(list_payin_currencies_default_list_payin_currencies())
        self.list_recipients_script: Query[ListRecipientsInput, RecipientsOutput] = Query(LIST_RECIPIENTS_DEFINITION)
        self.list_recipients_script.default(list_recipients_default_list_recipients())
        self.get_exchange_rates_script: Query[GetExchangeRatesInput, ExchangeRatesOutput] = Query(GET_EXCHANGE_RATES_DEFINITION)
        self.get_exchange_rates_script.default(get_exchange_rates_default_get_exchange_rates())
        self.create_quote_script: Mutation[CreateQuoteInput, QuoteSummary] = Mutation(CREATE_QUOTE_DEFINITION)
        self.create_quote_script.default(create_quote_default_create_quote())
        self.get_quote_script: Query[GetQuoteInput, QuoteSummary] = Query(GET_QUOTE_DEFINITION)
        self.get_quote_script.default(get_quote_default_get_quote())
        self.create_transfer_script: Mutation[CreateTransferInput, TransferStatus] = Mutation(CREATE_TRANSFER_DEFINITION)
        self.create_transfer_script.default(create_transfer_default_create_transfer())
        self.cancel_transfer_script: Mutation[CancelTransferInput, TransferStatus] = Mutation(CANCEL_TRANSFER_DEFINITION)
        self.cancel_transfer_script.default(cancel_transfer_default_cancel_transfer())
        self.get_transfer_script: Query[GetTransferInput, TransferStatus] = Query(GET_TRANSFER_DEFINITION)
        self.get_transfer_script.default(get_transfer_found_default())
        self._connection = new_connection_with_operations(
            list_profiles=self.list_profiles_script,
            get_profile=self.get_profile_script,
            get_balance=self.get_balance_script,
            create_balance=self.create_balance_script,
            list_balances=self.list_balances_script,
            list_available_balance_currencies=self.list_available_balance_currencies_script,
            list_payin_currencies=self.list_payin_currencies_script,
            list_recipients=self.list_recipients_script,
            get_exchange_rates=self.get_exchange_rates_script,
            create_quote=self.create_quote_script,
            get_quote=self.get_quote_script,
            create_transfer=self.create_transfer_script,
            cancel_transfer=self.cancel_transfer_script,
            get_transfer=self.get_transfer_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.wise.wisemock")

__all__ = [
    "Mock",
    "list_profiles_listed",
    "list_profiles_provider_rejected",
    "list_profiles_invalid_response",
    "list_profiles_defect",
    "list_profiles_retry",
    "list_profiles_default_list_profiles",
    "get_profile_found",
    "get_profile_not_found",
    "get_profile_provider_rejected",
    "get_profile_invalid_response",
    "get_profile_defect",
    "get_profile_retry",
    "get_profile_default_get_profile",
    "get_balance_found",
    "get_balance_not_found",
    "get_balance_provider_rejected",
    "get_balance_invalid_response",
    "get_balance_defect",
    "get_balance_retry",
    "get_balance_default_get_balance",
    "create_balance_created",
    "create_balance_provider_rejected",
    "create_balance_invalid_response",
    "create_balance_defect",
    "create_balance_retry",
    "create_balance_default_create_balance",
    "list_balances_listed",
    "list_balances_provider_rejected",
    "list_balances_invalid_response",
    "list_balances_defect",
    "list_balances_retry",
    "list_balances_default_list_balances",
    "list_available_balance_currencies_listed",
    "list_available_balance_currencies_provider_rejected",
    "list_available_balance_currencies_invalid_response",
    "list_available_balance_currencies_defect",
    "list_available_balance_currencies_retry",
    "list_available_balance_currencies_default_list_available_balance_currencies",
    "list_payin_currencies_listed",
    "list_payin_currencies_provider_rejected",
    "list_payin_currencies_invalid_response",
    "list_payin_currencies_defect",
    "list_payin_currencies_retry",
    "list_payin_currencies_default_list_payin_currencies",
    "list_recipients_listed",
    "list_recipients_provider_rejected",
    "list_recipients_invalid_response",
    "list_recipients_defect",
    "list_recipients_retry",
    "list_recipients_default_list_recipients",
    "get_exchange_rates_listed",
    "get_exchange_rates_provider_rejected",
    "get_exchange_rates_invalid_response",
    "get_exchange_rates_defect",
    "get_exchange_rates_retry",
    "get_exchange_rates_default_get_exchange_rates",
    "create_quote_created",
    "create_quote_provider_rejected",
    "create_quote_uncertain",
    "create_quote_defect",
    "create_quote_retry",
    "create_quote_default_create_quote",
    "get_quote_found",
    "get_quote_not_found",
    "get_quote_provider_rejected",
    "get_quote_invalid_response",
    "get_quote_defect",
    "get_quote_retry",
    "get_quote_default_get_quote",
    "create_transfer_created",
    "create_transfer_provider_rejected",
    "create_transfer_invalid_response",
    "create_transfer_defect",
    "create_transfer_retry",
    "create_transfer_default_create_transfer",
    "cancel_transfer_cancelled",
    "cancel_transfer_not_found",
    "cancel_transfer_provider_rejected",
    "cancel_transfer_invalid_response",
    "cancel_transfer_defect",
    "cancel_transfer_retry",
    "cancel_transfer_default_cancel_transfer",
    "get_transfer_found",
    "get_transfer_not_found",
    "get_transfer_provider_rejected",
    "get_transfer_invalid_response",
    "get_transfer_defect",
    "get_transfer_retry",
    "get_transfer_found_default",
]
