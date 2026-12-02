# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import DatabaseInfo, DeleteKeyInput, GetInfoInput, GetKeyInput, GetListLengthInput, KeyDeletion, KeyList, KeyLookup, KeyWrite, ListKeysInput, ListLength, ListPush, MessagePublication, PublishMessageInput, PushListItemInput, SetKeyInput
from .definitions import CONNECTOR_ID, DEFECT, DELETED, DELETE_KEY_DEFINITION, FOUND, GET_INFO_DEFINITION, GET_KEY_DEFINITION, GET_LIST_LENGTH_DEFINITION, INVALID_RESPONSE, LISTED, LIST_KEYS_DEFINITION, MISSING, PROVIDER_REJECTED, PUBLISHED, PUBLISH_MESSAGE_DEFINITION, PUSHED, PUSH_LIST_ITEM_DEFINITION, SET, SET_KEY_DEFINITION, UNCERTAIN

def get_key_found(value: KeyLookup, failure: Failure | None = None) -> Case[KeyLookup]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_key_found, '__module__', "dex_connectors.upstash_redis.redismock")

def get_key_missing(value: KeyLookup, failure: Failure | None = None) -> Case[KeyLookup]:
    return Case.branch_result(MISSING, value, failure)

setattr(get_key_missing, '__module__', "dex_connectors.upstash_redis.redismock")

def get_key_provider_rejected(value: KeyLookup, failure: Failure | None = None) -> Case[KeyLookup]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_key_provider_rejected, '__module__', "dex_connectors.upstash_redis.redismock")

def get_key_invalid_response(value: KeyLookup, failure: Failure | None = None) -> Case[KeyLookup]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_key_invalid_response, '__module__', "dex_connectors.upstash_redis.redismock")

def get_key_defect(value: KeyLookup, failure: Failure | None = None) -> Case[KeyLookup]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_key_defect, '__module__', "dex_connectors.upstash_redis.redismock")

def get_key_retry(failure: Failure, after_seconds: float = 0) -> Case[KeyLookup]:
    return Case.retry(failure, after_seconds)

setattr(get_key_retry, '__module__', "dex_connectors.upstash_redis.redismock")

def get_key_found_default() -> Case[KeyLookup]:
    return Case.branch_result(FOUND, KeyLookup(key='sample:key', value='example', exists=True))

setattr(get_key_found_default, '__module__', "dex_connectors.upstash_redis.redismock")

def set_key_set(value: KeyWrite, failure: Failure | None = None) -> Case[KeyWrite]:
    return Case.branch_result(SET, value, failure)

setattr(set_key_set, '__module__', "dex_connectors.upstash_redis.redismock")

def set_key_provider_rejected(value: KeyWrite, failure: Failure | None = None) -> Case[KeyWrite]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(set_key_provider_rejected, '__module__', "dex_connectors.upstash_redis.redismock")

def set_key_invalid_response(value: KeyWrite, failure: Failure | None = None) -> Case[KeyWrite]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(set_key_invalid_response, '__module__', "dex_connectors.upstash_redis.redismock")

def set_key_defect(value: KeyWrite, failure: Failure | None = None) -> Case[KeyWrite]:
    return Case.branch_result(DEFECT, value, failure)

setattr(set_key_defect, '__module__', "dex_connectors.upstash_redis.redismock")

def set_key_retry(failure: Failure, after_seconds: float = 0) -> Case[KeyWrite]:
    return Case.retry(failure, after_seconds)

setattr(set_key_retry, '__module__', "dex_connectors.upstash_redis.redismock")

def set_key_set_default() -> Case[KeyWrite]:
    return Case.branch_result(SET, KeyWrite(key='sample:key'))

setattr(set_key_set_default, '__module__', "dex_connectors.upstash_redis.redismock")

def delete_key_deleted(value: KeyDeletion, failure: Failure | None = None) -> Case[KeyDeletion]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_key_deleted, '__module__', "dex_connectors.upstash_redis.redismock")

def delete_key_provider_rejected(value: KeyDeletion, failure: Failure | None = None) -> Case[KeyDeletion]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_key_provider_rejected, '__module__', "dex_connectors.upstash_redis.redismock")

def delete_key_invalid_response(value: KeyDeletion, failure: Failure | None = None) -> Case[KeyDeletion]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_key_invalid_response, '__module__', "dex_connectors.upstash_redis.redismock")

def delete_key_defect(value: KeyDeletion, failure: Failure | None = None) -> Case[KeyDeletion]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_key_defect, '__module__', "dex_connectors.upstash_redis.redismock")

def delete_key_retry(failure: Failure, after_seconds: float = 0) -> Case[KeyDeletion]:
    return Case.retry(failure, after_seconds)

setattr(delete_key_retry, '__module__', "dex_connectors.upstash_redis.redismock")

def delete_key_deleted_default() -> Case[KeyDeletion]:
    return Case.branch_result(DELETED, KeyDeletion(key='sample:key', existed=True))

setattr(delete_key_deleted_default, '__module__', "dex_connectors.upstash_redis.redismock")

def list_keys_listed(value: KeyList, failure: Failure | None = None) -> Case[KeyList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_keys_listed, '__module__', "dex_connectors.upstash_redis.redismock")

def list_keys_provider_rejected(value: KeyList, failure: Failure | None = None) -> Case[KeyList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_keys_provider_rejected, '__module__', "dex_connectors.upstash_redis.redismock")

def list_keys_invalid_response(value: KeyList, failure: Failure | None = None) -> Case[KeyList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_keys_invalid_response, '__module__', "dex_connectors.upstash_redis.redismock")

def list_keys_defect(value: KeyList, failure: Failure | None = None) -> Case[KeyList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_keys_defect, '__module__', "dex_connectors.upstash_redis.redismock")

def list_keys_retry(failure: Failure, after_seconds: float = 0) -> Case[KeyList]:
    return Case.retry(failure, after_seconds)

setattr(list_keys_retry, '__module__', "dex_connectors.upstash_redis.redismock")

def list_keys_listed_default() -> Case[KeyList]:
    return Case.branch_result(LISTED, KeyList(keys=('sample:key',)))

setattr(list_keys_listed_default, '__module__', "dex_connectors.upstash_redis.redismock")

def get_list_length_found(value: ListLength, failure: Failure | None = None) -> Case[ListLength]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_list_length_found, '__module__', "dex_connectors.upstash_redis.redismock")

def get_list_length_provider_rejected(value: ListLength, failure: Failure | None = None) -> Case[ListLength]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_list_length_provider_rejected, '__module__', "dex_connectors.upstash_redis.redismock")

def get_list_length_invalid_response(value: ListLength, failure: Failure | None = None) -> Case[ListLength]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_list_length_invalid_response, '__module__', "dex_connectors.upstash_redis.redismock")

def get_list_length_defect(value: ListLength, failure: Failure | None = None) -> Case[ListLength]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_list_length_defect, '__module__', "dex_connectors.upstash_redis.redismock")

def get_list_length_retry(failure: Failure, after_seconds: float = 0) -> Case[ListLength]:
    return Case.retry(failure, after_seconds)

setattr(get_list_length_retry, '__module__', "dex_connectors.upstash_redis.redismock")

def get_list_length_found_default() -> Case[ListLength]:
    return Case.branch_result(FOUND, ListLength(key='sample:list', length=3))

setattr(get_list_length_found_default, '__module__', "dex_connectors.upstash_redis.redismock")

def get_info_found(value: DatabaseInfo, failure: Failure | None = None) -> Case[DatabaseInfo]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_info_found, '__module__', "dex_connectors.upstash_redis.redismock")

def get_info_provider_rejected(value: DatabaseInfo, failure: Failure | None = None) -> Case[DatabaseInfo]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_info_provider_rejected, '__module__', "dex_connectors.upstash_redis.redismock")

def get_info_invalid_response(value: DatabaseInfo, failure: Failure | None = None) -> Case[DatabaseInfo]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_info_invalid_response, '__module__', "dex_connectors.upstash_redis.redismock")

def get_info_defect(value: DatabaseInfo, failure: Failure | None = None) -> Case[DatabaseInfo]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_info_defect, '__module__', "dex_connectors.upstash_redis.redismock")

def get_info_retry(failure: Failure, after_seconds: float = 0) -> Case[DatabaseInfo]:
    return Case.retry(failure, after_seconds)

setattr(get_info_retry, '__module__', "dex_connectors.upstash_redis.redismock")

def get_info_found_default() -> Case[DatabaseInfo]:
    return Case.branch_result(FOUND, DatabaseInfo(report='# Server\nredis_version:7.2'))

setattr(get_info_found_default, '__module__', "dex_connectors.upstash_redis.redismock")

def push_list_item_pushed(value: ListPush, failure: Failure | None = None) -> Case[ListPush]:
    return Case.branch_result(PUSHED, value, failure)

setattr(push_list_item_pushed, '__module__', "dex_connectors.upstash_redis.redismock")

def push_list_item_provider_rejected(value: ListPush, failure: Failure | None = None) -> Case[ListPush]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(push_list_item_provider_rejected, '__module__', "dex_connectors.upstash_redis.redismock")

def push_list_item_uncertain(value: ListPush, failure: Failure) -> Case[ListPush]:
    return Case.uncertain(value, failure)

setattr(push_list_item_uncertain, '__module__', "dex_connectors.upstash_redis.redismock")

def push_list_item_defect(value: ListPush, failure: Failure | None = None) -> Case[ListPush]:
    return Case.branch_result(DEFECT, value, failure)

setattr(push_list_item_defect, '__module__', "dex_connectors.upstash_redis.redismock")

def push_list_item_retry(failure: Failure, after_seconds: float = 0) -> Case[ListPush]:
    return Case.retry(failure, after_seconds)

setattr(push_list_item_retry, '__module__', "dex_connectors.upstash_redis.redismock")

def push_list_item_pushed_default() -> Case[ListPush]:
    return Case.branch_result(PUSHED, ListPush(key='sample:list', length=3))

setattr(push_list_item_pushed_default, '__module__', "dex_connectors.upstash_redis.redismock")

def publish_message_published(value: MessagePublication, failure: Failure | None = None) -> Case[MessagePublication]:
    return Case.branch_result(PUBLISHED, value, failure)

setattr(publish_message_published, '__module__', "dex_connectors.upstash_redis.redismock")

def publish_message_provider_rejected(value: MessagePublication, failure: Failure | None = None) -> Case[MessagePublication]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(publish_message_provider_rejected, '__module__', "dex_connectors.upstash_redis.redismock")

def publish_message_uncertain(value: MessagePublication, failure: Failure) -> Case[MessagePublication]:
    return Case.uncertain(value, failure)

setattr(publish_message_uncertain, '__module__', "dex_connectors.upstash_redis.redismock")

def publish_message_defect(value: MessagePublication, failure: Failure | None = None) -> Case[MessagePublication]:
    return Case.branch_result(DEFECT, value, failure)

setattr(publish_message_defect, '__module__', "dex_connectors.upstash_redis.redismock")

def publish_message_retry(failure: Failure, after_seconds: float = 0) -> Case[MessagePublication]:
    return Case.retry(failure, after_seconds)

setattr(publish_message_retry, '__module__', "dex_connectors.upstash_redis.redismock")

def publish_message_published_default() -> Case[MessagePublication]:
    return Case.branch_result(PUBLISHED, MessagePublication(channel='sample:channel', subscribers=1))

setattr(publish_message_published_default, '__module__', "dex_connectors.upstash_redis.redismock")


class Mock:

    def __init__(self, connection_name: str = "upstash-redis") -> None:
        self.get_key_script: Query[GetKeyInput, KeyLookup] = Query(GET_KEY_DEFINITION)
        self.get_key_script.default(get_key_found_default())
        self.set_key_script: Mutation[SetKeyInput, KeyWrite] = Mutation(SET_KEY_DEFINITION)
        self.set_key_script.default(set_key_set_default())
        self.delete_key_script: Mutation[DeleteKeyInput, KeyDeletion] = Mutation(DELETE_KEY_DEFINITION)
        self.delete_key_script.default(delete_key_deleted_default())
        self.list_keys_script: Query[ListKeysInput, KeyList] = Query(LIST_KEYS_DEFINITION)
        self.list_keys_script.default(list_keys_listed_default())
        self.get_list_length_script: Query[GetListLengthInput, ListLength] = Query(GET_LIST_LENGTH_DEFINITION)
        self.get_list_length_script.default(get_list_length_found_default())
        self.get_info_script: Query[GetInfoInput, DatabaseInfo] = Query(GET_INFO_DEFINITION)
        self.get_info_script.default(get_info_found_default())
        self.push_list_item_script: Mutation[PushListItemInput, ListPush] = Mutation(PUSH_LIST_ITEM_DEFINITION)
        self.push_list_item_script.default(push_list_item_pushed_default())
        self.publish_message_script: Mutation[PublishMessageInput, MessagePublication] = Mutation(PUBLISH_MESSAGE_DEFINITION)
        self.publish_message_script.default(publish_message_published_default())
        self._connection = new_connection_with_operations(
            get_key=self.get_key_script,
            set_key=self.set_key_script,
            delete_key=self.delete_key_script,
            list_keys=self.list_keys_script,
            get_list_length=self.get_list_length_script,
            get_info=self.get_info_script,
            push_list_item=self.push_list_item_script,
            publish_message=self.publish_message_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.upstash_redis.redismock")

__all__ = [
    "Mock",
    "get_key_found",
    "get_key_missing",
    "get_key_provider_rejected",
    "get_key_invalid_response",
    "get_key_defect",
    "get_key_retry",
    "get_key_found_default",
    "set_key_set",
    "set_key_provider_rejected",
    "set_key_invalid_response",
    "set_key_defect",
    "set_key_retry",
    "set_key_set_default",
    "delete_key_deleted",
    "delete_key_provider_rejected",
    "delete_key_invalid_response",
    "delete_key_defect",
    "delete_key_retry",
    "delete_key_deleted_default",
    "list_keys_listed",
    "list_keys_provider_rejected",
    "list_keys_invalid_response",
    "list_keys_defect",
    "list_keys_retry",
    "list_keys_listed_default",
    "get_list_length_found",
    "get_list_length_provider_rejected",
    "get_list_length_invalid_response",
    "get_list_length_defect",
    "get_list_length_retry",
    "get_list_length_found_default",
    "get_info_found",
    "get_info_provider_rejected",
    "get_info_invalid_response",
    "get_info_defect",
    "get_info_retry",
    "get_info_found_default",
    "push_list_item_pushed",
    "push_list_item_provider_rejected",
    "push_list_item_uncertain",
    "push_list_item_defect",
    "push_list_item_retry",
    "push_list_item_pushed_default",
    "publish_message_published",
    "publish_message_provider_rejected",
    "publish_message_uncertain",
    "publish_message_defect",
    "publish_message_retry",
    "publish_message_published_default",
]
