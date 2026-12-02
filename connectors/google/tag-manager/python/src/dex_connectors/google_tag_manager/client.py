# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Google Tag Manager HTTP transport and OAuth credential resolution."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING

import httpx
from dex_connectors.sdk import Call, CredentialProvider, Query, ReauthorizationRequiredError
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    is_header_safe_credential,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
    validate_base_url,
)

from ._generated import definitions
from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from .operations import (
    ListAccountsOperation,
    ListContainersOperation,
    ListTagsOperation,
    _GetResource,
    _ListResources,
)

if TYPE_CHECKING:
    from .models import (
        ListChildResourcesInput,
        ResourcePathInput,
        TagManagerResource,
        TagManagerResourcesPage,
    )


@dataclass(frozen=True, slots=True)
class Exchange:
    """One provider response or transport failure with send evidence."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""
    request_sent: bool = False


class Client:
    """Resolve Google Tag Manager OAuth credentials per call and send bounded requests."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Google Tag Manager configuration and credential source are required")
        if config.timeout_seconds <= 0 or config.max_response_bytes < 1:
            raise ValueError("Google Tag Manager request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)

    def list_accounts(self) -> ListAccountsOperation:
        """Bind the accessible account Query."""
        return ListAccountsOperation(self)

    def list_containers(self) -> ListContainersOperation:
        """Bind the account container Query."""
        return ListContainersOperation(self)

    def list_tags(self) -> ListTagsOperation:
        """Bind the workspace tag Query."""
        return ListTagsOperation(self)

    def get_account(self) -> Query[ResourcePathInput, TagManagerResource]:
        """Read one account."""
        return _GetResource(self, definitions.GET_ACCOUNT_DEFINITION, "accounts")

    def get_container(self) -> Query[ResourcePathInput, TagManagerResource]:
        """Read one container."""
        return _GetResource(self, definitions.GET_CONTAINER_DEFINITION, "accounts/*/containers")

    def list_workspaces(self) -> Query[ListChildResourcesInput, TagManagerResourcesPage]:
        """List the workspaces under the given parent."""
        return _ListResources(
            self, definitions.LIST_WORKSPACES_DEFINITION, "accounts/*/containers", "workspaces", "workspace"
        )

    def get_workspace(self) -> Query[ResourcePathInput, TagManagerResource]:
        """Read one workspace."""
        return _GetResource(self, definitions.GET_WORKSPACE_DEFINITION, "accounts/*/containers/*/workspaces")

    def get_tag(self) -> Query[ResourcePathInput, TagManagerResource]:
        """Read one tag."""
        return _GetResource(self, definitions.GET_TAG_DEFINITION, "accounts/*/containers/*/workspaces/*/tags")

    def list_triggers(self) -> Query[ListChildResourcesInput, TagManagerResourcesPage]:
        """List the triggers under the given parent."""
        return _ListResources(
            self,
            definitions.LIST_TRIGGERS_DEFINITION,
            "accounts/*/containers/*/workspaces",
            "triggers",
            "trigger",
        )

    def get_trigger(self) -> Query[ResourcePathInput, TagManagerResource]:
        """Read one trigger."""
        return _GetResource(
            self, definitions.GET_TRIGGER_DEFINITION, "accounts/*/containers/*/workspaces/*/triggers"
        )

    def list_variables(self) -> Query[ListChildResourcesInput, TagManagerResourcesPage]:
        """List the variables under the given parent."""
        return _ListResources(
            self,
            definitions.LIST_VARIABLES_DEFINITION,
            "accounts/*/containers/*/workspaces",
            "variables",
            "variable",
        )

    def get_variable(self) -> Query[ResourcePathInput, TagManagerResource]:
        """Read one variable."""
        return _GetResource(
            self, definitions.GET_VARIABLE_DEFINITION, "accounts/*/containers/*/workspaces/*/variables"
        )

    def list_folders(self) -> Query[ListChildResourcesInput, TagManagerResourcesPage]:
        """List the folders under the given parent."""
        return _ListResources(
            self,
            definitions.LIST_FOLDERS_DEFINITION,
            "accounts/*/containers/*/workspaces",
            "folders",
            "folder",
        )

    def get_folder(self) -> Query[ResourcePathInput, TagManagerResource]:
        """Read one folder."""
        return _GetResource(
            self, definitions.GET_FOLDER_DEFINITION, "accounts/*/containers/*/workspaces/*/folders"
        )

    def list_templates(self) -> Query[ListChildResourcesInput, TagManagerResourcesPage]:
        """List the templates under the given parent."""
        return _ListResources(
            self,
            definitions.LIST_TEMPLATES_DEFINITION,
            "accounts/*/containers/*/workspaces",
            "templates",
            "template",
        )

    def get_template(self) -> Query[ResourcePathInput, TagManagerResource]:
        """Read one template."""
        return _GetResource(
            self, definitions.GET_TEMPLATE_DEFINITION, "accounts/*/containers/*/workspaces/*/templates"
        )

    def list_environments(self) -> Query[ListChildResourcesInput, TagManagerResourcesPage]:
        """List the environments under the given parent."""
        return _ListResources(
            self,
            definitions.LIST_ENVIRONMENTS_DEFINITION,
            "accounts/*/containers",
            "environments",
            "environment",
        )

    def get_environment(self) -> Query[ResourcePathInput, TagManagerResource]:
        """Read one environment."""
        return _GetResource(
            self, definitions.GET_ENVIRONMENT_DEFINITION, "accounts/*/containers/*/environments"
        )

    def get_version(self) -> Query[ResourcePathInput, TagManagerResource]:
        """Read one version."""
        return _GetResource(self, definitions.GET_VERSION_DEFINITION, "accounts/*/containers/*/versions")

    async def aclose(self) -> None:
        """Close the transport after Worker shutdown."""
        await self.http_client.aclose()

    async def resolve_token(self, call: Call) -> tuple[str, str]:
        """Return a header-safe bearer token or a safe failure class."""
        try:
            credentials = await self.credentials.resolve(call)
        except ReauthorizationRequiredError:
            return "", "credential"
        except (ValueError, LookupError, OSError):
            return "", "refresh"
        token = credentials.access_token.reveal()
        if not is_header_safe_credential(token):
            return "", "credential"
        return token, ""

    async def request(
        self,
        call: Call,
        path: str,
        *,
        token: str | None = None,
    ) -> Exchange:
        """Send one bounded HTTP request without returning provider error text."""
        if token is None:
            token, error = await self.resolve_token(call)
            if error:
                return Exchange(error=error)
        headers = {
            "Accept": "application/json",
            "Authorization": "Bearer " + token,
            "User-Agent": "Dex Connector (https://superdurable.io)",
        }
        try:
            request = self.http_client.build_request(
                "GET",
                self.base_url + path,
                headers=headers,
            )
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError as error:
            return Exchange(error="request", request_sent=not error.provably_not_sent)
        except (httpx.HTTPError, ValueError):
            return Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
                read_error = ""
            except BodyTooLargeError:
                body, read_error = b"", "too_large"
            except ProviderTransportError:
                body, read_error = b"", "read"
            if token.encode() in body:
                return Exchange(response.status_code, b"", retry_after, "credential", True)
            return Exchange(response.status_code, body, retry_after, read_error, True)
        finally:
            await response.aclose()
