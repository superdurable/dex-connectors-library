# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Iterable operations for Dex Flows."""

from .client import (
    Client,
    Config,
    Credentials,
    DeleteUserOperation,
    GetUserByIDOperation,
    GetUserOperation,
    SubscribeUserToListOperation,
    TrackEventOperation,
    UnsubscribeUserFromListOperation,
    UpsertUserOperation,
)
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    DeleteUserInput,
    GetUserByIDInput,
    GetUserInput,
    SubscribeUserToListInput,
    TrackEventInput,
    UnsubscribeUserFromListInput,
    UpsertUserInput,
    UserIdentity,
    UserWriteResult,
)
from .steps import (
    new_delete_user_step,
    new_get_user_by_id_step,
    new_get_user_step,
    new_subscribe_user_to_list_step,
    new_track_event_step,
    new_unsubscribe_user_from_list_step,
    new_upsert_user_step,
)

__all__ = [
    "DeleteUserInput",
    "GetUserByIDInput",
    "SubscribeUserToListInput",
    "TrackEventInput",
    "UnsubscribeUserFromListInput",
    "UpsertUserInput",
    "UserWriteResult",
    "GetUserByIDOperation",
    "TrackEventOperation",
    "SubscribeUserToListOperation",
    "UnsubscribeUserFromListOperation",
    "UpsertUserOperation",
    "DeleteUserOperation",
    "new_get_user_by_id_step",
    "new_track_event_step",
    "new_subscribe_user_to_list_step",
    "new_unsubscribe_user_from_list_step",
    "new_upsert_user_step",
    "new_delete_user_step",
    "UserIdentity",
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "GetUserInput",
    "GetUserOperation",
    "new_connection",
    "new_connection_with_operations",
    "new_get_user_step",
    "new_project_connection",
]
