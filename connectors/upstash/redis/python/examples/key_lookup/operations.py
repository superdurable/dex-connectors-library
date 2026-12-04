# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable UpstashRedis read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.upstash_redis import (
    Connection,
    DatabaseInfo,
    DeleteKeyInput,
    GetInfoInput,
    GetListLengthInput,
    KeyDeletion,
    KeyList,
    KeyWrite,
    ListKeysInput,
    ListLength,
    ListPush,
    MessagePublication,
    PublishMessageInput,
    PushListItemInput,
    SetKeyInput,
    new_delete_key_step,
    new_get_info_step,
    new_get_list_length_step,
    new_list_keys_step,
    new_publish_message_step,
    new_push_list_item_step,
    new_set_key_step,
)

CONNECTION_NAME = "upstash-redis"


# dex:group group-id:upstash-redis group-label:"Upstash Redis"
# dex:explanation text:"Return the set result."
class _SetKeyCompleted(dex.Step[MutationResult[KeyWrite]]):
    def get_step_type(self) -> str:
        return "UpstashRedisSetKeyCompleted"

    def execute(self, context: dex.Context, input: MutationResult[KeyWrite]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SetKeyFlow(dex.Flow[SetKeyInput]):
    """Replace a Redis string with an optional absolute expiration."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SetKeyCompleted()
        self._operation = new_set_key_step(
            step_type="UpstashRedisSetKey",
            step_input_type=SetKeyInput,
            annotations={
                "groupId": "upstash-redis",
                "groupLabel": "Upstash Redis",
                "explanation": "Replace a Redis string with an optional absolute expiration.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            set=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "UpstashRedisSetKeyPython"

    def get_steps(self) -> dex.StepList[SetKeyInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:upstash-redis group-label:"Upstash Redis"
# dex:explanation text:"Return the deleted result."
class _DeleteKeyCompleted(dex.Step[MutationResult[KeyDeletion]]):
    def get_step_type(self) -> str:
        return "UpstashRedisDeleteKeyCompleted"

    def execute(self, context: dex.Context, input: MutationResult[KeyDeletion]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteKeyFlow(dex.Flow[DeleteKeyInput]):
    """Remove a Redis key and report whether it existed."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteKeyCompleted()
        self._operation = new_delete_key_step(
            step_type="UpstashRedisDeleteKey",
            step_input_type=DeleteKeyInput,
            annotations={
                "groupId": "upstash-redis",
                "groupLabel": "Upstash Redis",
                "explanation": "Remove a Redis key and report whether it existed.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "UpstashRedisDeleteKeyPython"

    def get_steps(self) -> dex.StepList[DeleteKeyInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:upstash-redis group-label:"Upstash Redis"
# dex:explanation text:"Return the listed result."
class _ListKeysCompleted(dex.Step[QueryResult[KeyList]]):
    def get_step_type(self) -> str:
        return "UpstashRedisListKeysCompleted"

    def execute(self, context: dex.Context, input: QueryResult[KeyList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListKeysFlow(dex.Flow[ListKeysInput]):
    """List Redis keys matching a glob pattern."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListKeysCompleted()
        self._operation = new_list_keys_step(
            step_type="UpstashRedisListKeys",
            step_input_type=ListKeysInput,
            annotations={
                "groupId": "upstash-redis",
                "groupLabel": "Upstash Redis",
                "explanation": "List Redis keys matching a glob pattern.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "UpstashRedisListKeysPython"

    def get_steps(self) -> dex.StepList[ListKeysInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:upstash-redis group-label:"Upstash Redis"
# dex:explanation text:"Return the found result."
class _GetListLengthCompleted(dex.Step[QueryResult[ListLength]]):
    def get_step_type(self) -> str:
        return "UpstashRedisGetListLengthCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ListLength]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetListLengthFlow(dex.Flow[GetListLengthInput]):
    """Read the number of elements in a Redis list."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetListLengthCompleted()
        self._operation = new_get_list_length_step(
            step_type="UpstashRedisGetListLength",
            step_input_type=GetListLengthInput,
            annotations={
                "groupId": "upstash-redis",
                "groupLabel": "Upstash Redis",
                "explanation": "Read the number of elements in a Redis list.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "UpstashRedisGetListLengthPython"

    def get_steps(self) -> dex.StepList[GetListLengthInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:upstash-redis group-label:"Upstash Redis"
# dex:explanation text:"Return the found result."
class _GetInfoCompleted(dex.Step[QueryResult[DatabaseInfo]]):
    def get_step_type(self) -> str:
        return "UpstashRedisGetInfoCompleted"

    def execute(self, context: dex.Context, input: QueryResult[DatabaseInfo]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetInfoFlow(dex.Flow[GetInfoInput]):
    """Read the Redis INFO report."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetInfoCompleted()
        self._operation = new_get_info_step(
            step_type="UpstashRedisGetInfo",
            step_input_type=GetInfoInput,
            annotations={
                "groupId": "upstash-redis",
                "groupLabel": "Upstash Redis",
                "explanation": "Read the Redis INFO report.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "UpstashRedisGetInfoPython"

    def get_steps(self) -> dex.StepList[GetInfoInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:upstash-redis group-label:"Upstash Redis"
# dex:explanation text:"Return the pushed result."
class _PushListItemCompleted(dex.Step[MutationResult[ListPush]]):
    def get_step_type(self) -> str:
        return "UpstashRedisPushListItemCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ListPush]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class PushListItemFlow(dex.Flow[PushListItemInput]):
    """Push a string onto one end of a Redis list."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _PushListItemCompleted()
        self._operation = new_push_list_item_step(
            step_type="UpstashRedisPushListItem",
            step_input_type=PushListItemInput,
            annotations={
                "groupId": "upstash-redis",
                "groupLabel": "Upstash Redis",
                "explanation": "Push a string onto one end of a Redis list.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            pushed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "UpstashRedisPushListItemPython"

    def get_steps(self) -> dex.StepList[PushListItemInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:upstash-redis group-label:"Upstash Redis"
# dex:explanation text:"Return the published result."
class _PublishMessageCompleted(dex.Step[MutationResult[MessagePublication]]):
    def get_step_type(self) -> str:
        return "UpstashRedisPublishMessageCompleted"

    def execute(self, context: dex.Context, input: MutationResult[MessagePublication]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class PublishMessageFlow(dex.Flow[PublishMessageInput]):
    """Publish a Redis message and return the subscriber count."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _PublishMessageCompleted()
        self._operation = new_publish_message_step(
            step_type="UpstashRedisPublishMessage",
            step_input_type=PublishMessageInput,
            annotations={
                "groupId": "upstash-redis",
                "groupLabel": "Upstash Redis",
                "explanation": "Publish a Redis message and return the subscriber count.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            published=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "UpstashRedisPublishMessagePython"

    def get_steps(self) -> dex.StepList[PublishMessageInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
