# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION, CREATE_EMAIL_IDENTITY_DEFINITION, CREATE_EMAIL_TEMPLATE_DEFINITION, DELETE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION, DELETE_EMAIL_IDENTITY_DEFINITION, DELETE_EMAIL_TEMPLATE_DEFINITION, GET_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION, GET_EMAIL_IDENTITY_DEFINITION, GET_EMAIL_TEMPLATE_DEFINITION, LIST_CUSTOM_VERIFICATION_EMAIL_TEMPLATES_DEFINITION, LIST_EMAIL_IDENTITIES_DEFINITION, LIST_EMAIL_TEMPLATES_DEFINITION, SEND_CUSTOM_VERIFICATION_EMAIL_DEFINITION, SEND_EMAIL_DEFINITION, SEND_TEMPLATED_EMAIL_DEFINITION, UPDATE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION, UPDATE_EMAIL_TEMPLATE_DEFINITION
from ..models import CreateCustomVerificationEmailTemplateInput, CreateEmailIdentityInput, CreateEmailTemplateInput, CreatedEmailIdentity, CustomVerificationEmailTemplate, CustomVerificationEmailTemplatePage, DeleteCustomVerificationEmailTemplateInput, DeleteEmailIdentityInput, DeleteEmailTemplateInput, DeletedEmailIdentity, DeletedEmailTemplate, EmailIdentityDetails, EmailIdentityPage, EmailTemplate, EmailTemplatePage, GetCustomVerificationEmailTemplateInput, GetEmailIdentityInput, GetEmailTemplateInput, ListCustomVerificationEmailTemplatesInput, ListEmailIdentitiesInput, ListEmailTemplatesInput, SendCustomVerificationEmailInput, SendEmailInput, SendTemplatedEmailInput, SentEmail, UpdateCustomVerificationEmailTemplateInput, UpdateEmailTemplateInput

class Connection:

    __slots__ = ('_create_email_identity', '_get_email_identity', '_list_email_identities', '_delete_email_identity', '_send_email', '_create_email_template', '_get_email_template', '_list_email_templates', '_update_email_template', '_delete_email_template', '_send_templated_email', '_create_custom_verification_email_template', '_get_custom_verification_email_template', '_list_custom_verification_email_templates', '_update_custom_verification_email_template', '_delete_custom_verification_email_template', '_send_custom_verification_email', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        create_email_identity: Mutation[CreateEmailIdentityInput, CreatedEmailIdentity],
        get_email_identity: Query[GetEmailIdentityInput, EmailIdentityDetails],
        list_email_identities: Query[ListEmailIdentitiesInput, EmailIdentityPage],
        delete_email_identity: Mutation[DeleteEmailIdentityInput, DeletedEmailIdentity],
        send_email: Mutation[SendEmailInput, SentEmail],
        create_email_template: Mutation[CreateEmailTemplateInput, EmailTemplate],
        get_email_template: Query[GetEmailTemplateInput, EmailTemplate],
        list_email_templates: Query[ListEmailTemplatesInput, EmailTemplatePage],
        update_email_template: Mutation[UpdateEmailTemplateInput, EmailTemplate],
        delete_email_template: Mutation[DeleteEmailTemplateInput, DeletedEmailTemplate],
        send_templated_email: Mutation[SendTemplatedEmailInput, SentEmail],
        create_custom_verification_email_template: Mutation[CreateCustomVerificationEmailTemplateInput, CustomVerificationEmailTemplate],
        get_custom_verification_email_template: Query[GetCustomVerificationEmailTemplateInput, CustomVerificationEmailTemplate],
        list_custom_verification_email_templates: Query[ListCustomVerificationEmailTemplatesInput, CustomVerificationEmailTemplatePage],
        update_custom_verification_email_template: Mutation[UpdateCustomVerificationEmailTemplateInput, CustomVerificationEmailTemplate],
        delete_custom_verification_email_template: Mutation[DeleteCustomVerificationEmailTemplateInput, DeletedEmailTemplate],
        send_custom_verification_email: Mutation[SendCustomVerificationEmailInput, SentEmail],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or create_email_identity is None or get_email_identity is None or list_email_identities is None or delete_email_identity is None or send_email is None or create_email_template is None or get_email_template is None or list_email_templates is None or update_email_template is None or delete_email_template is None or send_templated_email is None or create_custom_verification_email_template is None or get_custom_verification_email_template is None or list_custom_verification_email_templates is None or update_custom_verification_email_template is None or delete_custom_verification_email_template is None or send_custom_verification_email is None:
            raise ValueError("Amazon SES connection provider and operations are required")
        if create_email_identity.definition().operation != CREATE_EMAIL_IDENTITY_DEFINITION.operation:
            raise ValueError("Amazon SES connection operation identity differs")
        if get_email_identity.definition().operation != GET_EMAIL_IDENTITY_DEFINITION.operation:
            raise ValueError("Amazon SES connection operation identity differs")
        if list_email_identities.definition().operation != LIST_EMAIL_IDENTITIES_DEFINITION.operation:
            raise ValueError("Amazon SES connection operation identity differs")
        if delete_email_identity.definition().operation != DELETE_EMAIL_IDENTITY_DEFINITION.operation:
            raise ValueError("Amazon SES connection operation identity differs")
        if send_email.definition().operation != SEND_EMAIL_DEFINITION.operation:
            raise ValueError("Amazon SES connection operation identity differs")
        if create_email_template.definition().operation != CREATE_EMAIL_TEMPLATE_DEFINITION.operation:
            raise ValueError("Amazon SES connection operation identity differs")
        if get_email_template.definition().operation != GET_EMAIL_TEMPLATE_DEFINITION.operation:
            raise ValueError("Amazon SES connection operation identity differs")
        if list_email_templates.definition().operation != LIST_EMAIL_TEMPLATES_DEFINITION.operation:
            raise ValueError("Amazon SES connection operation identity differs")
        if update_email_template.definition().operation != UPDATE_EMAIL_TEMPLATE_DEFINITION.operation:
            raise ValueError("Amazon SES connection operation identity differs")
        if delete_email_template.definition().operation != DELETE_EMAIL_TEMPLATE_DEFINITION.operation:
            raise ValueError("Amazon SES connection operation identity differs")
        if send_templated_email.definition().operation != SEND_TEMPLATED_EMAIL_DEFINITION.operation:
            raise ValueError("Amazon SES connection operation identity differs")
        if create_custom_verification_email_template.definition().operation != CREATE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION.operation:
            raise ValueError("Amazon SES connection operation identity differs")
        if get_custom_verification_email_template.definition().operation != GET_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION.operation:
            raise ValueError("Amazon SES connection operation identity differs")
        if list_custom_verification_email_templates.definition().operation != LIST_CUSTOM_VERIFICATION_EMAIL_TEMPLATES_DEFINITION.operation:
            raise ValueError("Amazon SES connection operation identity differs")
        if update_custom_verification_email_template.definition().operation != UPDATE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION.operation:
            raise ValueError("Amazon SES connection operation identity differs")
        if delete_custom_verification_email_template.definition().operation != DELETE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION.operation:
            raise ValueError("Amazon SES connection operation identity differs")
        if send_custom_verification_email.definition().operation != SEND_CUSTOM_VERIFICATION_EMAIL_DEFINITION.operation:
            raise ValueError("Amazon SES connection operation identity differs")
        self.reference = reference
        self._create_email_identity = create_email_identity
        self._get_email_identity = get_email_identity
        self._list_email_identities = list_email_identities
        self._delete_email_identity = delete_email_identity
        self._send_email = send_email
        self._create_email_template = create_email_template
        self._get_email_template = get_email_template
        self._list_email_templates = list_email_templates
        self._update_email_template = update_email_template
        self._delete_email_template = delete_email_template
        self._send_templated_email = send_templated_email
        self._create_custom_verification_email_template = create_custom_verification_email_template
        self._get_custom_verification_email_template = get_custom_verification_email_template
        self._list_custom_verification_email_templates = list_custom_verification_email_templates
        self._update_custom_verification_email_template = update_custom_verification_email_template
        self._delete_custom_verification_email_template = delete_custom_verification_email_template
        self._send_custom_verification_email = send_custom_verification_email
        self._client = client

    def create_email_identity(self) -> Mutation[CreateEmailIdentityInput, CreatedEmailIdentity]:
        return self._create_email_identity

    def get_email_identity(self) -> Query[GetEmailIdentityInput, EmailIdentityDetails]:
        return self._get_email_identity

    def list_email_identities(self) -> Query[ListEmailIdentitiesInput, EmailIdentityPage]:
        return self._list_email_identities

    def delete_email_identity(self) -> Mutation[DeleteEmailIdentityInput, DeletedEmailIdentity]:
        return self._delete_email_identity

    def send_email(self) -> Mutation[SendEmailInput, SentEmail]:
        return self._send_email

    def create_email_template(self) -> Mutation[CreateEmailTemplateInput, EmailTemplate]:
        return self._create_email_template

    def get_email_template(self) -> Query[GetEmailTemplateInput, EmailTemplate]:
        return self._get_email_template

    def list_email_templates(self) -> Query[ListEmailTemplatesInput, EmailTemplatePage]:
        return self._list_email_templates

    def update_email_template(self) -> Mutation[UpdateEmailTemplateInput, EmailTemplate]:
        return self._update_email_template

    def delete_email_template(self) -> Mutation[DeleteEmailTemplateInput, DeletedEmailTemplate]:
        return self._delete_email_template

    def send_templated_email(self) -> Mutation[SendTemplatedEmailInput, SentEmail]:
        return self._send_templated_email

    def create_custom_verification_email_template(self) -> Mutation[CreateCustomVerificationEmailTemplateInput, CustomVerificationEmailTemplate]:
        return self._create_custom_verification_email_template

    def get_custom_verification_email_template(self) -> Query[GetCustomVerificationEmailTemplateInput, CustomVerificationEmailTemplate]:
        return self._get_custom_verification_email_template

    def list_custom_verification_email_templates(self) -> Query[ListCustomVerificationEmailTemplatesInput, CustomVerificationEmailTemplatePage]:
        return self._list_custom_verification_email_templates

    def update_custom_verification_email_template(self) -> Mutation[UpdateCustomVerificationEmailTemplateInput, CustomVerificationEmailTemplate]:
        return self._update_custom_verification_email_template

    def delete_custom_verification_email_template(self) -> Mutation[DeleteCustomVerificationEmailTemplateInput, DeletedEmailTemplate]:
        return self._delete_custom_verification_email_template

    def send_custom_verification_email(self) -> Mutation[SendCustomVerificationEmailInput, SentEmail]:
        return self._send_custom_verification_email

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "amazon_ses.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Amazon SES connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.amazon_ses.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Amazon SES client is required")
    return Connection(reference, client.create_email_identity(), client.get_email_identity(), client.list_email_identities(), client.delete_email_identity(), client.send_email(), client.create_email_template(), client.get_email_template(), client.list_email_templates(), client.update_email_template(), client.delete_email_template(), client.send_templated_email(), client.create_custom_verification_email_template(), client.get_custom_verification_email_template(), client.list_custom_verification_email_templates(), client.update_custom_verification_email_template(), client.delete_custom_verification_email_template(), client.send_custom_verification_email(), client)

setattr(new_connection, '__module__', 'dex_connectors.amazon_ses.connection')


def new_connection_with_operations(
    create_email_identity: Mutation[CreateEmailIdentityInput, CreatedEmailIdentity],
    get_email_identity: Query[GetEmailIdentityInput, EmailIdentityDetails],
    list_email_identities: Query[ListEmailIdentitiesInput, EmailIdentityPage],
    delete_email_identity: Mutation[DeleteEmailIdentityInput, DeletedEmailIdentity],
    send_email: Mutation[SendEmailInput, SentEmail],
    create_email_template: Mutation[CreateEmailTemplateInput, EmailTemplate],
    get_email_template: Query[GetEmailTemplateInput, EmailTemplate],
    list_email_templates: Query[ListEmailTemplatesInput, EmailTemplatePage],
    update_email_template: Mutation[UpdateEmailTemplateInput, EmailTemplate],
    delete_email_template: Mutation[DeleteEmailTemplateInput, DeletedEmailTemplate],
    send_templated_email: Mutation[SendTemplatedEmailInput, SentEmail],
    create_custom_verification_email_template: Mutation[CreateCustomVerificationEmailTemplateInput, CustomVerificationEmailTemplate],
    get_custom_verification_email_template: Query[GetCustomVerificationEmailTemplateInput, CustomVerificationEmailTemplate],
    list_custom_verification_email_templates: Query[ListCustomVerificationEmailTemplatesInput, CustomVerificationEmailTemplatePage],
    update_custom_verification_email_template: Mutation[UpdateCustomVerificationEmailTemplateInput, CustomVerificationEmailTemplate],
    delete_custom_verification_email_template: Mutation[DeleteCustomVerificationEmailTemplateInput, DeletedEmailTemplate],
    send_custom_verification_email: Mutation[SendCustomVerificationEmailInput, SentEmail],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, create_email_identity, get_email_identity, list_email_identities, delete_email_identity, send_email, create_email_template, get_email_template, list_email_templates, update_email_template, delete_email_template, send_templated_email, create_custom_verification_email_template, get_custom_verification_email_template, list_custom_verification_email_templates, update_custom_verification_email_template, delete_custom_verification_email_template, send_custom_verification_email)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.amazon_ses.connection')


class CredentialMaterialError(ValueError):
    "Stored Amazon SES credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Amazon SES stored credential does not match the connector credential fields")
        if set(material) - set(('access_key_id', 'secret_access_key', 'session_token')):
            raise CredentialMaterialError("Amazon SES stored credential does not match the connector credential fields")
        access_key_id = material.get("access_key_id")
        if access_key_id is not None and not (isinstance(access_key_id, str)):
            raise CredentialMaterialError("Amazon SES credential access_key_id has an invalid type")
        secret_access_key = material.get("secret_access_key")
        if secret_access_key is not None and not (isinstance(secret_access_key, str)):
            raise CredentialMaterialError("Amazon SES credential secret_access_key has an invalid type")
        session_token = material.get("session_token")
        if session_token is not None and not (isinstance(session_token, str)):
            raise CredentialMaterialError("Amazon SES credential session_token has an invalid type")
        if not access_key_id:
            raise CredentialMaterialError("Amazon SES credential access_key_id is required")
        if not secret_access_key:
            raise CredentialMaterialError("Amazon SES credential secret_access_key is required")
        return Credentials(SecretString(access_key_id), SecretString(secret_access_key), SecretString(session_token or ''))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Amazon SES connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Amazon SES project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Amazon SES project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.amazon_ses.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"region", "endpoint", "timeout", "maxResponseBytes"}:
        raise ValueError("Amazon SES configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "region" in value and value["region"] != '':
        region = value["region"]
        if not (isinstance(region, str)):
            raise ValueError("Amazon SES configuration region has an invalid type")
        config_arguments['region'] = region
    if "endpoint" in value and value["endpoint"] != '':
        endpoint = value["endpoint"]
        if not (isinstance(endpoint, str)):
            raise ValueError("Amazon SES configuration endpoint has an invalid type")
        config_arguments['endpoint'] = endpoint
    else:
        config_arguments['endpoint'] = ''
    if "timeout" in value and value["timeout"] != '':
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Amazon SES configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value and value["maxResponseBytes"] != '':
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Amazon SES configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
