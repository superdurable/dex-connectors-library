# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

import dex
from dex_connectors.sdk import (
    MutationResult,
    MutationStep,
    MutationStepConfig,
    QueryResult,
    QueryStep,
    QueryStepConfig,
    StepAnnotations,
)

from ..connection import Connection
from ..models import BalanceSummary, BalancesOutput, CancelTransferInput, CreateBalanceInput, CreateQuoteInput, CreateTransferInput, ExchangeRatesOutput, GetBalanceInput, GetExchangeRatesInput, GetProfileInput, GetQuoteInput, GetTransferInput, ListBalancesInput, ListPayinCurrenciesInput, ListProfilesInput, ListRecipientsInput, PayinCurrenciesOutput, ProfileSummary, ProfilesOutput, QuoteSummary, RecipientsOutput, TransferStatus

StepInput = TypeVar("StepInput")

def new_list_profiles_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListProfilesInput],
    listed: dex.StepTarget[QueryResult[ProfilesOutput]],
    provider_rejected: dex.StepTarget[QueryResult[ProfilesOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ProfilesOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[ProfilesOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ProfilesOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListProfilesInput, ProfilesOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wise Platform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wise Platform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wise Platform Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_profiles"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_profiles_step, '__module__', 'dex_connectors.wise.steps')

def new_get_profile_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetProfileInput],
    found: dex.StepTarget[QueryResult[ProfileSummary]],
    not_found: dex.StepTarget[QueryResult[ProfileSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ProfileSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ProfileSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[ProfileSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ProfileSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetProfileInput, ProfileSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wise Platform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wise Platform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wise Platform Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_profile"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_profile_step, '__module__', 'dex_connectors.wise.steps')

def new_get_balance_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetBalanceInput],
    found: dex.StepTarget[QueryResult[BalanceSummary]],
    not_found: dex.StepTarget[QueryResult[BalanceSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[BalanceSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[BalanceSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[BalanceSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[BalanceSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetBalanceInput, BalanceSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wise Platform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wise Platform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wise Platform Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_balance"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_balance_step, '__module__', 'dex_connectors.wise.steps')

def new_create_balance_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateBalanceInput],
    created: dex.StepTarget[MutationResult[BalanceSummary]],
    provider_rejected: dex.StepTarget[MutationResult[BalanceSummary]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[BalanceSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[BalanceSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[BalanceSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateBalanceInput, BalanceSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wise Platform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wise Platform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wise Platform Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_balance"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_create_balance_step, '__module__', 'dex_connectors.wise.steps')

def new_list_balances_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListBalancesInput],
    listed: dex.StepTarget[QueryResult[BalancesOutput]],
    provider_rejected: dex.StepTarget[QueryResult[BalancesOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[BalancesOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[BalancesOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[BalancesOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListBalancesInput, BalancesOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wise Platform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wise Platform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wise Platform Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_balances"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_balances_step, '__module__', 'dex_connectors.wise.steps')

def new_list_available_balance_currencies_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListPayinCurrenciesInput],
    listed: dex.StepTarget[QueryResult[PayinCurrenciesOutput]],
    provider_rejected: dex.StepTarget[QueryResult[PayinCurrenciesOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PayinCurrenciesOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[PayinCurrenciesOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PayinCurrenciesOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListPayinCurrenciesInput, PayinCurrenciesOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wise Platform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wise Platform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wise Platform Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_available_balance_currencies"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_available_balance_currencies_step, '__module__', 'dex_connectors.wise.steps')

def new_list_payin_currencies_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListPayinCurrenciesInput],
    listed: dex.StepTarget[QueryResult[PayinCurrenciesOutput]],
    provider_rejected: dex.StepTarget[QueryResult[PayinCurrenciesOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PayinCurrenciesOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[PayinCurrenciesOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PayinCurrenciesOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListPayinCurrenciesInput, PayinCurrenciesOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wise Platform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wise Platform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wise Platform Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_payin_currencies"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_payin_currencies_step, '__module__', 'dex_connectors.wise.steps')

def new_list_recipients_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListRecipientsInput],
    listed: dex.StepTarget[QueryResult[RecipientsOutput]],
    provider_rejected: dex.StepTarget[QueryResult[RecipientsOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[RecipientsOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[RecipientsOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[RecipientsOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListRecipientsInput, RecipientsOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wise Platform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wise Platform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wise Platform Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_recipients"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_recipients_step, '__module__', 'dex_connectors.wise.steps')

def new_get_exchange_rates_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetExchangeRatesInput],
    listed: dex.StepTarget[QueryResult[ExchangeRatesOutput]],
    provider_rejected: dex.StepTarget[QueryResult[ExchangeRatesOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ExchangeRatesOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[ExchangeRatesOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ExchangeRatesOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetExchangeRatesInput, ExchangeRatesOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wise Platform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wise Platform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wise Platform Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_exchange_rates"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_exchange_rates_step, '__module__', 'dex_connectors.wise.steps')

def new_create_quote_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateQuoteInput],
    created: dex.StepTarget[MutationResult[QuoteSummary]],
    provider_rejected: dex.StepTarget[MutationResult[QuoteSummary]] | None = None,
    uncertain: dex.StepTarget[MutationResult[QuoteSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[QuoteSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[QuoteSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateQuoteInput, QuoteSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wise Platform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wise Platform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wise Platform Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_quote"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_quote_step, '__module__', 'dex_connectors.wise.steps')

def new_get_quote_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetQuoteInput],
    found: dex.StepTarget[QueryResult[QuoteSummary]],
    not_found: dex.StepTarget[QueryResult[QuoteSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[QuoteSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[QuoteSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[QuoteSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[QuoteSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetQuoteInput, QuoteSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wise Platform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wise Platform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wise Platform Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_quote"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_quote_step, '__module__', 'dex_connectors.wise.steps')

def new_create_transfer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateTransferInput],
    created: dex.StepTarget[MutationResult[TransferStatus]],
    provider_rejected: dex.StepTarget[MutationResult[TransferStatus]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[TransferStatus]] | None = None,
    defect: dex.StepTarget[MutationResult[TransferStatus]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TransferStatus]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateTransferInput, TransferStatus]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wise Platform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wise Platform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wise Platform Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_transfer"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_create_transfer_step, '__module__', 'dex_connectors.wise.steps')

def new_cancel_transfer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CancelTransferInput],
    cancelled: dex.StepTarget[MutationResult[TransferStatus]],
    not_found: dex.StepTarget[MutationResult[TransferStatus]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[TransferStatus]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[TransferStatus]] | None = None,
    defect: dex.StepTarget[MutationResult[TransferStatus]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TransferStatus]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CancelTransferInput, TransferStatus]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wise Platform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wise Platform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wise Platform Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "cancelled": cancelled,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "cancel_transfer"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_cancel_transfer_step, '__module__', 'dex_connectors.wise.steps')

def new_get_transfer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetTransferInput],
    found: dex.StepTarget[QueryResult[TransferStatus]],
    not_found: dex.StepTarget[QueryResult[TransferStatus]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[TransferStatus]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TransferStatus]] | None = None,
    defect: dex.StepTarget[QueryResult[TransferStatus]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TransferStatus]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetTransferInput, TransferStatus]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wise Platform Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wise Platform Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wise Platform Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_transfer"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_transfer_step, '__module__', 'dex_connectors.wise.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
