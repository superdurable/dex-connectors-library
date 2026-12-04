# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RepeatOnUnknown,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "wise"
PROVIDER = "wise"
LIST_PROFILES_OPERATION_ID = "listProfiles"
GET_PROFILE_OPERATION_ID = "getProfile"
GET_BALANCE_OPERATION_ID = "getBalance"
CREATE_BALANCE_OPERATION_ID = "createBalance"
LIST_BALANCES_OPERATION_ID = "listBalances"
LIST_AVAILABLE_BALANCE_CURRENCIES_OPERATION_ID = "listAvailableBalanceCurrencies"
LIST_PAYIN_CURRENCIES_OPERATION_ID = "listPayinCurrencies"
LIST_RECIPIENTS_OPERATION_ID = "listRecipients"
GET_EXCHANGE_RATES_OPERATION_ID = "getExchangeRates"
CREATE_QUOTE_OPERATION_ID = "createQuote"
GET_QUOTE_OPERATION_ID = "getQuote"
CREATE_TRANSFER_OPERATION_ID = "createTransfer"
CANCEL_TRANSFER_OPERATION_ID = "cancelTransfer"
GET_TRANSFER_OPERATION_ID = "getTransfer"
CANCELLED = "cancelled"
CREATED = "created"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
UNCERTAIN = "uncertain"

LIST_PROFILES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PROFILES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Wise listed accessible profiles.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wise rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Wise returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_PROFILE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PROFILE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Wise returned the profile.", False),
        BranchDefinition(NOT_FOUND, "Wise did not expose the profile.", True),
        BranchDefinition(PROVIDER_REJECTED, "Wise rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Wise returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_BALANCE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_BALANCE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Wise returned the balance account.", False),
        BranchDefinition(NOT_FOUND, "Wise did not expose the balance.", True),
        BranchDefinition(PROVIDER_REJECTED, "Wise rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Wise returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_BALANCE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_BALANCE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Wise opened the balance account.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wise rejected balance creation.", True),
        BranchDefinition(INVALID_RESPONSE, "Wise returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_BALANCES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_BALANCES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Wise listed balance accounts.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wise rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Wise returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_AVAILABLE_BALANCE_CURRENCIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_AVAILABLE_BALANCE_CURRENCIES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Wise listed available balance currencies.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wise rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Wise returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_PAYIN_CURRENCIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PAYIN_CURRENCIES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Wise listed payin currencies.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wise rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Wise returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_RECIPIENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_RECIPIENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Wise listed recipients.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wise rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Wise returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_EXCHANGE_RATES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_EXCHANGE_RATES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Wise returned exchange rates.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wise rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Wise returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_QUOTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_QUOTE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Wise created the quote.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wise rejected the quote request.", True),
        BranchDefinition(UNCERTAIN, "A quote may have been created but cannot be identified.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

GET_QUOTE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_QUOTE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Wise returned the quote.", False),
        BranchDefinition(NOT_FOUND, "Wise did not expose the quote.", True),
        BranchDefinition(PROVIDER_REJECTED, "Wise rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Wise returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_TRANSFER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TRANSFER_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Wise created the unfunded transfer.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wise rejected the transfer.", True),
        BranchDefinition(INVALID_RESPONSE, "Wise returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CANCEL_TRANSFER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CANCEL_TRANSFER_OPERATION_ID),
    (
        BranchDefinition(CANCELLED, "Wise cancelled the transfer.", False),
        BranchDefinition(NOT_FOUND, "Wise did not expose the transfer.", True),
        BranchDefinition(PROVIDER_REJECTED, "Wise refused cancellation.", True),
        BranchDefinition(INVALID_RESPONSE, "Wise returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_TRANSFER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TRANSFER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Wise returned the transfer.", False),
        BranchDefinition(NOT_FOUND, "Wise did not expose the transfer.", True),
        BranchDefinition(PROVIDER_REJECTED, "Wise conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Wise returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
