# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Wise profile, balance, quote, and transfer Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.wise import (
    BalancesOutput,
    BalanceSummary,
    CancelTransferInput,
    Connection,
    CreateBalanceInput,
    CreateQuoteInput,
    CreateTransferInput,
    ExchangeRatesOutput,
    GetBalanceInput,
    GetExchangeRatesInput,
    GetProfileInput,
    GetQuoteInput,
    ListBalancesInput,
    ListPayinCurrenciesInput,
    ListProfilesInput,
    ListRecipientsInput,
    PayinCurrenciesOutput,
    ProfilesOutput,
    ProfileSummary,
    QuoteSummary,
    RecipientsOutput,
    TransferStatus,
    new_cancel_transfer_step,
    new_create_balance_step,
    new_create_quote_step,
    new_create_transfer_step,
    new_get_balance_step,
    new_get_exchange_rates_step,
    new_get_profile_step,
    new_get_quote_step,
    new_list_available_balance_currencies_step,
    new_list_balances_step,
    new_list_payin_currencies_step,
    new_list_profiles_step,
    new_list_recipients_step,
)

CONNECTION_NAME = "wise"


# dex:group group-id:wise group-label:"Wise"
# dex:explanation text:"Return the listed result."
class _ListProfilesCompleted(dex.Step[QueryResult[ProfilesOutput]]):
    def get_step_type(self) -> str:
        return "WiseListProfilesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ProfilesOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListProfilesFlow(dex.Flow[ListProfilesInput]):
    """List accessible profile IDs and types without personal details."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListProfilesCompleted()
        self._operation = new_list_profiles_step(
            step_type="WiseListProfiles",
            step_input_type=ListProfilesInput,
            annotations={
                "groupId": "wise",
                "groupLabel": "Wise",
                "explanation": "List accessible profile IDs and types without personal details.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WiseListProfilesPython"

    def get_steps(self) -> dex.StepList[ListProfilesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wise group-label:"Wise"
# dex:explanation text:"Return the found result."
class _GetProfileCompleted(dex.Step[QueryResult[ProfileSummary]]):
    def get_step_type(self) -> str:
        return "WiseGetProfileCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ProfileSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetProfileFlow(dex.Flow[GetProfileInput]):
    """Get a profile ID and type without personal details."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetProfileCompleted()
        self._operation = new_get_profile_step(
            step_type="WiseGetProfile",
            step_input_type=GetProfileInput,
            annotations={
                "groupId": "wise",
                "groupLabel": "Wise",
                "explanation": "Get a profile ID and type without personal details.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WiseGetProfilePython"

    def get_steps(self) -> dex.StepList[GetProfileInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wise group-label:"Wise"
# dex:explanation text:"Return the found result."
class _GetBalanceCompleted(dex.Step[QueryResult[BalanceSummary]]):
    def get_step_type(self) -> str:
        return "WiseGetBalanceCompleted"

    def execute(self, context: dex.Context, input: QueryResult[BalanceSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetBalanceFlow(dex.Flow[GetBalanceInput]):
    """Get one balance without bank account details."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetBalanceCompleted()
        self._operation = new_get_balance_step(
            step_type="WiseGetBalance",
            step_input_type=GetBalanceInput,
            annotations={
                "groupId": "wise",
                "groupLabel": "Wise",
                "explanation": "Get one balance without bank account details.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WiseGetBalancePython"

    def get_steps(self) -> dex.StepList[GetBalanceInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wise group-label:"Wise"
# dex:explanation text:"Return the created result."
class _CreateBalanceCompleted(dex.Step[MutationResult[BalanceSummary]]):
    def get_step_type(self) -> str:
        return "WiseCreateBalanceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[BalanceSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateBalanceFlow(dex.Flow[CreateBalanceInput]):
    """Open a standard or savings balance with Wise idempotency."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateBalanceCompleted()
        self._operation = new_create_balance_step(
            step_type="WiseCreateBalance",
            step_input_type=CreateBalanceInput,
            annotations={
                "groupId": "wise",
                "groupLabel": "Wise",
                "explanation": "Open a standard or savings balance with Wise idempotency.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WiseCreateBalancePython"

    def get_steps(self) -> dex.StepList[CreateBalanceInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wise group-label:"Wise"
# dex:explanation text:"Return the listed result."
class _ListBalancesCompleted(dex.Step[QueryResult[BalancesOutput]]):
    def get_step_type(self) -> str:
        return "WiseListBalancesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[BalancesOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListBalancesFlow(dex.Flow[ListBalancesInput]):
    """List balance IDs, currencies, types, and available amounts."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListBalancesCompleted()
        self._operation = new_list_balances_step(
            step_type="WiseListBalances",
            step_input_type=ListBalancesInput,
            annotations={
                "groupId": "wise",
                "groupLabel": "Wise",
                "explanation": "List balance IDs, currencies, types, and available amounts.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WiseListBalancesPython"

    def get_steps(self) -> dex.StepList[ListBalancesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wise group-label:"Wise"
# dex:explanation text:"Return the listed result."
class _ListAvailableBalanceCurrenciesCompleted(dex.Step[QueryResult[PayinCurrenciesOutput]]):
    def get_step_type(self) -> str:
        return "WiseListAvailableBalanceCurrenciesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PayinCurrenciesOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListAvailableBalanceCurrenciesFlow(dex.Flow[ListPayinCurrenciesInput]):
    """List currencies available for Wise balance accounts."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListAvailableBalanceCurrenciesCompleted()
        self._operation = new_list_available_balance_currencies_step(
            step_type="WiseListAvailableBalanceCurrencies",
            step_input_type=ListPayinCurrenciesInput,
            annotations={
                "groupId": "wise",
                "groupLabel": "Wise",
                "explanation": "List currencies available for Wise balance accounts.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WiseListAvailableBalanceCurrenciesPython"

    def get_steps(self) -> dex.StepList[ListPayinCurrenciesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wise group-label:"Wise"
# dex:explanation text:"Return the listed result."
class _ListPayinCurrenciesCompleted(dex.Step[QueryResult[PayinCurrenciesOutput]]):
    def get_step_type(self) -> str:
        return "WiseListPayinCurrenciesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PayinCurrenciesOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListPayinCurrenciesFlow(dex.Flow[ListPayinCurrenciesInput]):
    """List balance currencies with bank account details support."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListPayinCurrenciesCompleted()
        self._operation = new_list_payin_currencies_step(
            step_type="WiseListPayinCurrencies",
            step_input_type=ListPayinCurrenciesInput,
            annotations={
                "groupId": "wise",
                "groupLabel": "Wise",
                "explanation": "List balance currencies with bank account details support.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WiseListPayinCurrenciesPython"

    def get_steps(self) -> dex.StepList[ListPayinCurrenciesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wise group-label:"Wise"
# dex:explanation text:"Return the listed result."
class _ListRecipientsCompleted(dex.Step[QueryResult[RecipientsOutput]]):
    def get_step_type(self) -> str:
        return "WiseListRecipientsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[RecipientsOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListRecipientsFlow(dex.Flow[ListRecipientsInput]):
    """List recipient IDs and currencies without bank details."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListRecipientsCompleted()
        self._operation = new_list_recipients_step(
            step_type="WiseListRecipients",
            step_input_type=ListRecipientsInput,
            annotations={
                "groupId": "wise",
                "groupLabel": "Wise",
                "explanation": "List recipient IDs and currencies without bank details.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WiseListRecipientsPython"

    def get_steps(self) -> dex.StepList[ListRecipientsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wise group-label:"Wise"
# dex:explanation text:"Return the listed result."
class _GetExchangeRatesCompleted(dex.Step[QueryResult[ExchangeRatesOutput]]):
    def get_step_type(self) -> str:
        return "WiseGetExchangeRatesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ExchangeRatesOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetExchangeRatesFlow(dex.Flow[GetExchangeRatesInput]):
    """Get the current rates for a currency pair."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetExchangeRatesCompleted()
        self._operation = new_get_exchange_rates_step(
            step_type="WiseGetExchangeRates",
            step_input_type=GetExchangeRatesInput,
            annotations={
                "groupId": "wise",
                "groupLabel": "Wise",
                "explanation": "Get the current rates for a currency pair.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WiseGetExchangeRatesPython"

    def get_steps(self) -> dex.StepList[GetExchangeRatesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wise group-label:"Wise"
# dex:explanation text:"Return the created result."
class _CreateQuoteCompleted(dex.Step[MutationResult[QuoteSummary]]):
    def get_step_type(self) -> str:
        return "WiseCreateQuoteCompleted"

    def execute(self, context: dex.Context, input: MutationResult[QuoteSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateQuoteFlow(dex.Flow[CreateQuoteInput]):
    """Create a profile quote for one currency pair and amount."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateQuoteCompleted()
        self._operation = new_create_quote_step(
            step_type="WiseCreateQuote",
            step_input_type=CreateQuoteInput,
            annotations={
                "groupId": "wise",
                "groupLabel": "Wise",
                "explanation": "Create a profile quote for one currency pair and amount.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WiseCreateQuotePython"

    def get_steps(self) -> dex.StepList[CreateQuoteInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wise group-label:"Wise"
# dex:explanation text:"Return the found result."
class _GetQuoteCompleted(dex.Step[QueryResult[QuoteSummary]]):
    def get_step_type(self) -> str:
        return "WiseGetQuoteCompleted"

    def execute(self, context: dex.Context, input: QueryResult[QuoteSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetQuoteFlow(dex.Flow[GetQuoteInput]):
    """Get an authenticated quote without account details."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetQuoteCompleted()
        self._operation = new_get_quote_step(
            step_type="WiseGetQuote",
            step_input_type=GetQuoteInput,
            annotations={
                "groupId": "wise",
                "groupLabel": "Wise",
                "explanation": "Get an authenticated quote without account details.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WiseGetQuotePython"

    def get_steps(self) -> dex.StepList[GetQuoteInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wise group-label:"Wise"
# dex:explanation text:"Return the created result."
class _CreateTransferCompleted(dex.Step[MutationResult[TransferStatus]]):
    def get_step_type(self) -> str:
        return "WiseCreateTransferCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TransferStatus]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateTransferFlow(dex.Flow[CreateTransferInput]):
    """Create an unfunded transfer using a stable customer transaction ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateTransferCompleted()
        self._operation = new_create_transfer_step(
            step_type="WiseCreateTransfer",
            step_input_type=CreateTransferInput,
            annotations={
                "groupId": "wise",
                "groupLabel": "Wise",
                "explanation": "Create an unfunded transfer using a stable customer transaction ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WiseCreateTransferPython"

    def get_steps(self) -> dex.StepList[CreateTransferInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wise group-label:"Wise"
# dex:explanation text:"Return the cancelled result."
class _CancelTransferCompleted(dex.Step[MutationResult[TransferStatus]]):
    def get_step_type(self) -> str:
        return "WiseCancelTransferCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TransferStatus]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CancelTransferFlow(dex.Flow[CancelTransferInput]):
    """Cancel an unfunded transfer when Wise permits cancellation."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CancelTransferCompleted()
        self._operation = new_cancel_transfer_step(
            step_type="WiseCancelTransfer",
            step_input_type=CancelTransferInput,
            annotations={
                "groupId": "wise",
                "groupLabel": "Wise",
                "explanation": "Cancel an unfunded transfer when Wise permits cancellation.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            cancelled=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WiseCancelTransferPython"

    def get_steps(self) -> dex.StepList[CancelTransferInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
