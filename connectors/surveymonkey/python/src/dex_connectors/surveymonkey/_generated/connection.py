# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_COLLECTOR_DEFINITION, CREATE_SURVEY_DEFINITION, DELETE_COLLECTOR_DEFINITION, DELETE_RESPONSE_DEFINITION, DELETE_SURVEY_DEFINITION, GET_COLLECTOR_DEFINITION, GET_RESPONSE_DEFINITION, GET_SURVEY_DEFINITION, LIST_COLLECTORS_DEFINITION, LIST_RESPONSES_DEFINITION, LIST_SURVEYS_DEFINITION, UPDATE_COLLECTOR_DEFINITION, UPDATE_SURVEY_DEFINITION
from ..models import CollectorMetadata, CollectorsPage, CreateCollectorInput, CreateSurveyInput, DeleteCollectorInput, DeleteCollectorOutput, DeleteResponseInput, DeleteResponseOutput, DeleteSurveyInput, DeleteSurveyOutput, GetCollectorInput, GetResponseInput, GetSurveyInput, ListCollectorsInput, ListResponsesInput, ListSurveysInput, ResponseIDsPage, ResponseMetadata, SurveyMetadata, SurveysPage, UpdateCollectorInput, UpdateSurveyInput

class Connection:

    __slots__ = ('_list_surveys', '_get_response', '_get_survey', '_create_survey', '_update_survey', '_delete_survey', '_list_collectors', '_get_collector', '_create_collector', '_update_collector', '_delete_collector', '_list_responses', '_delete_response', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_surveys: Query[ListSurveysInput, SurveysPage],
        get_response: Query[GetResponseInput, ResponseMetadata],
        get_survey: Query[GetSurveyInput, SurveyMetadata],
        create_survey: Mutation[CreateSurveyInput, SurveyMetadata],
        update_survey: Mutation[UpdateSurveyInput, SurveyMetadata],
        delete_survey: Mutation[DeleteSurveyInput, DeleteSurveyOutput],
        list_collectors: Query[ListCollectorsInput, CollectorsPage],
        get_collector: Query[GetCollectorInput, CollectorMetadata],
        create_collector: Mutation[CreateCollectorInput, CollectorMetadata],
        update_collector: Mutation[UpdateCollectorInput, CollectorMetadata],
        delete_collector: Mutation[DeleteCollectorInput, DeleteCollectorOutput],
        list_responses: Query[ListResponsesInput, ResponseIDsPage],
        delete_response: Mutation[DeleteResponseInput, DeleteResponseOutput],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_surveys is None or get_response is None or get_survey is None or create_survey is None or update_survey is None or delete_survey is None or list_collectors is None or get_collector is None or create_collector is None or update_collector is None or delete_collector is None or list_responses is None or delete_response is None:
            raise ValueError("SurveyMonkey connection provider and operations are required")
        if list_surveys.definition().operation != LIST_SURVEYS_DEFINITION.operation:
            raise ValueError("SurveyMonkey connection operation identity differs")
        if get_response.definition().operation != GET_RESPONSE_DEFINITION.operation:
            raise ValueError("SurveyMonkey connection operation identity differs")
        if get_survey.definition().operation != GET_SURVEY_DEFINITION.operation:
            raise ValueError("SurveyMonkey connection operation identity differs")
        if create_survey.definition().operation != CREATE_SURVEY_DEFINITION.operation:
            raise ValueError("SurveyMonkey connection operation identity differs")
        if update_survey.definition().operation != UPDATE_SURVEY_DEFINITION.operation:
            raise ValueError("SurveyMonkey connection operation identity differs")
        if delete_survey.definition().operation != DELETE_SURVEY_DEFINITION.operation:
            raise ValueError("SurveyMonkey connection operation identity differs")
        if list_collectors.definition().operation != LIST_COLLECTORS_DEFINITION.operation:
            raise ValueError("SurveyMonkey connection operation identity differs")
        if get_collector.definition().operation != GET_COLLECTOR_DEFINITION.operation:
            raise ValueError("SurveyMonkey connection operation identity differs")
        if create_collector.definition().operation != CREATE_COLLECTOR_DEFINITION.operation:
            raise ValueError("SurveyMonkey connection operation identity differs")
        if update_collector.definition().operation != UPDATE_COLLECTOR_DEFINITION.operation:
            raise ValueError("SurveyMonkey connection operation identity differs")
        if delete_collector.definition().operation != DELETE_COLLECTOR_DEFINITION.operation:
            raise ValueError("SurveyMonkey connection operation identity differs")
        if list_responses.definition().operation != LIST_RESPONSES_DEFINITION.operation:
            raise ValueError("SurveyMonkey connection operation identity differs")
        if delete_response.definition().operation != DELETE_RESPONSE_DEFINITION.operation:
            raise ValueError("SurveyMonkey connection operation identity differs")
        self.reference = reference
        self._list_surveys = list_surveys
        self._get_response = get_response
        self._get_survey = get_survey
        self._create_survey = create_survey
        self._update_survey = update_survey
        self._delete_survey = delete_survey
        self._list_collectors = list_collectors
        self._get_collector = get_collector
        self._create_collector = create_collector
        self._update_collector = update_collector
        self._delete_collector = delete_collector
        self._list_responses = list_responses
        self._delete_response = delete_response
        self._client = client

    def list_surveys(self) -> Query[ListSurveysInput, SurveysPage]:
        return self._list_surveys

    def get_response(self) -> Query[GetResponseInput, ResponseMetadata]:
        return self._get_response

    def get_survey(self) -> Query[GetSurveyInput, SurveyMetadata]:
        return self._get_survey

    def create_survey(self) -> Mutation[CreateSurveyInput, SurveyMetadata]:
        return self._create_survey

    def update_survey(self) -> Mutation[UpdateSurveyInput, SurveyMetadata]:
        return self._update_survey

    def delete_survey(self) -> Mutation[DeleteSurveyInput, DeleteSurveyOutput]:
        return self._delete_survey

    def list_collectors(self) -> Query[ListCollectorsInput, CollectorsPage]:
        return self._list_collectors

    def get_collector(self) -> Query[GetCollectorInput, CollectorMetadata]:
        return self._get_collector

    def create_collector(self) -> Mutation[CreateCollectorInput, CollectorMetadata]:
        return self._create_collector

    def update_collector(self) -> Mutation[UpdateCollectorInput, CollectorMetadata]:
        return self._update_collector

    def delete_collector(self) -> Mutation[DeleteCollectorInput, DeleteCollectorOutput]:
        return self._delete_collector

    def list_responses(self) -> Query[ListResponsesInput, ResponseIDsPage]:
        return self._list_responses

    def delete_response(self) -> Mutation[DeleteResponseInput, DeleteResponseOutput]:
        return self._delete_response

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "surveymonkey.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("SurveyMonkey connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.surveymonkey.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("SurveyMonkey client is required")
    return Connection(reference, client.list_surveys(), client.get_response(), client.get_survey(), client.create_survey(), client.update_survey(), client.delete_survey(), client.list_collectors(), client.get_collector(), client.create_collector(), client.update_collector(), client.delete_collector(), client.list_responses(), client.delete_response(), client)

setattr(new_connection, '__module__', 'dex_connectors.surveymonkey.connection')


def new_connection_with_operations(
    list_surveys: Query[ListSurveysInput, SurveysPage],
    get_response: Query[GetResponseInput, ResponseMetadata],
    get_survey: Query[GetSurveyInput, SurveyMetadata],
    create_survey: Mutation[CreateSurveyInput, SurveyMetadata],
    update_survey: Mutation[UpdateSurveyInput, SurveyMetadata],
    delete_survey: Mutation[DeleteSurveyInput, DeleteSurveyOutput],
    list_collectors: Query[ListCollectorsInput, CollectorsPage],
    get_collector: Query[GetCollectorInput, CollectorMetadata],
    create_collector: Mutation[CreateCollectorInput, CollectorMetadata],
    update_collector: Mutation[UpdateCollectorInput, CollectorMetadata],
    delete_collector: Mutation[DeleteCollectorInput, DeleteCollectorOutput],
    list_responses: Query[ListResponsesInput, ResponseIDsPage],
    delete_response: Mutation[DeleteResponseInput, DeleteResponseOutput],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_surveys, get_response, get_survey, create_survey, update_survey, delete_survey, list_collectors, get_collector, create_collector, update_collector, delete_collector, list_responses, delete_response)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.surveymonkey.connection')


class CredentialMaterialError(ValueError):
    "Stored SurveyMonkey credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("SurveyMonkey stored credential does not match the connector credential fields")
        if set(material) - set(('access_token',)):
            raise CredentialMaterialError("SurveyMonkey stored credential does not match the connector credential fields")
        access_token = material.get("access_token")
        if access_token is not None and not (isinstance(access_token, str)):
            raise CredentialMaterialError("SurveyMonkey credential access_token has an invalid type")
        if not access_token:
            raise CredentialMaterialError("SurveyMonkey credential access_token is required")
        return Credentials(SecretString(access_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("SurveyMonkey connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("SurveyMonkey project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("SurveyMonkey project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.surveymonkey.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("SurveyMonkey configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("SurveyMonkey configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("SurveyMonkey configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("SurveyMonkey configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
