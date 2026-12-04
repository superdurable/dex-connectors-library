# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bind Heap mutations and project settings to a static connection."""

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation
from dex_connectors.sdk.projectconfig import LoadedProject

from ._generated.connection import Connection as _ProjectBinding
from ._generated.connection import new_project_connection as _load_project_connection
from ._generated.definitions import (
    SET_ACCOUNT_PROPERTIES_DEFINITION,
    SET_USER_PROPERTIES_DEFINITION,
    TRACK_EVENT_DEFINITION,
)
from .client import Client
from .models import (
    AccountPropertiesResult,
    EventTracked,
    SetAccountPropertiesInput,
    SetUserPropertiesInput,
    TrackEventInput,
    UserPropertiesResult,
)


class Connection:
    """Named Heap operations shared by Steps. A scripted connection can bind just the mutations it uses."""

    __slots__ = ("reference", "_user_properties", "_account_properties", "_event", "_client")

    def __init__(
        self,
        reference: ConnectionRef,
        set_user_properties: Mutation[SetUserPropertiesInput, UserPropertiesResult],
        client: Client | _ProjectBinding | None = None,
        *,
        set_account_properties: Mutation[SetAccountPropertiesInput, AccountPropertiesResult] | None = None,
        track_event: Mutation[TrackEventInput, EventTracked] | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != "heap" or set_user_properties is None:
            raise ValueError("Heap connection provider and setUserProperties are required")
        for operation, definition in (
            (set_user_properties, SET_USER_PROPERTIES_DEFINITION),
            (set_account_properties, SET_ACCOUNT_PROPERTIES_DEFINITION),
            (track_event, TRACK_EVENT_DEFINITION),
        ):
            if operation is not None and operation.definition().operation != definition.operation:
                raise ValueError("Heap connection operation identity differs")
        self.reference = reference
        self._client = client
        self._user_properties = set_user_properties
        self._account_properties = set_account_properties
        self._event = track_event

    def set_user_properties(self) -> Mutation[SetUserPropertiesInput, UserPropertiesResult]:
        """Return the bound user property update."""
        return self._user_properties

    def set_account_properties(self) -> Mutation[SetAccountPropertiesInput, AccountPropertiesResult]:
        """Return the account property update or raise if it was omitted from a scripted connection."""
        if self._account_properties is None:
            raise ValueError("setAccountProperties is not bound to this Heap connection")
        return self._account_properties

    def track_event(self) -> Mutation[TrackEventInput, EventTracked]:
        """Return the event write or raise if it was omitted from a scripted connection."""
        if self._event is None:
            raise ValueError("trackEvent is not bound to this Heap connection")
        return self._event

    async def aclose(self) -> None:
        """Close the provider client associated with this binding."""
        if self._client is not None:
            await self._client.aclose()

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Heap connections cannot be serialized")

    def __repr__(self) -> str:
        return "heap.Connection([REDACTED])"


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind all Heap mutations to a provider client and reference."""
    if client is None:
        raise ValueError("Heap client is required")
    return Connection(
        reference,
        client.set_user_properties(),
        client,
        set_account_properties=client.set_account_properties(),
        track_event=client.track_event(),
    )


def new_connection_with_operations(
    set_user_properties: Mutation[SetUserPropertiesInput, UserPropertiesResult],
    reference: ConnectionRef,
    *,
    set_account_properties: Mutation[SetAccountPropertiesInput, AccountPropertiesResult] | None = None,
    track_event: Mutation[TrackEventInput, EventTracked] | None = None,
) -> Connection:
    """Bind scripted Heap mutations. Existing two-argument user property update calls remain supported."""
    return Connection(
        reference, set_user_properties, set_account_properties=set_account_properties, track_event=track_event
    )


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Bind the configured Heap environment and endpoint to its mutations."""
    binding = _load_project_connection(project, connection_name, http_client)
    return Connection(
        binding.reference,
        binding.set_user_properties(),
        binding,
        set_account_properties=binding.set_account_properties(),
        track_event=binding.track_event(),
    )
