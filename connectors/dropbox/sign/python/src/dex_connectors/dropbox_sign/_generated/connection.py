# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CANCEL_INCOMPLETE_SIGNATURE_REQUEST_DEFINITION, DELETE_TEMPLATE_DEFINITION, GET_SIGNATURE_REQUEST_DEFINITION, GET_TEMPLATE_DEFINITION, LIST_SIGNATURE_REQUESTS_DEFINITION, LIST_TEMPLATES_DEFINITION, REMIND_SIGNATURE_REQUEST_DEFINITION, SEND_SIGNATURE_REQUEST_DEFINITION, SEND_SIGNATURE_REQUEST_WITH_TEMPLATE_DEFINITION, UPDATE_SIGNER_NAME_DEFINITION
from ..models import CancellationQueued, DeletedTemplate, GetSignatureRequestInput, ListSignatureRequestsInput, ListTemplatesInput, RemindSignatureRequestInput, SendSignatureRequestInput, SendSignatureRequestWithTemplateInput, SignatureRequestPage, SignatureRequestStatus, TemplateIdentityInput, TemplateMetadata, TemplatesPage, UpdateSignerNameInput, UpdatedSignerName

class Connection:

    __slots__ = ('_get_signature_request', '_list_signature_requests', '_send_signature_request', '_send_signature_request_with_template', '_cancel_incomplete_signature_request', '_remind_signature_request', '_update_signer_name', '_list_templates', '_get_template', '_delete_template', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_signature_request: Query[GetSignatureRequestInput, SignatureRequestStatus],
        list_signature_requests: Query[ListSignatureRequestsInput, SignatureRequestPage],
        send_signature_request: Mutation[SendSignatureRequestInput, SignatureRequestStatus],
        send_signature_request_with_template: Mutation[SendSignatureRequestWithTemplateInput, SignatureRequestStatus],
        cancel_incomplete_signature_request: Mutation[GetSignatureRequestInput, CancellationQueued],
        remind_signature_request: Mutation[RemindSignatureRequestInput, SignatureRequestStatus],
        update_signer_name: Mutation[UpdateSignerNameInput, UpdatedSignerName],
        list_templates: Query[ListTemplatesInput, TemplatesPage],
        get_template: Query[TemplateIdentityInput, TemplateMetadata],
        delete_template: Mutation[TemplateIdentityInput, DeletedTemplate],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_signature_request is None or list_signature_requests is None or send_signature_request is None or send_signature_request_with_template is None or cancel_incomplete_signature_request is None or remind_signature_request is None or update_signer_name is None or list_templates is None or get_template is None or delete_template is None:
            raise ValueError("Dropbox Sign connection provider and operations are required")
        if get_signature_request.definition().operation != GET_SIGNATURE_REQUEST_DEFINITION.operation:
            raise ValueError("Dropbox Sign connection operation identity differs")
        if list_signature_requests.definition().operation != LIST_SIGNATURE_REQUESTS_DEFINITION.operation:
            raise ValueError("Dropbox Sign connection operation identity differs")
        if send_signature_request.definition().operation != SEND_SIGNATURE_REQUEST_DEFINITION.operation:
            raise ValueError("Dropbox Sign connection operation identity differs")
        if send_signature_request_with_template.definition().operation != SEND_SIGNATURE_REQUEST_WITH_TEMPLATE_DEFINITION.operation:
            raise ValueError("Dropbox Sign connection operation identity differs")
        if cancel_incomplete_signature_request.definition().operation != CANCEL_INCOMPLETE_SIGNATURE_REQUEST_DEFINITION.operation:
            raise ValueError("Dropbox Sign connection operation identity differs")
        if remind_signature_request.definition().operation != REMIND_SIGNATURE_REQUEST_DEFINITION.operation:
            raise ValueError("Dropbox Sign connection operation identity differs")
        if update_signer_name.definition().operation != UPDATE_SIGNER_NAME_DEFINITION.operation:
            raise ValueError("Dropbox Sign connection operation identity differs")
        if list_templates.definition().operation != LIST_TEMPLATES_DEFINITION.operation:
            raise ValueError("Dropbox Sign connection operation identity differs")
        if get_template.definition().operation != GET_TEMPLATE_DEFINITION.operation:
            raise ValueError("Dropbox Sign connection operation identity differs")
        if delete_template.definition().operation != DELETE_TEMPLATE_DEFINITION.operation:
            raise ValueError("Dropbox Sign connection operation identity differs")
        self.reference = reference
        self._get_signature_request = get_signature_request
        self._list_signature_requests = list_signature_requests
        self._send_signature_request = send_signature_request
        self._send_signature_request_with_template = send_signature_request_with_template
        self._cancel_incomplete_signature_request = cancel_incomplete_signature_request
        self._remind_signature_request = remind_signature_request
        self._update_signer_name = update_signer_name
        self._list_templates = list_templates
        self._get_template = get_template
        self._delete_template = delete_template
        self._client = client

    def get_signature_request(self) -> Query[GetSignatureRequestInput, SignatureRequestStatus]:
        return self._get_signature_request

    def list_signature_requests(self) -> Query[ListSignatureRequestsInput, SignatureRequestPage]:
        return self._list_signature_requests

    def send_signature_request(self) -> Mutation[SendSignatureRequestInput, SignatureRequestStatus]:
        return self._send_signature_request

    def send_signature_request_with_template(self) -> Mutation[SendSignatureRequestWithTemplateInput, SignatureRequestStatus]:
        return self._send_signature_request_with_template

    def cancel_incomplete_signature_request(self) -> Mutation[GetSignatureRequestInput, CancellationQueued]:
        return self._cancel_incomplete_signature_request

    def remind_signature_request(self) -> Mutation[RemindSignatureRequestInput, SignatureRequestStatus]:
        return self._remind_signature_request

    def update_signer_name(self) -> Mutation[UpdateSignerNameInput, UpdatedSignerName]:
        return self._update_signer_name

    def list_templates(self) -> Query[ListTemplatesInput, TemplatesPage]:
        return self._list_templates

    def get_template(self) -> Query[TemplateIdentityInput, TemplateMetadata]:
        return self._get_template

    def delete_template(self) -> Mutation[TemplateIdentityInput, DeletedTemplate]:
        return self._delete_template

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "dropbox_sign.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Dropbox Sign connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.dropbox_sign.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Dropbox Sign client is required")
    return Connection(reference, client.get_signature_request(), client.list_signature_requests(), client.send_signature_request(), client.send_signature_request_with_template(), client.cancel_incomplete_signature_request(), client.remind_signature_request(), client.update_signer_name(), client.list_templates(), client.get_template(), client.delete_template(), client)

setattr(new_connection, '__module__', 'dex_connectors.dropbox_sign.connection')


def new_connection_with_operations(
    get_signature_request: Query[GetSignatureRequestInput, SignatureRequestStatus],
    list_signature_requests: Query[ListSignatureRequestsInput, SignatureRequestPage],
    send_signature_request: Mutation[SendSignatureRequestInput, SignatureRequestStatus],
    send_signature_request_with_template: Mutation[SendSignatureRequestWithTemplateInput, SignatureRequestStatus],
    cancel_incomplete_signature_request: Mutation[GetSignatureRequestInput, CancellationQueued],
    remind_signature_request: Mutation[RemindSignatureRequestInput, SignatureRequestStatus],
    update_signer_name: Mutation[UpdateSignerNameInput, UpdatedSignerName],
    list_templates: Query[ListTemplatesInput, TemplatesPage],
    get_template: Query[TemplateIdentityInput, TemplateMetadata],
    delete_template: Mutation[TemplateIdentityInput, DeletedTemplate],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_signature_request, list_signature_requests, send_signature_request, send_signature_request_with_template, cancel_incomplete_signature_request, remind_signature_request, update_signer_name, list_templates, get_template, delete_template)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.dropbox_sign.connection')


class CredentialMaterialError(ValueError):
    "Stored Dropbox Sign credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Dropbox Sign stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Dropbox Sign stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Dropbox Sign credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Dropbox Sign credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Dropbox Sign connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Dropbox Sign project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Dropbox Sign project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.dropbox_sign.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Dropbox Sign configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Dropbox Sign configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Dropbox Sign configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Dropbox Sign configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
