# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_INTERVIEW_DEFINITION, GET_NOTE_DEFINITION, GET_OPPORTUNITY_DEFINITION, GET_POSTING_DEFINITION, GET_USER_DEFINITION, LIST_INTERVIEWS_DEFINITION, LIST_NOTES_DEFINITION, LIST_OPPORTUNITIES_DEFINITION, LIST_POSTINGS_DEFINITION, LIST_USERS_DEFINITION
from ..models import GetInterviewInput, GetNoteInput, GetOpportunityInput, GetPostingInput, GetUserInput, InterviewSummary, InterviewsPage, ListInterviewsInput, ListNotesInput, ListOpportunitiesInput, ListPostingsInput, ListUsersInput, NoteSummary, NotesPage, OpportunitiesPage, OpportunityStage, Posting, PostingsPage, UserSummary, UsersPage

class Connection:

    __slots__ = ('_list_opportunities', '_get_opportunity', '_get_posting', '_list_postings', '_get_note', '_list_notes', '_get_interview', '_list_interviews', '_get_user', '_list_users', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_opportunities: Query[ListOpportunitiesInput, OpportunitiesPage],
        get_opportunity: Query[GetOpportunityInput, OpportunityStage],
        get_posting: Query[GetPostingInput, Posting],
        list_postings: Query[ListPostingsInput, PostingsPage],
        get_note: Query[GetNoteInput, NoteSummary],
        list_notes: Query[ListNotesInput, NotesPage],
        get_interview: Query[GetInterviewInput, InterviewSummary],
        list_interviews: Query[ListInterviewsInput, InterviewsPage],
        get_user: Query[GetUserInput, UserSummary],
        list_users: Query[ListUsersInput, UsersPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_opportunities is None or get_opportunity is None or get_posting is None or list_postings is None or get_note is None or list_notes is None or get_interview is None or list_interviews is None or get_user is None or list_users is None:
            raise ValueError("Lever connection provider and operations are required")
        if list_opportunities.definition().operation != LIST_OPPORTUNITIES_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if get_opportunity.definition().operation != GET_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if get_posting.definition().operation != GET_POSTING_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if list_postings.definition().operation != LIST_POSTINGS_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if get_note.definition().operation != GET_NOTE_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if list_notes.definition().operation != LIST_NOTES_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if get_interview.definition().operation != GET_INTERVIEW_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if list_interviews.definition().operation != LIST_INTERVIEWS_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if get_user.definition().operation != GET_USER_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if list_users.definition().operation != LIST_USERS_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        self.reference = reference
        self._list_opportunities = list_opportunities
        self._get_opportunity = get_opportunity
        self._get_posting = get_posting
        self._list_postings = list_postings
        self._get_note = get_note
        self._list_notes = list_notes
        self._get_interview = get_interview
        self._list_interviews = list_interviews
        self._get_user = get_user
        self._list_users = list_users
        self._client = client

    def list_opportunities(self) -> Query[ListOpportunitiesInput, OpportunitiesPage]:
        return self._list_opportunities

    def get_opportunity(self) -> Query[GetOpportunityInput, OpportunityStage]:
        return self._get_opportunity

    def get_posting(self) -> Query[GetPostingInput, Posting]:
        return self._get_posting

    def list_postings(self) -> Query[ListPostingsInput, PostingsPage]:
        return self._list_postings

    def get_note(self) -> Query[GetNoteInput, NoteSummary]:
        return self._get_note

    def list_notes(self) -> Query[ListNotesInput, NotesPage]:
        return self._list_notes

    def get_interview(self) -> Query[GetInterviewInput, InterviewSummary]:
        return self._get_interview

    def list_interviews(self) -> Query[ListInterviewsInput, InterviewsPage]:
        return self._list_interviews

    def get_user(self) -> Query[GetUserInput, UserSummary]:
        return self._get_user

    def list_users(self) -> Query[ListUsersInput, UsersPage]:
        return self._list_users

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "lever.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Lever connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.lever.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Lever client is required")
    return Connection(reference, client.list_opportunities(), client.get_opportunity(), client.get_posting(), client.list_postings(), client.get_note(), client.list_notes(), client.get_interview(), client.list_interviews(), client.get_user(), client.list_users(), client)

setattr(new_connection, '__module__', 'dex_connectors.lever.connection')


def new_connection_with_operations(
    list_opportunities: Query[ListOpportunitiesInput, OpportunitiesPage],
    get_opportunity: Query[GetOpportunityInput, OpportunityStage],
    get_posting: Query[GetPostingInput, Posting],
    list_postings: Query[ListPostingsInput, PostingsPage],
    get_note: Query[GetNoteInput, NoteSummary],
    list_notes: Query[ListNotesInput, NotesPage],
    get_interview: Query[GetInterviewInput, InterviewSummary],
    list_interviews: Query[ListInterviewsInput, InterviewsPage],
    get_user: Query[GetUserInput, UserSummary],
    list_users: Query[ListUsersInput, UsersPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_opportunities, get_opportunity, get_posting, list_postings, get_note, list_notes, get_interview, list_interviews, get_user, list_users)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.lever.connection')


class CredentialMaterialError(ValueError):
    "Stored Lever credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Lever stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Lever stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Lever credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Lever credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Lever connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Lever project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Lever project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.lever.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Lever configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Lever configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Lever configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Lever configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
