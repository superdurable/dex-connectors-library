# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import DeleteUserInput, GetUserByIDInput, GetUserInput, SubscribeUserToListInput, TrackEventInput, UnsubscribeUserFromListInput, UpsertUserInput, UserIdentity, UserWriteResult
from .definitions import CONNECTOR_ID, DEFECT, DELETED, DELETE_USER_DEFINITION, FOUND, GET_USER_BY_ID_DEFINITION, GET_USER_DEFINITION, INVALID_RESPONSE, NOT_FOUND, PROVIDER_REJECTED, SUBSCRIBED, SUBSCRIBE_USER_TO_LIST_DEFINITION, TRACKED, TRACK_EVENT_DEFINITION, UNSUBSCRIBED, UNSUBSCRIBE_USER_FROM_LIST_DEFINITION, UPDATED, UPSERT_USER_DEFINITION

def get_user_found(value: UserIdentity, failure: Failure | None = None) -> Case[UserIdentity]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_user_found, '__module__', "dex_connectors.iterable.iterablemock")

def get_user_not_found(value: UserIdentity, failure: Failure | None = None) -> Case[UserIdentity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_user_not_found, '__module__', "dex_connectors.iterable.iterablemock")

def get_user_provider_rejected(value: UserIdentity, failure: Failure | None = None) -> Case[UserIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_user_provider_rejected, '__module__', "dex_connectors.iterable.iterablemock")

def get_user_invalid_response(value: UserIdentity, failure: Failure | None = None) -> Case[UserIdentity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_user_invalid_response, '__module__', "dex_connectors.iterable.iterablemock")

def get_user_defect(value: UserIdentity, failure: Failure | None = None) -> Case[UserIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_user_defect, '__module__', "dex_connectors.iterable.iterablemock")

def get_user_retry(failure: Failure, after_seconds: float = 0) -> Case[UserIdentity]:
    return Case.retry(failure, after_seconds)

setattr(get_user_retry, '__module__', "dex_connectors.iterable.iterablemock")

def get_user_found_default() -> Case[UserIdentity]:
    return Case.branch_result(FOUND, UserIdentity(email='user@example.com', user_id='example-user-id'))

setattr(get_user_found_default, '__module__', "dex_connectors.iterable.iterablemock")

def get_user_by_id_found(value: UserIdentity, failure: Failure | None = None) -> Case[UserIdentity]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_user_by_id_found, '__module__', "dex_connectors.iterable.iterablemock")

def get_user_by_id_not_found(value: UserIdentity, failure: Failure | None = None) -> Case[UserIdentity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_user_by_id_not_found, '__module__', "dex_connectors.iterable.iterablemock")

def get_user_by_id_provider_rejected(value: UserIdentity, failure: Failure | None = None) -> Case[UserIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_user_by_id_provider_rejected, '__module__', "dex_connectors.iterable.iterablemock")

def get_user_by_id_invalid_response(value: UserIdentity, failure: Failure | None = None) -> Case[UserIdentity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_user_by_id_invalid_response, '__module__', "dex_connectors.iterable.iterablemock")

def get_user_by_id_defect(value: UserIdentity, failure: Failure | None = None) -> Case[UserIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_user_by_id_defect, '__module__', "dex_connectors.iterable.iterablemock")

def get_user_by_id_retry(failure: Failure, after_seconds: float = 0) -> Case[UserIdentity]:
    return Case.retry(failure, after_seconds)

setattr(get_user_by_id_retry, '__module__', "dex_connectors.iterable.iterablemock")

def get_user_by_id_found_default() -> Case[UserIdentity]:
    return Case.branch_result(FOUND, UserIdentity(email='user@example.com', user_id='example-user-id'))

setattr(get_user_by_id_found_default, '__module__', "dex_connectors.iterable.iterablemock")

def track_event_tracked(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(TRACKED, value, failure)

setattr(track_event_tracked, '__module__', "dex_connectors.iterable.iterablemock")

def track_event_provider_rejected(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(track_event_provider_rejected, '__module__', "dex_connectors.iterable.iterablemock")

def track_event_invalid_response(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(track_event_invalid_response, '__module__', "dex_connectors.iterable.iterablemock")

def track_event_defect(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(track_event_defect, '__module__', "dex_connectors.iterable.iterablemock")

def track_event_retry(failure: Failure, after_seconds: float = 0) -> Case[UserWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(track_event_retry, '__module__', "dex_connectors.iterable.iterablemock")

def track_event_tracked_default() -> Case[UserWriteResult]:
    return Case.branch_result(TRACKED, UserWriteResult(accepted=True))

setattr(track_event_tracked_default, '__module__', "dex_connectors.iterable.iterablemock")

def subscribe_user_to_list_subscribed(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(SUBSCRIBED, value, failure)

setattr(subscribe_user_to_list_subscribed, '__module__', "dex_connectors.iterable.iterablemock")

def subscribe_user_to_list_provider_rejected(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(subscribe_user_to_list_provider_rejected, '__module__', "dex_connectors.iterable.iterablemock")

def subscribe_user_to_list_invalid_response(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(subscribe_user_to_list_invalid_response, '__module__', "dex_connectors.iterable.iterablemock")

def subscribe_user_to_list_defect(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(subscribe_user_to_list_defect, '__module__', "dex_connectors.iterable.iterablemock")

def subscribe_user_to_list_retry(failure: Failure, after_seconds: float = 0) -> Case[UserWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(subscribe_user_to_list_retry, '__module__', "dex_connectors.iterable.iterablemock")

def subscribe_user_to_list_subscribed_default() -> Case[UserWriteResult]:
    return Case.branch_result(SUBSCRIBED, UserWriteResult(accepted=True))

setattr(subscribe_user_to_list_subscribed_default, '__module__', "dex_connectors.iterable.iterablemock")

def unsubscribe_user_from_list_unsubscribed(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(UNSUBSCRIBED, value, failure)

setattr(unsubscribe_user_from_list_unsubscribed, '__module__', "dex_connectors.iterable.iterablemock")

def unsubscribe_user_from_list_provider_rejected(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(unsubscribe_user_from_list_provider_rejected, '__module__', "dex_connectors.iterable.iterablemock")

def unsubscribe_user_from_list_invalid_response(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(unsubscribe_user_from_list_invalid_response, '__module__', "dex_connectors.iterable.iterablemock")

def unsubscribe_user_from_list_defect(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(unsubscribe_user_from_list_defect, '__module__', "dex_connectors.iterable.iterablemock")

def unsubscribe_user_from_list_retry(failure: Failure, after_seconds: float = 0) -> Case[UserWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(unsubscribe_user_from_list_retry, '__module__', "dex_connectors.iterable.iterablemock")

def unsubscribe_user_from_list_unsubscribed_default() -> Case[UserWriteResult]:
    return Case.branch_result(UNSUBSCRIBED, UserWriteResult(accepted=True))

setattr(unsubscribe_user_from_list_unsubscribed_default, '__module__', "dex_connectors.iterable.iterablemock")

def upsert_user_updated(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(upsert_user_updated, '__module__', "dex_connectors.iterable.iterablemock")

def upsert_user_provider_rejected(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(upsert_user_provider_rejected, '__module__', "dex_connectors.iterable.iterablemock")

def upsert_user_invalid_response(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(upsert_user_invalid_response, '__module__', "dex_connectors.iterable.iterablemock")

def upsert_user_defect(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(upsert_user_defect, '__module__', "dex_connectors.iterable.iterablemock")

def upsert_user_retry(failure: Failure, after_seconds: float = 0) -> Case[UserWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(upsert_user_retry, '__module__', "dex_connectors.iterable.iterablemock")

def upsert_user_updated_default() -> Case[UserWriteResult]:
    return Case.branch_result(UPDATED, UserWriteResult(accepted=True))

setattr(upsert_user_updated_default, '__module__', "dex_connectors.iterable.iterablemock")

def delete_user_deleted(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_user_deleted, '__module__', "dex_connectors.iterable.iterablemock")

def delete_user_not_found(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_user_not_found, '__module__', "dex_connectors.iterable.iterablemock")

def delete_user_provider_rejected(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_user_provider_rejected, '__module__', "dex_connectors.iterable.iterablemock")

def delete_user_invalid_response(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_user_invalid_response, '__module__', "dex_connectors.iterable.iterablemock")

def delete_user_defect(value: UserWriteResult, failure: Failure | None = None) -> Case[UserWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_user_defect, '__module__', "dex_connectors.iterable.iterablemock")

def delete_user_retry(failure: Failure, after_seconds: float = 0) -> Case[UserWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_user_retry, '__module__', "dex_connectors.iterable.iterablemock")

def delete_user_deleted_default() -> Case[UserWriteResult]:
    return Case.branch_result(DELETED, UserWriteResult(accepted=True))

setattr(delete_user_deleted_default, '__module__', "dex_connectors.iterable.iterablemock")


class Mock:

    def __init__(self, connection_name: str = "iterable") -> None:
        self.get_user_script: Query[GetUserInput, UserIdentity] = Query(GET_USER_DEFINITION)
        self.get_user_script.default(get_user_found_default())
        self.get_user_by_id_script: Query[GetUserByIDInput, UserIdentity] = Query(GET_USER_BY_ID_DEFINITION)
        self.get_user_by_id_script.default(get_user_by_id_found_default())
        self.track_event_script: Mutation[TrackEventInput, UserWriteResult] = Mutation(TRACK_EVENT_DEFINITION)
        self.track_event_script.default(track_event_tracked_default())
        self.subscribe_user_to_list_script: Mutation[SubscribeUserToListInput, UserWriteResult] = Mutation(SUBSCRIBE_USER_TO_LIST_DEFINITION)
        self.subscribe_user_to_list_script.default(subscribe_user_to_list_subscribed_default())
        self.unsubscribe_user_from_list_script: Mutation[UnsubscribeUserFromListInput, UserWriteResult] = Mutation(UNSUBSCRIBE_USER_FROM_LIST_DEFINITION)
        self.unsubscribe_user_from_list_script.default(unsubscribe_user_from_list_unsubscribed_default())
        self.upsert_user_script: Mutation[UpsertUserInput, UserWriteResult] = Mutation(UPSERT_USER_DEFINITION)
        self.upsert_user_script.default(upsert_user_updated_default())
        self.delete_user_script: Mutation[DeleteUserInput, UserWriteResult] = Mutation(DELETE_USER_DEFINITION)
        self.delete_user_script.default(delete_user_deleted_default())
        self._connection = new_connection_with_operations(
            get_user=self.get_user_script,
            get_user_by_id=self.get_user_by_id_script,
            track_event=self.track_event_script,
            subscribe_user_to_list=self.subscribe_user_to_list_script,
            unsubscribe_user_from_list=self.unsubscribe_user_from_list_script,
            upsert_user=self.upsert_user_script,
            delete_user=self.delete_user_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.iterable.iterablemock")

__all__ = [
    "Mock",
    "get_user_found",
    "get_user_not_found",
    "get_user_provider_rejected",
    "get_user_invalid_response",
    "get_user_defect",
    "get_user_retry",
    "get_user_found_default",
    "get_user_by_id_found",
    "get_user_by_id_not_found",
    "get_user_by_id_provider_rejected",
    "get_user_by_id_invalid_response",
    "get_user_by_id_defect",
    "get_user_by_id_retry",
    "get_user_by_id_found_default",
    "track_event_tracked",
    "track_event_provider_rejected",
    "track_event_invalid_response",
    "track_event_defect",
    "track_event_retry",
    "track_event_tracked_default",
    "subscribe_user_to_list_subscribed",
    "subscribe_user_to_list_provider_rejected",
    "subscribe_user_to_list_invalid_response",
    "subscribe_user_to_list_defect",
    "subscribe_user_to_list_retry",
    "subscribe_user_to_list_subscribed_default",
    "unsubscribe_user_from_list_unsubscribed",
    "unsubscribe_user_from_list_provider_rejected",
    "unsubscribe_user_from_list_invalid_response",
    "unsubscribe_user_from_list_defect",
    "unsubscribe_user_from_list_retry",
    "unsubscribe_user_from_list_unsubscribed_default",
    "upsert_user_updated",
    "upsert_user_provider_rejected",
    "upsert_user_invalid_response",
    "upsert_user_defect",
    "upsert_user_retry",
    "upsert_user_updated_default",
    "delete_user_deleted",
    "delete_user_not_found",
    "delete_user_provider_rejected",
    "delete_user_invalid_response",
    "delete_user_defect",
    "delete_user_retry",
    "delete_user_deleted_default",
]
