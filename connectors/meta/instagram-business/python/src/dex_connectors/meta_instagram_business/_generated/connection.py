# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_ACCOUNT_DEFINITION, GET_MEDIA_DEFINITION, LIST_MEDIA_DEFINITION
from ..models import GetAccountInput, GetMediaInput, InstagramAccount, InstagramMedia, ListMediaInput, MediaListPage

class Connection:

    __slots__ = ('_get_account', '_get_media', '_list_media', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_account: Query[GetAccountInput, InstagramAccount],
        get_media: Query[GetMediaInput, InstagramMedia],
        list_media: Query[ListMediaInput, MediaListPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_account is None or get_media is None or list_media is None:
            raise ValueError("Instagram Business connection provider and operations are required")
        if get_account.definition().operation != GET_ACCOUNT_DEFINITION.operation:
            raise ValueError("Instagram Business connection operation identity differs")
        if get_media.definition().operation != GET_MEDIA_DEFINITION.operation:
            raise ValueError("Instagram Business connection operation identity differs")
        if list_media.definition().operation != LIST_MEDIA_DEFINITION.operation:
            raise ValueError("Instagram Business connection operation identity differs")
        self.reference = reference
        self._get_account = get_account
        self._get_media = get_media
        self._list_media = list_media
        self._client = client

    def get_account(self) -> Query[GetAccountInput, InstagramAccount]:
        return self._get_account

    def get_media(self) -> Query[GetMediaInput, InstagramMedia]:
        return self._get_media

    def list_media(self) -> Query[ListMediaInput, MediaListPage]:
        return self._list_media

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "meta_instagram_business.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Instagram Business connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.meta_instagram_business.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Instagram Business client is required")
    return Connection(reference, client.get_account(), client.get_media(), client.list_media(), client)

setattr(new_connection, '__module__', 'dex_connectors.meta_instagram_business.connection')


def new_connection_with_operations(
    get_account: Query[GetAccountInput, InstagramAccount],
    get_media: Query[GetMediaInput, InstagramMedia],
    list_media: Query[ListMediaInput, MediaListPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_account, get_media, list_media)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.meta_instagram_business.connection')


class CredentialMaterialError(ValueError):
    "Stored Instagram Business credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("Instagram Business stored credential does not match the connector credential fields")
        if set(material) - set(('user_access_token',)):
            raise CredentialMaterialError("Instagram Business stored credential does not match the connector credential fields")
        user_access_token = material.get("user_access_token")
        if user_access_token is not None and not (isinstance(user_access_token, str)):
            raise CredentialMaterialError("Instagram Business credential user_access_token has an invalid type")
        if not user_access_token:
            raise CredentialMaterialError("Instagram Business credential user_access_token is required")
        return Credentials(SecretString(user_access_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Instagram Business connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Instagram Business project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Instagram Business project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.meta_instagram_business.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Instagram Business configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Instagram Business configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Instagram Business configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Instagram Business configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
