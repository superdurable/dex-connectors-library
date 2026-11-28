# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bind Instagram Business queries and project credentials to a static connection."""

import httpx
from dex_connectors.sdk import ConnectionRef, Query
from dex_connectors.sdk.projectconfig import LoadedProject

from ._generated.connection import Connection as _ProjectBinding
from ._generated.connection import new_project_connection as _load_project_connection
from ._generated.definitions import (
    GET_ACCOUNT_DEFINITION,
    GET_MEDIA_DEFINITION,
    LIST_MEDIA_DEFINITION,
)
from .client import Client
from .models import (
    GetAccountInput,
    GetMediaInput,
    InstagramAccount,
    InstagramMedia,
    ListMediaInput,
    MediaListPage,
)


class Connection:
    """Bind Instagram queries to a named connection. A scripted connection may supply only the listing."""

    __slots__ = ("reference", "_list_media", "_get_account", "_get_media", "_client")

    def __init__(
        self,
        reference: ConnectionRef,
        list_media: Query[ListMediaInput, MediaListPage],
        client: Client | _ProjectBinding | None = None,
        *,
        get_account: Query[GetAccountInput, InstagramAccount] | None = None,
        get_media: Query[GetMediaInput, InstagramMedia] | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != "instagram-business" or list_media is None:
            raise ValueError("Instagram Business connection provider and listMedia are required")
        for operation, definition in (
            (list_media, LIST_MEDIA_DEFINITION),
            (get_account, GET_ACCOUNT_DEFINITION),
            (get_media, GET_MEDIA_DEFINITION),
        ):
            if operation is not None and operation.definition().operation != definition.operation:
                raise ValueError("Instagram Business connection operation identity differs")
        self.reference = reference
        self._client = client
        self._list_media = list_media
        self._get_account = get_account
        self._get_media = get_media

    def list_media(self) -> Query[ListMediaInput, MediaListPage]:
        """Return the bound media listing."""
        return self._list_media

    def get_account(self) -> Query[GetAccountInput, InstagramAccount]:
        """Return the account lookup or raise if it was omitted from a scripted connection."""
        if self._get_account is None:
            raise ValueError("getAccount is not bound to this Instagram Business connection")
        return self._get_account

    def get_media(self) -> Query[GetMediaInput, InstagramMedia]:
        """Return the media lookup or raise if it was omitted from a scripted connection."""
        if self._get_media is None:
            raise ValueError("getMedia is not bound to this Instagram Business connection")
        return self._get_media

    async def aclose(self) -> None:
        """Close the provider client associated with this binding."""
        if self._client is not None:
            await self._client.aclose()

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Instagram Business connections cannot be serialized")

    def __repr__(self) -> str:
        return "meta_instagram_business.Connection([REDACTED])"


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind all Instagram queries to a provider client and reference."""
    if client is None:
        raise ValueError("Instagram Business client is required")
    account_query = getattr(client, "get_account", None)
    media_query = getattr(client, "get_media", None)
    return Connection(
        reference,
        client.list_media(),
        client,
        get_account=account_query() if account_query is not None else None,
        get_media=media_query() if media_query is not None else None,
    )


def new_connection_with_operations(
    list_media: Query[ListMediaInput, MediaListPage],
    reference: ConnectionRef,
    *,
    get_account: Query[GetAccountInput, InstagramAccount] | None = None,
    get_media: Query[GetMediaInput, InstagramMedia] | None = None,
) -> Connection:
    """Bind scripted Instagram queries. Existing two-argument listing calls remain supported."""
    return Connection(reference, list_media, get_account=get_account, get_media=get_media)


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Load the configured connection and resolve its credentials per provider call."""
    binding = _load_project_connection(project, connection_name, http_client)
    return Connection(
        binding.reference,
        binding.list_media(),
        binding,
        get_account=binding.get_account(),
        get_media=binding.get_media(),
    )
