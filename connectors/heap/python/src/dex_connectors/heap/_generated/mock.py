# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation

from ..connection import Connection, new_connection_with_operations
from ..models import AccountPropertiesResult, EventTracked, SetAccountPropertiesInput, SetUserPropertiesInput, TrackEventInput, UserPropertiesResult
from .definitions import CONNECTOR_ID, ACCEPTED, DEFECT, INVALID_RESPONSE, PROVIDER_REJECTED, SET_ACCOUNT_PROPERTIES_DEFINITION, SET_USER_PROPERTIES_DEFINITION, TRACKED, TRACK_EVENT_DEFINITION

def set_user_properties_accepted(value: UserPropertiesResult, failure: Failure | None = None) -> Case[UserPropertiesResult]:
    return Case.branch_result(ACCEPTED, value, failure)

setattr(set_user_properties_accepted, '__module__', "dex_connectors.heap.heapmock")

def set_user_properties_provider_rejected(value: UserPropertiesResult, failure: Failure | None = None) -> Case[UserPropertiesResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(set_user_properties_provider_rejected, '__module__', "dex_connectors.heap.heapmock")

def set_user_properties_invalid_response(value: UserPropertiesResult, failure: Failure | None = None) -> Case[UserPropertiesResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(set_user_properties_invalid_response, '__module__', "dex_connectors.heap.heapmock")

def set_user_properties_defect(value: UserPropertiesResult, failure: Failure | None = None) -> Case[UserPropertiesResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(set_user_properties_defect, '__module__', "dex_connectors.heap.heapmock")

def set_user_properties_retry(failure: Failure, after_seconds: float = 0) -> Case[UserPropertiesResult]:
    return Case.retry(failure, after_seconds)

setattr(set_user_properties_retry, '__module__', "dex_connectors.heap.heapmock")

def set_user_properties_accepted_default() -> Case[UserPropertiesResult]:
    return Case.branch_result(ACCEPTED, UserPropertiesResult(accepted=True))

setattr(set_user_properties_accepted_default, '__module__', "dex_connectors.heap.heapmock")

def set_account_properties_accepted(value: AccountPropertiesResult, failure: Failure | None = None) -> Case[AccountPropertiesResult]:
    return Case.branch_result(ACCEPTED, value, failure)

setattr(set_account_properties_accepted, '__module__', "dex_connectors.heap.heapmock")

def set_account_properties_provider_rejected(value: AccountPropertiesResult, failure: Failure | None = None) -> Case[AccountPropertiesResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(set_account_properties_provider_rejected, '__module__', "dex_connectors.heap.heapmock")

def set_account_properties_invalid_response(value: AccountPropertiesResult, failure: Failure | None = None) -> Case[AccountPropertiesResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(set_account_properties_invalid_response, '__module__', "dex_connectors.heap.heapmock")

def set_account_properties_defect(value: AccountPropertiesResult, failure: Failure | None = None) -> Case[AccountPropertiesResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(set_account_properties_defect, '__module__', "dex_connectors.heap.heapmock")

def set_account_properties_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountPropertiesResult]:
    return Case.retry(failure, after_seconds)

setattr(set_account_properties_retry, '__module__', "dex_connectors.heap.heapmock")

def set_account_properties_accepted_default() -> Case[AccountPropertiesResult]:
    return Case.branch_result(ACCEPTED, AccountPropertiesResult(accepted=True))

setattr(set_account_properties_accepted_default, '__module__', "dex_connectors.heap.heapmock")

def track_event_tracked(value: EventTracked, failure: Failure | None = None) -> Case[EventTracked]:
    return Case.branch_result(TRACKED, value, failure)

setattr(track_event_tracked, '__module__', "dex_connectors.heap.heapmock")

def track_event_provider_rejected(value: EventTracked, failure: Failure | None = None) -> Case[EventTracked]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(track_event_provider_rejected, '__module__', "dex_connectors.heap.heapmock")

def track_event_invalid_response(value: EventTracked, failure: Failure | None = None) -> Case[EventTracked]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(track_event_invalid_response, '__module__', "dex_connectors.heap.heapmock")

def track_event_defect(value: EventTracked, failure: Failure | None = None) -> Case[EventTracked]:
    return Case.branch_result(DEFECT, value, failure)

setattr(track_event_defect, '__module__', "dex_connectors.heap.heapmock")

def track_event_retry(failure: Failure, after_seconds: float = 0) -> Case[EventTracked]:
    return Case.retry(failure, after_seconds)

setattr(track_event_retry, '__module__', "dex_connectors.heap.heapmock")

def track_event_tracked_default() -> Case[EventTracked]:
    return Case.branch_result(TRACKED, EventTracked(accepted=True))

setattr(track_event_tracked_default, '__module__', "dex_connectors.heap.heapmock")


class Mock:

    def __init__(self, connection_name: str = "heap") -> None:
        self.set_user_properties_script: Mutation[SetUserPropertiesInput, UserPropertiesResult] = Mutation(SET_USER_PROPERTIES_DEFINITION)
        self.set_user_properties_script.default(set_user_properties_accepted_default())
        self.set_account_properties_script: Mutation[SetAccountPropertiesInput, AccountPropertiesResult] = Mutation(SET_ACCOUNT_PROPERTIES_DEFINITION)
        self.set_account_properties_script.default(set_account_properties_accepted_default())
        self.track_event_script: Mutation[TrackEventInput, EventTracked] = Mutation(TRACK_EVENT_DEFINITION)
        self.track_event_script.default(track_event_tracked_default())
        self._connection = new_connection_with_operations(
            set_user_properties=self.set_user_properties_script,
            set_account_properties=self.set_account_properties_script,
            track_event=self.track_event_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.heap.heapmock")

__all__ = [
    "Mock",
    "set_user_properties_accepted",
    "set_user_properties_provider_rejected",
    "set_user_properties_invalid_response",
    "set_user_properties_defect",
    "set_user_properties_retry",
    "set_user_properties_accepted_default",
    "set_account_properties_accepted",
    "set_account_properties_provider_rejected",
    "set_account_properties_invalid_response",
    "set_account_properties_defect",
    "set_account_properties_retry",
    "set_account_properties_accepted_default",
    "track_event_tracked",
    "track_event_provider_rejected",
    "track_event_invalid_response",
    "track_event_defect",
    "track_event_retry",
    "track_event_tracked_default",
]
