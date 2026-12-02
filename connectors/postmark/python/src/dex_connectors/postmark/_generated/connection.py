# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, ACTIVATE_BOUNCE_DEFINITION, BYPASS_INBOUND_MESSAGE_DEFINITION, CREATE_SUPPRESSION_DEFINITION, CREATE_TEMPLATE_DEFINITION, DELETE_SUPPRESSION_DEFINITION, DELETE_TEMPLATE_DEFINITION, GET_BOUNCE_DEFINITION, GET_INBOUND_MESSAGE_DETAILS_DEFINITION, GET_MESSAGE_DETAILS_DEFINITION, GET_TEMPLATE_DEFINITION, LIST_BOUNCES_DEFINITION, LIST_INBOUND_MESSAGES_DEFINITION, LIST_OUTBOUND_MESSAGES_DEFINITION, LIST_SUPPRESSIONS_DEFINITION, LIST_TEMPLATES_DEFINITION, RETRY_INBOUND_MESSAGE_DEFINITION, SEND_EMAIL_DEFINITION, SEND_EMAIL_WITH_TEMPLATE_DEFINITION, UPDATE_TEMPLATE_DEFINITION
from ..models import ActivateBounceInput, Bounce, BouncePage, CreateSuppressionInput, CreateTemplateInput, DeleteSuppressionInput, DeleteTemplateInput, DeletedTemplate, GetBounceInput, GetInboundMessageDetailsInput, GetMessageDetailsInput, GetTemplateInput, InboundMessage, InboundMessageAction, InboundMessageActionInput, InboundMessagePage, ListBouncesInput, ListInboundMessagesInput, ListOutboundMessagesInput, ListSuppressionsInput, ListTemplatesInput, MessageDetails, MessagePage, SendEmailInput, SendEmailWithTemplateInput, SentEmail, SuppressionAction, SuppressionPage, Template, TemplatePage, UpdateTemplateInput

class Connection:

    __slots__ = ('_list_outbound_messages', '_get_message_details', '_send_email', '_list_templates', '_get_template', '_create_template', '_update_template', '_delete_template', '_list_bounces', '_get_bounce', '_activate_bounce', '_list_suppressions', '_create_suppression', '_delete_suppression', '_send_email_with_template', '_list_inbound_messages', '_get_inbound_message_details', '_bypass_inbound_message', '_retry_inbound_message', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_outbound_messages: Query[ListOutboundMessagesInput, MessagePage],
        get_message_details: Query[GetMessageDetailsInput, MessageDetails],
        send_email: Mutation[SendEmailInput, SentEmail],
        list_templates: Query[ListTemplatesInput, TemplatePage],
        get_template: Query[GetTemplateInput, Template],
        create_template: Mutation[CreateTemplateInput, Template],
        update_template: Mutation[UpdateTemplateInput, Template],
        delete_template: Mutation[DeleteTemplateInput, DeletedTemplate],
        list_bounces: Query[ListBouncesInput, BouncePage],
        get_bounce: Query[GetBounceInput, Bounce],
        activate_bounce: Mutation[ActivateBounceInput, Bounce],
        list_suppressions: Query[ListSuppressionsInput, SuppressionPage],
        create_suppression: Mutation[CreateSuppressionInput, SuppressionAction],
        delete_suppression: Mutation[DeleteSuppressionInput, SuppressionAction],
        send_email_with_template: Mutation[SendEmailWithTemplateInput, SentEmail],
        list_inbound_messages: Query[ListInboundMessagesInput, InboundMessagePage],
        get_inbound_message_details: Query[GetInboundMessageDetailsInput, InboundMessage],
        bypass_inbound_message: Mutation[InboundMessageActionInput, InboundMessageAction],
        retry_inbound_message: Mutation[InboundMessageActionInput, InboundMessageAction],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_outbound_messages is None or get_message_details is None or send_email is None or list_templates is None or get_template is None or create_template is None or update_template is None or delete_template is None or list_bounces is None or get_bounce is None or activate_bounce is None or list_suppressions is None or create_suppression is None or delete_suppression is None or send_email_with_template is None or list_inbound_messages is None or get_inbound_message_details is None or bypass_inbound_message is None or retry_inbound_message is None:
            raise ValueError("Postmark connection provider and operations are required")
        if list_outbound_messages.definition().operation != LIST_OUTBOUND_MESSAGES_DEFINITION.operation:
            raise ValueError("Postmark connection operation identity differs")
        if get_message_details.definition().operation != GET_MESSAGE_DETAILS_DEFINITION.operation:
            raise ValueError("Postmark connection operation identity differs")
        if send_email.definition().operation != SEND_EMAIL_DEFINITION.operation:
            raise ValueError("Postmark connection operation identity differs")
        if list_templates.definition().operation != LIST_TEMPLATES_DEFINITION.operation:
            raise ValueError("Postmark connection operation identity differs")
        if get_template.definition().operation != GET_TEMPLATE_DEFINITION.operation:
            raise ValueError("Postmark connection operation identity differs")
        if create_template.definition().operation != CREATE_TEMPLATE_DEFINITION.operation:
            raise ValueError("Postmark connection operation identity differs")
        if update_template.definition().operation != UPDATE_TEMPLATE_DEFINITION.operation:
            raise ValueError("Postmark connection operation identity differs")
        if delete_template.definition().operation != DELETE_TEMPLATE_DEFINITION.operation:
            raise ValueError("Postmark connection operation identity differs")
        if list_bounces.definition().operation != LIST_BOUNCES_DEFINITION.operation:
            raise ValueError("Postmark connection operation identity differs")
        if get_bounce.definition().operation != GET_BOUNCE_DEFINITION.operation:
            raise ValueError("Postmark connection operation identity differs")
        if activate_bounce.definition().operation != ACTIVATE_BOUNCE_DEFINITION.operation:
            raise ValueError("Postmark connection operation identity differs")
        if list_suppressions.definition().operation != LIST_SUPPRESSIONS_DEFINITION.operation:
            raise ValueError("Postmark connection operation identity differs")
        if create_suppression.definition().operation != CREATE_SUPPRESSION_DEFINITION.operation:
            raise ValueError("Postmark connection operation identity differs")
        if delete_suppression.definition().operation != DELETE_SUPPRESSION_DEFINITION.operation:
            raise ValueError("Postmark connection operation identity differs")
        if send_email_with_template.definition().operation != SEND_EMAIL_WITH_TEMPLATE_DEFINITION.operation:
            raise ValueError("Postmark connection operation identity differs")
        if list_inbound_messages.definition().operation != LIST_INBOUND_MESSAGES_DEFINITION.operation:
            raise ValueError("Postmark connection operation identity differs")
        if get_inbound_message_details.definition().operation != GET_INBOUND_MESSAGE_DETAILS_DEFINITION.operation:
            raise ValueError("Postmark connection operation identity differs")
        if bypass_inbound_message.definition().operation != BYPASS_INBOUND_MESSAGE_DEFINITION.operation:
            raise ValueError("Postmark connection operation identity differs")
        if retry_inbound_message.definition().operation != RETRY_INBOUND_MESSAGE_DEFINITION.operation:
            raise ValueError("Postmark connection operation identity differs")
        self.reference = reference
        self._list_outbound_messages = list_outbound_messages
        self._get_message_details = get_message_details
        self._send_email = send_email
        self._list_templates = list_templates
        self._get_template = get_template
        self._create_template = create_template
        self._update_template = update_template
        self._delete_template = delete_template
        self._list_bounces = list_bounces
        self._get_bounce = get_bounce
        self._activate_bounce = activate_bounce
        self._list_suppressions = list_suppressions
        self._create_suppression = create_suppression
        self._delete_suppression = delete_suppression
        self._send_email_with_template = send_email_with_template
        self._list_inbound_messages = list_inbound_messages
        self._get_inbound_message_details = get_inbound_message_details
        self._bypass_inbound_message = bypass_inbound_message
        self._retry_inbound_message = retry_inbound_message
        self._client = client

    def list_outbound_messages(self) -> Query[ListOutboundMessagesInput, MessagePage]:
        return self._list_outbound_messages

    def get_message_details(self) -> Query[GetMessageDetailsInput, MessageDetails]:
        return self._get_message_details

    def send_email(self) -> Mutation[SendEmailInput, SentEmail]:
        return self._send_email

    def list_templates(self) -> Query[ListTemplatesInput, TemplatePage]:
        return self._list_templates

    def get_template(self) -> Query[GetTemplateInput, Template]:
        return self._get_template

    def create_template(self) -> Mutation[CreateTemplateInput, Template]:
        return self._create_template

    def update_template(self) -> Mutation[UpdateTemplateInput, Template]:
        return self._update_template

    def delete_template(self) -> Mutation[DeleteTemplateInput, DeletedTemplate]:
        return self._delete_template

    def list_bounces(self) -> Query[ListBouncesInput, BouncePage]:
        return self._list_bounces

    def get_bounce(self) -> Query[GetBounceInput, Bounce]:
        return self._get_bounce

    def activate_bounce(self) -> Mutation[ActivateBounceInput, Bounce]:
        return self._activate_bounce

    def list_suppressions(self) -> Query[ListSuppressionsInput, SuppressionPage]:
        return self._list_suppressions

    def create_suppression(self) -> Mutation[CreateSuppressionInput, SuppressionAction]:
        return self._create_suppression

    def delete_suppression(self) -> Mutation[DeleteSuppressionInput, SuppressionAction]:
        return self._delete_suppression

    def send_email_with_template(self) -> Mutation[SendEmailWithTemplateInput, SentEmail]:
        return self._send_email_with_template

    def list_inbound_messages(self) -> Query[ListInboundMessagesInput, InboundMessagePage]:
        return self._list_inbound_messages

    def get_inbound_message_details(self) -> Query[GetInboundMessageDetailsInput, InboundMessage]:
        return self._get_inbound_message_details

    def bypass_inbound_message(self) -> Mutation[InboundMessageActionInput, InboundMessageAction]:
        return self._bypass_inbound_message

    def retry_inbound_message(self) -> Mutation[InboundMessageActionInput, InboundMessageAction]:
        return self._retry_inbound_message

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "postmark.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Postmark connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.postmark.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Postmark client is required")
    return Connection(reference, client.list_outbound_messages(), client.get_message_details(), client.send_email(), client.list_templates(), client.get_template(), client.create_template(), client.update_template(), client.delete_template(), client.list_bounces(), client.get_bounce(), client.activate_bounce(), client.list_suppressions(), client.create_suppression(), client.delete_suppression(), client.send_email_with_template(), client.list_inbound_messages(), client.get_inbound_message_details(), client.bypass_inbound_message(), client.retry_inbound_message(), client)

setattr(new_connection, '__module__', 'dex_connectors.postmark.connection')


def new_connection_with_operations(
    list_outbound_messages: Query[ListOutboundMessagesInput, MessagePage],
    get_message_details: Query[GetMessageDetailsInput, MessageDetails],
    send_email: Mutation[SendEmailInput, SentEmail],
    list_templates: Query[ListTemplatesInput, TemplatePage],
    get_template: Query[GetTemplateInput, Template],
    create_template: Mutation[CreateTemplateInput, Template],
    update_template: Mutation[UpdateTemplateInput, Template],
    delete_template: Mutation[DeleteTemplateInput, DeletedTemplate],
    list_bounces: Query[ListBouncesInput, BouncePage],
    get_bounce: Query[GetBounceInput, Bounce],
    activate_bounce: Mutation[ActivateBounceInput, Bounce],
    list_suppressions: Query[ListSuppressionsInput, SuppressionPage],
    create_suppression: Mutation[CreateSuppressionInput, SuppressionAction],
    delete_suppression: Mutation[DeleteSuppressionInput, SuppressionAction],
    send_email_with_template: Mutation[SendEmailWithTemplateInput, SentEmail],
    list_inbound_messages: Query[ListInboundMessagesInput, InboundMessagePage],
    get_inbound_message_details: Query[GetInboundMessageDetailsInput, InboundMessage],
    bypass_inbound_message: Mutation[InboundMessageActionInput, InboundMessageAction],
    retry_inbound_message: Mutation[InboundMessageActionInput, InboundMessageAction],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_outbound_messages, get_message_details, send_email, list_templates, get_template, create_template, update_template, delete_template, list_bounces, get_bounce, activate_bounce, list_suppressions, create_suppression, delete_suppression, send_email_with_template, list_inbound_messages, get_inbound_message_details, bypass_inbound_message, retry_inbound_message)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.postmark.connection')


class CredentialMaterialError(ValueError):
    "Stored Postmark credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Postmark stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Postmark stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Postmark credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Postmark credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Postmark connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Postmark project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Postmark project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.postmark.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Postmark configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Postmark configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Postmark configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Postmark configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
