# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, ADD_SIGNER_DEFINITION, CREATE_DRAFT_PACKAGE_DEFINITION, DELETE_PACKAGE_DEFINITION, GET_PACKAGE_DEFINITION, GET_SIGNER_ROLE_DEFINITION, LIST_PACKAGES_DEFINITION, LIST_SIGNER_ROLES_DEFINITION, REMOVE_SIGNER_DEFINITION, SEND_PACKAGE_DEFINITION, TRASH_PACKAGE_DEFINITION, UPDATE_PACKAGE_NAME_DEFINITION, UPDATE_SIGNER_DEFINITION
from ..models import AddSignerInput, CreateDraftPackageInput, CreatedPackage, DeletePackageInput, DeletedPackage, GetPackageInput, GetSignerRoleInput, ListPackagesInput, ListSignerRolesInput, PackageStatus, PackagesPage, RemoveSignerInput, SendPackageInput, SentPackage, SignerRoleID, SignerRoleIDsPage, TrashPackageInput, TrashedPackage, UpdatePackageNameInput, UpdateSignerInput, UpdatedPackage

class Connection:

    __slots__ = ('_get_package', '_list_packages', '_create_draft_package', '_update_package_name', '_send_package', '_trash_package', '_delete_package', '_list_signer_roles', '_get_signer_role', '_add_signer', '_update_signer', '_remove_signer', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_package: Query[GetPackageInput, PackageStatus],
        list_packages: Query[ListPackagesInput, PackagesPage],
        create_draft_package: Mutation[CreateDraftPackageInput, CreatedPackage],
        update_package_name: Mutation[UpdatePackageNameInput, UpdatedPackage],
        send_package: Mutation[SendPackageInput, SentPackage],
        trash_package: Mutation[TrashPackageInput, TrashedPackage],
        delete_package: Mutation[DeletePackageInput, DeletedPackage],
        list_signer_roles: Query[ListSignerRolesInput, SignerRoleIDsPage],
        get_signer_role: Query[GetSignerRoleInput, SignerRoleID],
        add_signer: Mutation[AddSignerInput, SignerRoleID],
        update_signer: Mutation[UpdateSignerInput, SignerRoleID],
        remove_signer: Mutation[RemoveSignerInput, SignerRoleID],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_package is None or list_packages is None or create_draft_package is None or update_package_name is None or send_package is None or trash_package is None or delete_package is None or list_signer_roles is None or get_signer_role is None or add_signer is None or update_signer is None or remove_signer is None:
            raise ValueError("OneSpan Sign connection provider and operations are required")
        if get_package.definition().operation != GET_PACKAGE_DEFINITION.operation:
            raise ValueError("OneSpan Sign connection operation identity differs")
        if list_packages.definition().operation != LIST_PACKAGES_DEFINITION.operation:
            raise ValueError("OneSpan Sign connection operation identity differs")
        if create_draft_package.definition().operation != CREATE_DRAFT_PACKAGE_DEFINITION.operation:
            raise ValueError("OneSpan Sign connection operation identity differs")
        if update_package_name.definition().operation != UPDATE_PACKAGE_NAME_DEFINITION.operation:
            raise ValueError("OneSpan Sign connection operation identity differs")
        if send_package.definition().operation != SEND_PACKAGE_DEFINITION.operation:
            raise ValueError("OneSpan Sign connection operation identity differs")
        if trash_package.definition().operation != TRASH_PACKAGE_DEFINITION.operation:
            raise ValueError("OneSpan Sign connection operation identity differs")
        if delete_package.definition().operation != DELETE_PACKAGE_DEFINITION.operation:
            raise ValueError("OneSpan Sign connection operation identity differs")
        if list_signer_roles.definition().operation != LIST_SIGNER_ROLES_DEFINITION.operation:
            raise ValueError("OneSpan Sign connection operation identity differs")
        if get_signer_role.definition().operation != GET_SIGNER_ROLE_DEFINITION.operation:
            raise ValueError("OneSpan Sign connection operation identity differs")
        if add_signer.definition().operation != ADD_SIGNER_DEFINITION.operation:
            raise ValueError("OneSpan Sign connection operation identity differs")
        if update_signer.definition().operation != UPDATE_SIGNER_DEFINITION.operation:
            raise ValueError("OneSpan Sign connection operation identity differs")
        if remove_signer.definition().operation != REMOVE_SIGNER_DEFINITION.operation:
            raise ValueError("OneSpan Sign connection operation identity differs")
        self.reference = reference
        self._get_package = get_package
        self._list_packages = list_packages
        self._create_draft_package = create_draft_package
        self._update_package_name = update_package_name
        self._send_package = send_package
        self._trash_package = trash_package
        self._delete_package = delete_package
        self._list_signer_roles = list_signer_roles
        self._get_signer_role = get_signer_role
        self._add_signer = add_signer
        self._update_signer = update_signer
        self._remove_signer = remove_signer
        self._client = client

    def get_package(self) -> Query[GetPackageInput, PackageStatus]:
        return self._get_package

    def list_packages(self) -> Query[ListPackagesInput, PackagesPage]:
        return self._list_packages

    def create_draft_package(self) -> Mutation[CreateDraftPackageInput, CreatedPackage]:
        return self._create_draft_package

    def update_package_name(self) -> Mutation[UpdatePackageNameInput, UpdatedPackage]:
        return self._update_package_name

    def send_package(self) -> Mutation[SendPackageInput, SentPackage]:
        return self._send_package

    def trash_package(self) -> Mutation[TrashPackageInput, TrashedPackage]:
        return self._trash_package

    def delete_package(self) -> Mutation[DeletePackageInput, DeletedPackage]:
        return self._delete_package

    def list_signer_roles(self) -> Query[ListSignerRolesInput, SignerRoleIDsPage]:
        return self._list_signer_roles

    def get_signer_role(self) -> Query[GetSignerRoleInput, SignerRoleID]:
        return self._get_signer_role

    def add_signer(self) -> Mutation[AddSignerInput, SignerRoleID]:
        return self._add_signer

    def update_signer(self) -> Mutation[UpdateSignerInput, SignerRoleID]:
        return self._update_signer

    def remove_signer(self) -> Mutation[RemoveSignerInput, SignerRoleID]:
        return self._remove_signer

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "onespan_sign.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("OneSpan Sign connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.onespan_sign.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("OneSpan Sign client is required")
    return Connection(reference, client.get_package(), client.list_packages(), client.create_draft_package(), client.update_package_name(), client.send_package(), client.trash_package(), client.delete_package(), client.list_signer_roles(), client.get_signer_role(), client.add_signer(), client.update_signer(), client.remove_signer(), client)

setattr(new_connection, '__module__', 'dex_connectors.onespan_sign.connection')


def new_connection_with_operations(
    get_package: Query[GetPackageInput, PackageStatus],
    list_packages: Query[ListPackagesInput, PackagesPage],
    create_draft_package: Mutation[CreateDraftPackageInput, CreatedPackage],
    update_package_name: Mutation[UpdatePackageNameInput, UpdatedPackage],
    send_package: Mutation[SendPackageInput, SentPackage],
    trash_package: Mutation[TrashPackageInput, TrashedPackage],
    delete_package: Mutation[DeletePackageInput, DeletedPackage],
    list_signer_roles: Query[ListSignerRolesInput, SignerRoleIDsPage],
    get_signer_role: Query[GetSignerRoleInput, SignerRoleID],
    add_signer: Mutation[AddSignerInput, SignerRoleID],
    update_signer: Mutation[UpdateSignerInput, SignerRoleID],
    remove_signer: Mutation[RemoveSignerInput, SignerRoleID],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_package, list_packages, create_draft_package, update_package_name, send_package, trash_package, delete_package, list_signer_roles, get_signer_role, add_signer, update_signer, remove_signer)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.onespan_sign.connection')


class CredentialMaterialError(ValueError):
    "Stored OneSpan Sign credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("OneSpan Sign stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("OneSpan Sign stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("OneSpan Sign credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("OneSpan Sign credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("OneSpan Sign connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("OneSpan Sign project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("OneSpan Sign project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.onespan_sign.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("OneSpan Sign configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("OneSpan Sign configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("OneSpan Sign configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("OneSpan Sign configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
