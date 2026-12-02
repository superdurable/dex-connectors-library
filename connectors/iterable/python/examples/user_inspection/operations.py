# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Iterable read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.iterable import (
    Connection,
    DeleteUserInput,
    GetUserByIDInput,
    SubscribeUserToListInput,
    TrackEventInput,
    UnsubscribeUserFromListInput,
    UpsertUserInput,
    UserIdentity,
    UserWriteResult,
    new_delete_user_step,
    new_get_user_by_id_step,
    new_subscribe_user_to_list_step,
    new_track_event_step,
    new_unsubscribe_user_from_list_step,
    new_upsert_user_step,
)

CONNECTION_NAME = "iterable"


# dex:group group-id:iterable group-label:"Iterable"
# dex:explanation text:"Return the found result."
class _GetUserByIDCompleted(dex.Step[QueryResult[UserIdentity]]):
    def get_step_type(self) -> str:
        return "IterableGetUserByIDCompleted"

    def execute(self, context: dex.Context, input: QueryResult[UserIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetUserByIDFlow(dex.Flow[GetUserByIDInput]):
    """Read a user by their stable Iterable ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetUserByIDCompleted()
        self._operation = new_get_user_by_id_step(
            step_type="IterableGetUserByID",
            step_input_type=GetUserByIDInput,
            annotations={
                "groupId": "iterable",
                "groupLabel": "Iterable",
                "explanation": "Read a user by their stable Iterable ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "IterableGetUserByIDPython"

    def get_steps(self) -> dex.StepList[GetUserByIDInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:iterable group-label:"Iterable"
# dex:explanation text:"Return the tracked result."
class _TrackEventCompleted(dex.Step[MutationResult[UserWriteResult]]):
    def get_step_type(self) -> str:
        return "IterableTrackEventCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UserWriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class TrackEventFlow(dex.Flow[TrackEventInput]):
    """Track a custom event for one user."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _TrackEventCompleted()
        self._operation = new_track_event_step(
            step_type="IterableTrackEvent",
            step_input_type=TrackEventInput,
            annotations={
                "groupId": "iterable",
                "groupLabel": "Iterable",
                "explanation": "Track a custom event for one user.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            tracked=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "IterableTrackEventPython"

    def get_steps(self) -> dex.StepList[TrackEventInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:iterable group-label:"Iterable"
# dex:explanation text:"Return the subscribed result."
class _SubscribeUserToListCompleted(dex.Step[MutationResult[UserWriteResult]]):
    def get_step_type(self) -> str:
        return "IterableSubscribeUserToListCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UserWriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SubscribeUserToListFlow(dex.Flow[SubscribeUserToListInput]):
    """Subscribe one user to a static list."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SubscribeUserToListCompleted()
        self._operation = new_subscribe_user_to_list_step(
            step_type="IterableSubscribeUserToList",
            step_input_type=SubscribeUserToListInput,
            annotations={
                "groupId": "iterable",
                "groupLabel": "Iterable",
                "explanation": "Subscribe one user to a static list.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            subscribed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "IterableSubscribeUserToListPython"

    def get_steps(self) -> dex.StepList[SubscribeUserToListInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:iterable group-label:"Iterable"
# dex:explanation text:"Return the unsubscribed result."
class _UnsubscribeUserFromListCompleted(dex.Step[MutationResult[UserWriteResult]]):
    def get_step_type(self) -> str:
        return "IterableUnsubscribeUserFromListCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UserWriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UnsubscribeUserFromListFlow(dex.Flow[UnsubscribeUserFromListInput]):
    """Remove one user from a static list."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UnsubscribeUserFromListCompleted()
        self._operation = new_unsubscribe_user_from_list_step(
            step_type="IterableUnsubscribeUserFromList",
            step_input_type=UnsubscribeUserFromListInput,
            annotations={
                "groupId": "iterable",
                "groupLabel": "Iterable",
                "explanation": "Remove one user from a static list.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            unsubscribed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "IterableUnsubscribeUserFromListPython"

    def get_steps(self) -> dex.StepList[UnsubscribeUserFromListInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:iterable group-label:"Iterable"
# dex:explanation text:"Return the updated result."
class _UpsertUserCompleted(dex.Step[MutationResult[UserWriteResult]]):
    def get_step_type(self) -> str:
        return "IterableUpsertUserCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UserWriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpsertUserFlow(dex.Flow[UpsertUserInput]):
    """Create or update a profile by one identity."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpsertUserCompleted()
        self._operation = new_upsert_user_step(
            step_type="IterableUpsertUser",
            step_input_type=UpsertUserInput,
            annotations={
                "groupId": "iterable",
                "groupLabel": "Iterable",
                "explanation": "Create or update a profile by one identity.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "IterableUpsertUserPython"

    def get_steps(self) -> dex.StepList[UpsertUserInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:iterable group-label:"Iterable"
# dex:explanation text:"Return the deleted result."
class _DeleteUserCompleted(dex.Step[MutationResult[UserWriteResult]]):
    def get_step_type(self) -> str:
        return "IterableDeleteUserCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UserWriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteUserFlow(dex.Flow[DeleteUserInput]):
    """Delete a user by one identity."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteUserCompleted()
        self._operation = new_delete_user_step(
            step_type="IterableDeleteUser",
            step_input_type=DeleteUserInput,
            annotations={
                "groupId": "iterable",
                "groupLabel": "Iterable",
                "explanation": "Delete a user by one identity.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "IterableDeleteUserPython"

    def get_steps(self) -> dex.StepList[DeleteUserInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
