# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_FORM_DEFINITION, CREATE_SUBMISSION_DEFINITION, DELETE_FORM_DEFINITION, DELETE_SUBMISSION_DEFINITION, GET_FORM_DEFINITION, GET_SUBMISSION_DEFINITION, LIST_FORMS_DEFINITION, LIST_FORM_SUBMISSIONS_DEFINITION, UPDATE_FORM_TITLE_DEFINITION, UPDATE_SUBMISSION_DEFINITION
from ..models import CreateFormInput, CreateSubmissionInput, FormMetadata, FormsPage, GetFormInput, GetSubmissionInput, ListFormSubmissionsInput, ListFormsInput, SubmissionMetadata, SubmissionsPage, UpdateFormTitleInput, UpdateSubmissionInput, WriteResult

class Connection:

    __slots__ = ('_list_forms', '_get_submission', '_get_form', '_list_form_submissions', '_create_form', '_update_form_title', '_delete_form', '_create_submission', '_update_submission', '_delete_submission', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_forms: Query[ListFormsInput, FormsPage],
        get_submission: Query[GetSubmissionInput, SubmissionMetadata],
        get_form: Query[GetFormInput, FormMetadata],
        list_form_submissions: Query[ListFormSubmissionsInput, SubmissionsPage],
        create_form: Mutation[CreateFormInput, WriteResult],
        update_form_title: Mutation[UpdateFormTitleInput, WriteResult],
        delete_form: Mutation[GetFormInput, WriteResult],
        create_submission: Mutation[CreateSubmissionInput, WriteResult],
        update_submission: Mutation[UpdateSubmissionInput, WriteResult],
        delete_submission: Mutation[GetSubmissionInput, WriteResult],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_forms is None or get_submission is None or get_form is None or list_form_submissions is None or create_form is None or update_form_title is None or delete_form is None or create_submission is None or update_submission is None or delete_submission is None:
            raise ValueError("Jotform connection provider and operations are required")
        if list_forms.definition().operation != LIST_FORMS_DEFINITION.operation:
            raise ValueError("Jotform connection operation identity differs")
        if get_submission.definition().operation != GET_SUBMISSION_DEFINITION.operation:
            raise ValueError("Jotform connection operation identity differs")
        if get_form.definition().operation != GET_FORM_DEFINITION.operation:
            raise ValueError("Jotform connection operation identity differs")
        if list_form_submissions.definition().operation != LIST_FORM_SUBMISSIONS_DEFINITION.operation:
            raise ValueError("Jotform connection operation identity differs")
        if create_form.definition().operation != CREATE_FORM_DEFINITION.operation:
            raise ValueError("Jotform connection operation identity differs")
        if update_form_title.definition().operation != UPDATE_FORM_TITLE_DEFINITION.operation:
            raise ValueError("Jotform connection operation identity differs")
        if delete_form.definition().operation != DELETE_FORM_DEFINITION.operation:
            raise ValueError("Jotform connection operation identity differs")
        if create_submission.definition().operation != CREATE_SUBMISSION_DEFINITION.operation:
            raise ValueError("Jotform connection operation identity differs")
        if update_submission.definition().operation != UPDATE_SUBMISSION_DEFINITION.operation:
            raise ValueError("Jotform connection operation identity differs")
        if delete_submission.definition().operation != DELETE_SUBMISSION_DEFINITION.operation:
            raise ValueError("Jotform connection operation identity differs")
        self.reference = reference
        self._list_forms = list_forms
        self._get_submission = get_submission
        self._get_form = get_form
        self._list_form_submissions = list_form_submissions
        self._create_form = create_form
        self._update_form_title = update_form_title
        self._delete_form = delete_form
        self._create_submission = create_submission
        self._update_submission = update_submission
        self._delete_submission = delete_submission
        self._client = client

    def list_forms(self) -> Query[ListFormsInput, FormsPage]:
        return self._list_forms

    def get_submission(self) -> Query[GetSubmissionInput, SubmissionMetadata]:
        return self._get_submission

    def get_form(self) -> Query[GetFormInput, FormMetadata]:
        return self._get_form

    def list_form_submissions(self) -> Query[ListFormSubmissionsInput, SubmissionsPage]:
        return self._list_form_submissions

    def create_form(self) -> Mutation[CreateFormInput, WriteResult]:
        return self._create_form

    def update_form_title(self) -> Mutation[UpdateFormTitleInput, WriteResult]:
        return self._update_form_title

    def delete_form(self) -> Mutation[GetFormInput, WriteResult]:
        return self._delete_form

    def create_submission(self) -> Mutation[CreateSubmissionInput, WriteResult]:
        return self._create_submission

    def update_submission(self) -> Mutation[UpdateSubmissionInput, WriteResult]:
        return self._update_submission

    def delete_submission(self) -> Mutation[GetSubmissionInput, WriteResult]:
        return self._delete_submission

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "jotform.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Jotform connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.jotform.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Jotform client is required")
    return Connection(reference, client.list_forms(), client.get_submission(), client.get_form(), client.list_form_submissions(), client.create_form(), client.update_form_title(), client.delete_form(), client.create_submission(), client.update_submission(), client.delete_submission(), client)

setattr(new_connection, '__module__', 'dex_connectors.jotform.connection')


def new_connection_with_operations(
    list_forms: Query[ListFormsInput, FormsPage],
    get_submission: Query[GetSubmissionInput, SubmissionMetadata],
    get_form: Query[GetFormInput, FormMetadata],
    list_form_submissions: Query[ListFormSubmissionsInput, SubmissionsPage],
    create_form: Mutation[CreateFormInput, WriteResult],
    update_form_title: Mutation[UpdateFormTitleInput, WriteResult],
    delete_form: Mutation[GetFormInput, WriteResult],
    create_submission: Mutation[CreateSubmissionInput, WriteResult],
    update_submission: Mutation[UpdateSubmissionInput, WriteResult],
    delete_submission: Mutation[GetSubmissionInput, WriteResult],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_forms, get_submission, get_form, list_form_submissions, create_form, update_form_title, delete_form, create_submission, update_submission, delete_submission)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.jotform.connection')


class CredentialMaterialError(ValueError):
    "Stored Jotform credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Jotform stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Jotform stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Jotform credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Jotform credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Jotform connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Jotform project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Jotform project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.jotform.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Jotform configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Jotform configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Jotform configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Jotform configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
