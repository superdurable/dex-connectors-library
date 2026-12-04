# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString, CredentialRefreshDriver
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject
from dex_connectors.sdk.projectconfig.provider import RefreshingCredentialProvider
from dex_connectors.sdk.oauthtoken import ManifestCredentialRefreshDriver

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_ACCOUNT_DEFINITION, GET_CONTAINER_DEFINITION, GET_ENVIRONMENT_DEFINITION, GET_FOLDER_DEFINITION, GET_TAG_DEFINITION, GET_TEMPLATE_DEFINITION, GET_TRIGGER_DEFINITION, GET_VARIABLE_DEFINITION, GET_VERSION_DEFINITION, GET_WORKSPACE_DEFINITION, LIST_ACCOUNTS_DEFINITION, LIST_CONTAINERS_DEFINITION, LIST_ENVIRONMENTS_DEFINITION, LIST_FOLDERS_DEFINITION, LIST_TAGS_DEFINITION, LIST_TEMPLATES_DEFINITION, LIST_TRIGGERS_DEFINITION, LIST_VARIABLES_DEFINITION, LIST_WORKSPACES_DEFINITION
from .refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from ..models import AccountsPage, ContainersPage, ListAccountsInput, ListChildResourcesInput, ListContainersInput, ListTagsInput, ResourcePathInput, TagManagerResource, TagManagerResourcesPage, TagsPage

class Connection:

    __slots__ = ('_get_tag', '_list_triggers', '_get_trigger', '_list_variables', '_get_variable', '_list_folders', '_get_folder', '_list_templates', '_get_template', '_list_environments', '_get_environment', '_get_version', '_get_account', '_get_container', '_list_workspaces', '_get_workspace', '_list_accounts', '_list_containers', '_list_tags', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_tag: Query[ResourcePathInput, TagManagerResource],
        list_triggers: Query[ListChildResourcesInput, TagManagerResourcesPage],
        get_trigger: Query[ResourcePathInput, TagManagerResource],
        list_variables: Query[ListChildResourcesInput, TagManagerResourcesPage],
        get_variable: Query[ResourcePathInput, TagManagerResource],
        list_folders: Query[ListChildResourcesInput, TagManagerResourcesPage],
        get_folder: Query[ResourcePathInput, TagManagerResource],
        list_templates: Query[ListChildResourcesInput, TagManagerResourcesPage],
        get_template: Query[ResourcePathInput, TagManagerResource],
        list_environments: Query[ListChildResourcesInput, TagManagerResourcesPage],
        get_environment: Query[ResourcePathInput, TagManagerResource],
        get_version: Query[ResourcePathInput, TagManagerResource],
        get_account: Query[ResourcePathInput, TagManagerResource],
        get_container: Query[ResourcePathInput, TagManagerResource],
        list_workspaces: Query[ListChildResourcesInput, TagManagerResourcesPage],
        get_workspace: Query[ResourcePathInput, TagManagerResource],
        list_accounts: Query[ListAccountsInput, AccountsPage],
        list_containers: Query[ListContainersInput, ContainersPage],
        list_tags: Query[ListTagsInput, TagsPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_tag is None or list_triggers is None or get_trigger is None or list_variables is None or get_variable is None or list_folders is None or get_folder is None or list_templates is None or get_template is None or list_environments is None or get_environment is None or get_version is None or get_account is None or get_container is None or list_workspaces is None or get_workspace is None or list_accounts is None or list_containers is None or list_tags is None:
            raise ValueError("Google Tag Manager connection provider and operations are required")
        if get_tag.definition().operation != GET_TAG_DEFINITION.operation:
            raise ValueError("Google Tag Manager connection operation identity differs")
        if list_triggers.definition().operation != LIST_TRIGGERS_DEFINITION.operation:
            raise ValueError("Google Tag Manager connection operation identity differs")
        if get_trigger.definition().operation != GET_TRIGGER_DEFINITION.operation:
            raise ValueError("Google Tag Manager connection operation identity differs")
        if list_variables.definition().operation != LIST_VARIABLES_DEFINITION.operation:
            raise ValueError("Google Tag Manager connection operation identity differs")
        if get_variable.definition().operation != GET_VARIABLE_DEFINITION.operation:
            raise ValueError("Google Tag Manager connection operation identity differs")
        if list_folders.definition().operation != LIST_FOLDERS_DEFINITION.operation:
            raise ValueError("Google Tag Manager connection operation identity differs")
        if get_folder.definition().operation != GET_FOLDER_DEFINITION.operation:
            raise ValueError("Google Tag Manager connection operation identity differs")
        if list_templates.definition().operation != LIST_TEMPLATES_DEFINITION.operation:
            raise ValueError("Google Tag Manager connection operation identity differs")
        if get_template.definition().operation != GET_TEMPLATE_DEFINITION.operation:
            raise ValueError("Google Tag Manager connection operation identity differs")
        if list_environments.definition().operation != LIST_ENVIRONMENTS_DEFINITION.operation:
            raise ValueError("Google Tag Manager connection operation identity differs")
        if get_environment.definition().operation != GET_ENVIRONMENT_DEFINITION.operation:
            raise ValueError("Google Tag Manager connection operation identity differs")
        if get_version.definition().operation != GET_VERSION_DEFINITION.operation:
            raise ValueError("Google Tag Manager connection operation identity differs")
        if get_account.definition().operation != GET_ACCOUNT_DEFINITION.operation:
            raise ValueError("Google Tag Manager connection operation identity differs")
        if get_container.definition().operation != GET_CONTAINER_DEFINITION.operation:
            raise ValueError("Google Tag Manager connection operation identity differs")
        if list_workspaces.definition().operation != LIST_WORKSPACES_DEFINITION.operation:
            raise ValueError("Google Tag Manager connection operation identity differs")
        if get_workspace.definition().operation != GET_WORKSPACE_DEFINITION.operation:
            raise ValueError("Google Tag Manager connection operation identity differs")
        if list_accounts.definition().operation != LIST_ACCOUNTS_DEFINITION.operation:
            raise ValueError("Google Tag Manager connection operation identity differs")
        if list_containers.definition().operation != LIST_CONTAINERS_DEFINITION.operation:
            raise ValueError("Google Tag Manager connection operation identity differs")
        if list_tags.definition().operation != LIST_TAGS_DEFINITION.operation:
            raise ValueError("Google Tag Manager connection operation identity differs")
        self.reference = reference
        self._get_tag = get_tag
        self._list_triggers = list_triggers
        self._get_trigger = get_trigger
        self._list_variables = list_variables
        self._get_variable = get_variable
        self._list_folders = list_folders
        self._get_folder = get_folder
        self._list_templates = list_templates
        self._get_template = get_template
        self._list_environments = list_environments
        self._get_environment = get_environment
        self._get_version = get_version
        self._get_account = get_account
        self._get_container = get_container
        self._list_workspaces = list_workspaces
        self._get_workspace = get_workspace
        self._list_accounts = list_accounts
        self._list_containers = list_containers
        self._list_tags = list_tags
        self._client = client

    def get_tag(self) -> Query[ResourcePathInput, TagManagerResource]:
        return self._get_tag

    def list_triggers(self) -> Query[ListChildResourcesInput, TagManagerResourcesPage]:
        return self._list_triggers

    def get_trigger(self) -> Query[ResourcePathInput, TagManagerResource]:
        return self._get_trigger

    def list_variables(self) -> Query[ListChildResourcesInput, TagManagerResourcesPage]:
        return self._list_variables

    def get_variable(self) -> Query[ResourcePathInput, TagManagerResource]:
        return self._get_variable

    def list_folders(self) -> Query[ListChildResourcesInput, TagManagerResourcesPage]:
        return self._list_folders

    def get_folder(self) -> Query[ResourcePathInput, TagManagerResource]:
        return self._get_folder

    def list_templates(self) -> Query[ListChildResourcesInput, TagManagerResourcesPage]:
        return self._list_templates

    def get_template(self) -> Query[ResourcePathInput, TagManagerResource]:
        return self._get_template

    def list_environments(self) -> Query[ListChildResourcesInput, TagManagerResourcesPage]:
        return self._list_environments

    def get_environment(self) -> Query[ResourcePathInput, TagManagerResource]:
        return self._get_environment

    def get_version(self) -> Query[ResourcePathInput, TagManagerResource]:
        return self._get_version

    def get_account(self) -> Query[ResourcePathInput, TagManagerResource]:
        return self._get_account

    def get_container(self) -> Query[ResourcePathInput, TagManagerResource]:
        return self._get_container

    def list_workspaces(self) -> Query[ListChildResourcesInput, TagManagerResourcesPage]:
        return self._list_workspaces

    def get_workspace(self) -> Query[ResourcePathInput, TagManagerResource]:
        return self._get_workspace

    def list_accounts(self) -> Query[ListAccountsInput, AccountsPage]:
        return self._list_accounts

    def list_containers(self) -> Query[ListContainersInput, ContainersPage]:
        return self._list_containers

    def list_tags(self) -> Query[ListTagsInput, TagsPage]:
        return self._list_tags

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "google_tag_manager.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Google Tag Manager connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.google_tag_manager.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Google Tag Manager client is required")
    return Connection(reference, client.get_tag(), client.list_triggers(), client.get_trigger(), client.list_variables(), client.get_variable(), client.list_folders(), client.get_folder(), client.list_templates(), client.get_template(), client.list_environments(), client.get_environment(), client.get_version(), client.get_account(), client.get_container(), client.list_workspaces(), client.get_workspace(), client.list_accounts(), client.list_containers(), client.list_tags(), client)

setattr(new_connection, '__module__', 'dex_connectors.google_tag_manager.connection')


def new_connection_with_operations(
    get_tag: Query[ResourcePathInput, TagManagerResource],
    list_triggers: Query[ListChildResourcesInput, TagManagerResourcesPage],
    get_trigger: Query[ResourcePathInput, TagManagerResource],
    list_variables: Query[ListChildResourcesInput, TagManagerResourcesPage],
    get_variable: Query[ResourcePathInput, TagManagerResource],
    list_folders: Query[ListChildResourcesInput, TagManagerResourcesPage],
    get_folder: Query[ResourcePathInput, TagManagerResource],
    list_templates: Query[ListChildResourcesInput, TagManagerResourcesPage],
    get_template: Query[ResourcePathInput, TagManagerResource],
    list_environments: Query[ListChildResourcesInput, TagManagerResourcesPage],
    get_environment: Query[ResourcePathInput, TagManagerResource],
    get_version: Query[ResourcePathInput, TagManagerResource],
    get_account: Query[ResourcePathInput, TagManagerResource],
    get_container: Query[ResourcePathInput, TagManagerResource],
    list_workspaces: Query[ListChildResourcesInput, TagManagerResourcesPage],
    get_workspace: Query[ResourcePathInput, TagManagerResource],
    list_accounts: Query[ListAccountsInput, AccountsPage],
    list_containers: Query[ListContainersInput, ContainersPage],
    list_tags: Query[ListTagsInput, TagsPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_tag, list_triggers, get_trigger, list_variables, get_variable, list_folders, get_folder, list_templates, get_template, list_environments, get_environment, get_version, get_account, get_container, list_workspaces, get_workspace, list_accounts, list_containers, list_tags)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.google_tag_manager.connection')


class CredentialMaterialError(ValueError):
    "Stored Google Tag Manager credential material fails the connector credential checks, so no retry can succeed."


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


def decode_credentials(material: dict[str, Any], *, shared: bool = False) -> Credentials:
    if not isinstance(material, dict):
        raise CredentialMaterialError("Google Tag Manager stored credential does not match the connector credential fields")
    if set(material) - set(('oauth_client_id', 'oauth_client_secret', 'access_token', 'refresh_token')):
        raise CredentialMaterialError("Google Tag Manager stored credential does not match the connector credential fields")
    is_shared = shared
    oauth_client_id = material.get("oauth_client_id")
    if oauth_client_id is not None and not (isinstance(oauth_client_id, str)):
        raise CredentialMaterialError("Google Tag Manager credential oauth_client_id has an invalid type")
    oauth_client_secret = material.get("oauth_client_secret")
    if oauth_client_secret is not None and not (isinstance(oauth_client_secret, str)):
        raise CredentialMaterialError("Google Tag Manager credential oauth_client_secret has an invalid type")
    access_token = material.get("access_token")
    if access_token is not None and not (isinstance(access_token, str)):
        raise CredentialMaterialError("Google Tag Manager credential access_token has an invalid type")
    refresh_token = material.get("refresh_token")
    if refresh_token is not None and not (isinstance(refresh_token, str)):
        raise CredentialMaterialError("Google Tag Manager credential refresh_token has an invalid type")
    if not oauth_client_id:
        raise CredentialMaterialError("Google Tag Manager credential oauth_client_id is required")
    if not oauth_client_secret and not is_shared:
        raise CredentialMaterialError("Google Tag Manager credential oauth_client_secret is required")
    if not access_token:
        raise CredentialMaterialError("Google Tag Manager credential access_token is required")
    if not refresh_token and not is_shared:
        raise CredentialMaterialError("Google Tag Manager credential refresh_token is required")
    return Credentials(oauth_client_id, SecretString(oauth_client_secret or ''), SecretString(access_token), SecretString(refresh_token or ''))


def decode_shared_credentials(material: dict[str, Any]) -> Credentials:
    return decode_credentials(material, shared=True)


def encode_credentials(credentials: Credentials) -> dict[str, Any]:
    material: dict[str, Any] = {}
    if credentials.oauth_client_id:
        material["oauth_client_id"] = credentials.oauth_client_id
    if credentials.oauth_client_secret.reveal():
        material["oauth_client_secret"] = credentials.oauth_client_secret.reveal()
    if credentials.access_token.reveal():
        material["access_token"] = credentials.access_token.reveal()
    if credentials.refresh_token.reveal():
        material["refresh_token"] = credentials.refresh_token.reveal()
    decode_credentials(material)
    return material


class _ProjectCredentialSource:
    def __init__(self, project: LoadedProject, key: ConnectionKey, http_client: httpx.AsyncClient, settings: dict[str, Any]) -> None:
        self.provider = RefreshingCredentialProvider(
            project.connections, key, decode_credentials, encode_credentials, decode_shared_credentials
        )
        self.driver = ManifestCredentialRefreshDriver[Credentials]("Google Tag Manager", AUTHORIZATION, CREDENTIAL_FIELDS, http_client, settings=settings)

    async def resolve(self, call: Call) -> Credentials:
        return await self.provider.resolve_with_refresh(call, self.driver)

    async def resolve_with_refresh(self, call: Call, driver: CredentialRefreshDriver[Credentials] | None = None) -> Credentials:
        return await self.provider.resolve_with_refresh(call, driver or self.driver)

    async def resolve_after_rejection(self, call: Call, driver: CredentialRefreshDriver[Credentials] | None = None) -> Credentials:
        return await self.provider.resolve_after_rejection(call, driver or self.driver)


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Google Tag Manager connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Google Tag Manager project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Google Tag Manager project connection provider differs")
    config = _decode_config(matching[0].configuration)
    http_client = http_client or httpx.AsyncClient()
    client = Client(config, _ProjectCredentialSource(project, key, http_client, matching[0].configuration), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.google_tag_manager.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Google Tag Manager configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Google Tag Manager configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Google Tag Manager configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Google Tag Manager configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
