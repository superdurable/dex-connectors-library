# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Klaviyo connection bindings from the manifest contract."""

from typing import Any as Any

import httpx as httpx
from dex_connectors.sdk import Call as Call
from dex_connectors.sdk import ConnectionRef as ConnectionRef
from dex_connectors.sdk import Mutation as Mutation
from dex_connectors.sdk import Query as Query
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey as ConnectionKey
from dex_connectors.sdk.projectconfig import LoadedProject as LoadedProject

from ._generated.connection import Connection as _GeneratedConnection
from ._generated.connection import new_project_connection as _project_connection
from .client import CONNECTOR_ID as CONNECTOR_ID
from .client import CREATE_EVENT_DEFINITION as CREATE_EVENT_DEFINITION
from .client import GET_PROFILE_DEFINITION as GET_PROFILE_DEFINITION
from .client import Client as Client
from .client import Config as Config
from .client import Credentials as Credentials
from .models import CreateEventInput as CreateEventInput
from .models import EventAcceptance as EventAcceptance
from .models import GetProfileInput as GetProfileInput
from .models import ListProfilesInput, ProfilesPage
from .models import Profile as Profile


class Connection(_GeneratedConnection):
    """Bind Klaviyo operations while preserving existing event and single-profile connections."""

    def __init__(
        self,
        reference: ConnectionRef,
        create_event: Mutation[CreateEventInput, EventAcceptance],
        get_profile: Query[GetProfileInput, Profile],
        client: Client | None = None,
        *,
        list_profiles: Query[ListProfilesInput, ProfilesPage] | None = None,
    ) -> None:
        if list_profiles is None and client is not None:
            list_profiles = client.list_profiles()
        if list_profiles is not None:
            super().__init__(reference, create_event, get_profile, list_profiles, client)
            return
        reference.validate()
        if reference.provider != CONNECTOR_ID or create_event is None or get_profile is None:
            raise ValueError("Klaviyo connection provider and operations are required")
        if (
            create_event.definition().operation != CREATE_EVENT_DEFINITION.operation
            or get_profile.definition().operation != GET_PROFILE_DEFINITION.operation
        ):
            raise ValueError("Klaviyo connection operation identity differs")
        self.reference = reference
        self._create_event = create_event
        self._get_profile = get_profile
        self._client = None

    def list_profiles(self) -> Query[ListProfilesInput, ProfilesPage]:
        """Return the page query, raising ValueError when it has no binding."""
        if not hasattr(self, "_list_profiles"):
            raise ValueError("listProfiles is not bound to this Klaviyo connection")
        return super().list_profiles()


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind a client to an explicit logical connection reference."""
    if client is None:
        raise ValueError("Klaviyo client is required")
    return Connection(reference, client.create_event(), client.get_profile(), client)


def new_connection_with_operations(
    create_event: Mutation[CreateEventInput, EventAcceptance],
    get_profile: Query[GetProfileInput, Profile],
    reference: ConnectionRef,
    *,
    list_profiles: Query[ListProfilesInput, ProfilesPage] | None = None,
) -> Connection:
    """Bind scripted operations and an optional paginated profile query."""
    return Connection(reference, create_event, get_profile, list_profiles=list_profiles)


class _ProjectConnection(Connection):
    def __init__(self, bound: _GeneratedConnection) -> None:
        super().__init__(
            bound.reference, bound.create_event(), bound.get_profile(), list_profiles=bound.list_profiles()
        )
        self._bound = bound

    async def aclose(self) -> None:
        await self._bound.aclose()


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Open declared ordinary settings and resolve the current private key per call."""
    return _ProjectConnection(_project_connection(project, connection_name, http_client))


Connection.create_event.__doc__ = "Return the event Mutation used by an application Step."
Connection.get_profile.__doc__ = "Return the profile Query used by an application Step."
Connection.aclose.__doc__ = "Close the owned provider transport after Worker shutdown."
Connection.__repr__.__doc__ = "Keep provider transport and credentials out of logs."
Connection.__reduce__.__doc__ = "Prevent a live connection from entering durable Flow state."
