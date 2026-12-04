# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_INTERVIEW_DEFINITION, CREATE_NOTE_DEFINITION, CREATE_OPPORTUNITY_DEFINITION, CREATE_POSTING_DEFINITION, CREATE_USER_DEFINITION, DEACTIVATE_USER_DEFINITION, DELETE_INTERVIEW_DEFINITION, DELETE_NOTE_DEFINITION, GET_INTERVIEW_DEFINITION, GET_NOTE_DEFINITION, GET_OPPORTUNITY_DEFINITION, GET_POSTING_DEFINITION, GET_USER_DEFINITION, LIST_INTERVIEWS_DEFINITION, LIST_NOTES_DEFINITION, LIST_OPPORTUNITIES_DEFINITION, LIST_POSTINGS_DEFINITION, LIST_USERS_DEFINITION, REACTIVATE_USER_DEFINITION, SET_OPPORTUNITY_ARCHIVE_STATE_DEFINITION, UPDATE_INTERVIEW_DEFINITION, UPDATE_NOTE_DEFINITION, UPDATE_OPPORTUNITY_STAGE_DEFINITION, UPDATE_POSTING_DEFINITION, UPDATE_USER_DEFINITION
from ..models import CreateInterviewInput, CreateNoteInput, CreateOpportunityInput, CreatePostingInput, CreateUserInput, CreatedOpportunity, DeleteInterviewInput, DeleteNoteInput, GetInterviewInput, GetNoteInput, GetOpportunityInput, GetPostingInput, GetUserInput, InterviewIdentity, InterviewSummary, InterviewsPage, ListInterviewsInput, ListNotesInput, ListOpportunitiesInput, ListPostingsInput, ListUsersInput, NoteIdentity, NoteSummary, NotesPage, OpportunitiesPage, OpportunityArchiveState, OpportunityStage, Posting, PostingsPage, SetOpportunityArchiveStateInput, SetUserActivationInput, UpdateInterviewInput, UpdateNoteInput, UpdateOpportunityStageInput, UpdatePostingInput, UpdateUserInput, UserSummary, UsersPage

class Connection:

    __slots__ = ('_list_opportunities', '_get_opportunity', '_update_opportunity_stage', '_set_opportunity_archive_state', '_create_opportunity', '_get_posting', '_list_postings', '_create_posting', '_update_posting', '_get_note', '_list_notes', '_create_note', '_update_note', '_delete_note', '_get_interview', '_list_interviews', '_create_interview', '_update_interview', '_delete_interview', '_get_user', '_list_users', '_create_user', '_update_user', '_deactivate_user', '_reactivate_user', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_opportunities: Query[ListOpportunitiesInput, OpportunitiesPage],
        get_opportunity: Query[GetOpportunityInput, OpportunityStage],
        update_opportunity_stage: Mutation[UpdateOpportunityStageInput, OpportunityStage],
        set_opportunity_archive_state: Mutation[SetOpportunityArchiveStateInput, OpportunityArchiveState],
        create_opportunity: Mutation[CreateOpportunityInput, CreatedOpportunity],
        get_posting: Query[GetPostingInput, Posting],
        list_postings: Query[ListPostingsInput, PostingsPage],
        create_posting: Mutation[CreatePostingInput, Posting],
        update_posting: Mutation[UpdatePostingInput, Posting],
        get_note: Query[GetNoteInput, NoteSummary],
        list_notes: Query[ListNotesInput, NotesPage],
        create_note: Mutation[CreateNoteInput, NoteIdentity],
        update_note: Mutation[UpdateNoteInput, NoteIdentity],
        delete_note: Mutation[DeleteNoteInput, NoteIdentity],
        get_interview: Query[GetInterviewInput, InterviewSummary],
        list_interviews: Query[ListInterviewsInput, InterviewsPage],
        create_interview: Mutation[CreateInterviewInput, InterviewSummary],
        update_interview: Mutation[UpdateInterviewInput, InterviewSummary],
        delete_interview: Mutation[DeleteInterviewInput, InterviewIdentity],
        get_user: Query[GetUserInput, UserSummary],
        list_users: Query[ListUsersInput, UsersPage],
        create_user: Mutation[CreateUserInput, UserSummary],
        update_user: Mutation[UpdateUserInput, UserSummary],
        deactivate_user: Mutation[SetUserActivationInput, UserSummary],
        reactivate_user: Mutation[SetUserActivationInput, UserSummary],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_opportunities is None or get_opportunity is None or update_opportunity_stage is None or set_opportunity_archive_state is None or create_opportunity is None or get_posting is None or list_postings is None or create_posting is None or update_posting is None or get_note is None or list_notes is None or create_note is None or update_note is None or delete_note is None or get_interview is None or list_interviews is None or create_interview is None or update_interview is None or delete_interview is None or get_user is None or list_users is None or create_user is None or update_user is None or deactivate_user is None or reactivate_user is None:
            raise ValueError("Lever connection provider and operations are required")
        if list_opportunities.definition().operation != LIST_OPPORTUNITIES_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if get_opportunity.definition().operation != GET_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if update_opportunity_stage.definition().operation != UPDATE_OPPORTUNITY_STAGE_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if set_opportunity_archive_state.definition().operation != SET_OPPORTUNITY_ARCHIVE_STATE_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if create_opportunity.definition().operation != CREATE_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if get_posting.definition().operation != GET_POSTING_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if list_postings.definition().operation != LIST_POSTINGS_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if create_posting.definition().operation != CREATE_POSTING_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if update_posting.definition().operation != UPDATE_POSTING_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if get_note.definition().operation != GET_NOTE_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if list_notes.definition().operation != LIST_NOTES_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if create_note.definition().operation != CREATE_NOTE_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if update_note.definition().operation != UPDATE_NOTE_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if delete_note.definition().operation != DELETE_NOTE_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if get_interview.definition().operation != GET_INTERVIEW_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if list_interviews.definition().operation != LIST_INTERVIEWS_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if create_interview.definition().operation != CREATE_INTERVIEW_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if update_interview.definition().operation != UPDATE_INTERVIEW_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if delete_interview.definition().operation != DELETE_INTERVIEW_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if get_user.definition().operation != GET_USER_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if list_users.definition().operation != LIST_USERS_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if create_user.definition().operation != CREATE_USER_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if update_user.definition().operation != UPDATE_USER_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if deactivate_user.definition().operation != DEACTIVATE_USER_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        if reactivate_user.definition().operation != REACTIVATE_USER_DEFINITION.operation:
            raise ValueError("Lever connection operation identity differs")
        self.reference = reference
        self._list_opportunities = list_opportunities
        self._get_opportunity = get_opportunity
        self._update_opportunity_stage = update_opportunity_stage
        self._set_opportunity_archive_state = set_opportunity_archive_state
        self._create_opportunity = create_opportunity
        self._get_posting = get_posting
        self._list_postings = list_postings
        self._create_posting = create_posting
        self._update_posting = update_posting
        self._get_note = get_note
        self._list_notes = list_notes
        self._create_note = create_note
        self._update_note = update_note
        self._delete_note = delete_note
        self._get_interview = get_interview
        self._list_interviews = list_interviews
        self._create_interview = create_interview
        self._update_interview = update_interview
        self._delete_interview = delete_interview
        self._get_user = get_user
        self._list_users = list_users
        self._create_user = create_user
        self._update_user = update_user
        self._deactivate_user = deactivate_user
        self._reactivate_user = reactivate_user
        self._client = client

    def list_opportunities(self) -> Query[ListOpportunitiesInput, OpportunitiesPage]:
        return self._list_opportunities

    def get_opportunity(self) -> Query[GetOpportunityInput, OpportunityStage]:
        return self._get_opportunity

    def update_opportunity_stage(self) -> Mutation[UpdateOpportunityStageInput, OpportunityStage]:
        return self._update_opportunity_stage

    def set_opportunity_archive_state(self) -> Mutation[SetOpportunityArchiveStateInput, OpportunityArchiveState]:
        return self._set_opportunity_archive_state

    def create_opportunity(self) -> Mutation[CreateOpportunityInput, CreatedOpportunity]:
        return self._create_opportunity

    def get_posting(self) -> Query[GetPostingInput, Posting]:
        return self._get_posting

    def list_postings(self) -> Query[ListPostingsInput, PostingsPage]:
        return self._list_postings

    def create_posting(self) -> Mutation[CreatePostingInput, Posting]:
        return self._create_posting

    def update_posting(self) -> Mutation[UpdatePostingInput, Posting]:
        return self._update_posting

    def get_note(self) -> Query[GetNoteInput, NoteSummary]:
        return self._get_note

    def list_notes(self) -> Query[ListNotesInput, NotesPage]:
        return self._list_notes

    def create_note(self) -> Mutation[CreateNoteInput, NoteIdentity]:
        return self._create_note

    def update_note(self) -> Mutation[UpdateNoteInput, NoteIdentity]:
        return self._update_note

    def delete_note(self) -> Mutation[DeleteNoteInput, NoteIdentity]:
        return self._delete_note

    def get_interview(self) -> Query[GetInterviewInput, InterviewSummary]:
        return self._get_interview

    def list_interviews(self) -> Query[ListInterviewsInput, InterviewsPage]:
        return self._list_interviews

    def create_interview(self) -> Mutation[CreateInterviewInput, InterviewSummary]:
        return self._create_interview

    def update_interview(self) -> Mutation[UpdateInterviewInput, InterviewSummary]:
        return self._update_interview

    def delete_interview(self) -> Mutation[DeleteInterviewInput, InterviewIdentity]:
        return self._delete_interview

    def get_user(self) -> Query[GetUserInput, UserSummary]:
        return self._get_user

    def list_users(self) -> Query[ListUsersInput, UsersPage]:
        return self._list_users

    def create_user(self) -> Mutation[CreateUserInput, UserSummary]:
        return self._create_user

    def update_user(self) -> Mutation[UpdateUserInput, UserSummary]:
        return self._update_user

    def deactivate_user(self) -> Mutation[SetUserActivationInput, UserSummary]:
        return self._deactivate_user

    def reactivate_user(self) -> Mutation[SetUserActivationInput, UserSummary]:
        return self._reactivate_user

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
    return Connection(reference, client.list_opportunities(), client.get_opportunity(), client.update_opportunity_stage(), client.set_opportunity_archive_state(), client.create_opportunity(), client.get_posting(), client.list_postings(), client.create_posting(), client.update_posting(), client.get_note(), client.list_notes(), client.create_note(), client.update_note(), client.delete_note(), client.get_interview(), client.list_interviews(), client.create_interview(), client.update_interview(), client.delete_interview(), client.get_user(), client.list_users(), client.create_user(), client.update_user(), client.deactivate_user(), client.reactivate_user(), client)

setattr(new_connection, '__module__', 'dex_connectors.lever.connection')


def new_connection_with_operations(
    list_opportunities: Query[ListOpportunitiesInput, OpportunitiesPage],
    get_opportunity: Query[GetOpportunityInput, OpportunityStage],
    update_opportunity_stage: Mutation[UpdateOpportunityStageInput, OpportunityStage],
    set_opportunity_archive_state: Mutation[SetOpportunityArchiveStateInput, OpportunityArchiveState],
    create_opportunity: Mutation[CreateOpportunityInput, CreatedOpportunity],
    get_posting: Query[GetPostingInput, Posting],
    list_postings: Query[ListPostingsInput, PostingsPage],
    create_posting: Mutation[CreatePostingInput, Posting],
    update_posting: Mutation[UpdatePostingInput, Posting],
    get_note: Query[GetNoteInput, NoteSummary],
    list_notes: Query[ListNotesInput, NotesPage],
    create_note: Mutation[CreateNoteInput, NoteIdentity],
    update_note: Mutation[UpdateNoteInput, NoteIdentity],
    delete_note: Mutation[DeleteNoteInput, NoteIdentity],
    get_interview: Query[GetInterviewInput, InterviewSummary],
    list_interviews: Query[ListInterviewsInput, InterviewsPage],
    create_interview: Mutation[CreateInterviewInput, InterviewSummary],
    update_interview: Mutation[UpdateInterviewInput, InterviewSummary],
    delete_interview: Mutation[DeleteInterviewInput, InterviewIdentity],
    get_user: Query[GetUserInput, UserSummary],
    list_users: Query[ListUsersInput, UsersPage],
    create_user: Mutation[CreateUserInput, UserSummary],
    update_user: Mutation[UpdateUserInput, UserSummary],
    deactivate_user: Mutation[SetUserActivationInput, UserSummary],
    reactivate_user: Mutation[SetUserActivationInput, UserSummary],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_opportunities, get_opportunity, update_opportunity_stage, set_opportunity_archive_state, create_opportunity, get_posting, list_postings, create_posting, update_posting, get_note, list_notes, create_note, update_note, delete_note, get_interview, list_interviews, create_interview, update_interview, delete_interview, get_user, list_users, create_user, update_user, deactivate_user, reactivate_user)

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
