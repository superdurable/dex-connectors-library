# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_CALL_DEFINITION, GET_CONTACT_DEFINITION, GET_EMAIL_DEFINITION, GET_LEAD_DEFINITION, GET_MEETING_DEFINITION, GET_NOTE_DEFINITION, GET_OPPORTUNITY_DEFINITION, GET_SMS_DEFINITION, GET_TASK_DEFINITION, LIST_CALLS_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_EMAILS_DEFINITION, LIST_LEADS_DEFINITION, LIST_MEETINGS_DEFINITION, LIST_NOTES_DEFINITION, LIST_OPPORTUNITIES_DEFINITION, LIST_SMS_DEFINITION, LIST_TASKS_DEFINITION
from ..models import CallActivity, CallPage, Contact, ContactPage, EmailActivity, EmailPage, GetCallInput, GetContactInput, GetEmailInput, GetLeadInput, GetMeetingInput, GetNoteInput, GetOpportunityInput, GetSMSInput, GetTaskInput, Lead, LeadPage, ListCallsInput, ListContactsInput, ListEmailsInput, ListLeadsInput, ListMeetingsInput, ListNotesInput, ListOpportunitiesInput, ListSMSInput, ListTasksInput, MeetingActivity, MeetingPage, Note, NotePage, Opportunity, OpportunityPage, SMSActivity, SMSPage, Task, TaskPage

class Connection:

    __slots__ = ('_list_leads', '_get_lead', '_list_contacts', '_get_contact', '_list_opportunities', '_get_opportunity', '_list_tasks', '_get_task', '_list_notes', '_get_note', '_list_calls', '_get_call', '_list_emails', '_get_email', '_list_sms', '_get_sms', '_list_meetings', '_get_meeting', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_leads: Query[ListLeadsInput, LeadPage],
        get_lead: Query[GetLeadInput, Lead],
        list_contacts: Query[ListContactsInput, ContactPage],
        get_contact: Query[GetContactInput, Contact],
        list_opportunities: Query[ListOpportunitiesInput, OpportunityPage],
        get_opportunity: Query[GetOpportunityInput, Opportunity],
        list_tasks: Query[ListTasksInput, TaskPage],
        get_task: Query[GetTaskInput, Task],
        list_notes: Query[ListNotesInput, NotePage],
        get_note: Query[GetNoteInput, Note],
        list_calls: Query[ListCallsInput, CallPage],
        get_call: Query[GetCallInput, CallActivity],
        list_emails: Query[ListEmailsInput, EmailPage],
        get_email: Query[GetEmailInput, EmailActivity],
        list_sms: Query[ListSMSInput, SMSPage],
        get_sms: Query[GetSMSInput, SMSActivity],
        list_meetings: Query[ListMeetingsInput, MeetingPage],
        get_meeting: Query[GetMeetingInput, MeetingActivity],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_leads is None or get_lead is None or list_contacts is None or get_contact is None or list_opportunities is None or get_opportunity is None or list_tasks is None or get_task is None or list_notes is None or get_note is None or list_calls is None or get_call is None or list_emails is None or get_email is None or list_sms is None or get_sms is None or list_meetings is None or get_meeting is None:
            raise ValueError("Close connection provider and operations are required")
        if list_leads.definition().operation != LIST_LEADS_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if get_lead.definition().operation != GET_LEAD_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if list_contacts.definition().operation != LIST_CONTACTS_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if get_contact.definition().operation != GET_CONTACT_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if list_opportunities.definition().operation != LIST_OPPORTUNITIES_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if get_opportunity.definition().operation != GET_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if list_tasks.definition().operation != LIST_TASKS_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if get_task.definition().operation != GET_TASK_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if list_notes.definition().operation != LIST_NOTES_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if get_note.definition().operation != GET_NOTE_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if list_calls.definition().operation != LIST_CALLS_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if get_call.definition().operation != GET_CALL_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if list_emails.definition().operation != LIST_EMAILS_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if get_email.definition().operation != GET_EMAIL_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if list_sms.definition().operation != LIST_SMS_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if get_sms.definition().operation != GET_SMS_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if list_meetings.definition().operation != LIST_MEETINGS_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if get_meeting.definition().operation != GET_MEETING_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        self.reference = reference
        self._list_leads = list_leads
        self._get_lead = get_lead
        self._list_contacts = list_contacts
        self._get_contact = get_contact
        self._list_opportunities = list_opportunities
        self._get_opportunity = get_opportunity
        self._list_tasks = list_tasks
        self._get_task = get_task
        self._list_notes = list_notes
        self._get_note = get_note
        self._list_calls = list_calls
        self._get_call = get_call
        self._list_emails = list_emails
        self._get_email = get_email
        self._list_sms = list_sms
        self._get_sms = get_sms
        self._list_meetings = list_meetings
        self._get_meeting = get_meeting
        self._client = client

    def list_leads(self) -> Query[ListLeadsInput, LeadPage]:
        return self._list_leads

    def get_lead(self) -> Query[GetLeadInput, Lead]:
        return self._get_lead

    def list_contacts(self) -> Query[ListContactsInput, ContactPage]:
        return self._list_contacts

    def get_contact(self) -> Query[GetContactInput, Contact]:
        return self._get_contact

    def list_opportunities(self) -> Query[ListOpportunitiesInput, OpportunityPage]:
        return self._list_opportunities

    def get_opportunity(self) -> Query[GetOpportunityInput, Opportunity]:
        return self._get_opportunity

    def list_tasks(self) -> Query[ListTasksInput, TaskPage]:
        return self._list_tasks

    def get_task(self) -> Query[GetTaskInput, Task]:
        return self._get_task

    def list_notes(self) -> Query[ListNotesInput, NotePage]:
        return self._list_notes

    def get_note(self) -> Query[GetNoteInput, Note]:
        return self._get_note

    def list_calls(self) -> Query[ListCallsInput, CallPage]:
        return self._list_calls

    def get_call(self) -> Query[GetCallInput, CallActivity]:
        return self._get_call

    def list_emails(self) -> Query[ListEmailsInput, EmailPage]:
        return self._list_emails

    def get_email(self) -> Query[GetEmailInput, EmailActivity]:
        return self._get_email

    def list_sms(self) -> Query[ListSMSInput, SMSPage]:
        return self._list_sms

    def get_sms(self) -> Query[GetSMSInput, SMSActivity]:
        return self._get_sms

    def list_meetings(self) -> Query[ListMeetingsInput, MeetingPage]:
        return self._list_meetings

    def get_meeting(self) -> Query[GetMeetingInput, MeetingActivity]:
        return self._get_meeting

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "close.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Close connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.close.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Close client is required")
    return Connection(reference, client.list_leads(), client.get_lead(), client.list_contacts(), client.get_contact(), client.list_opportunities(), client.get_opportunity(), client.list_tasks(), client.get_task(), client.list_notes(), client.get_note(), client.list_calls(), client.get_call(), client.list_emails(), client.get_email(), client.list_sms(), client.get_sms(), client.list_meetings(), client.get_meeting(), client)

setattr(new_connection, '__module__', 'dex_connectors.close.connection')


def new_connection_with_operations(
    list_leads: Query[ListLeadsInput, LeadPage],
    get_lead: Query[GetLeadInput, Lead],
    list_contacts: Query[ListContactsInput, ContactPage],
    get_contact: Query[GetContactInput, Contact],
    list_opportunities: Query[ListOpportunitiesInput, OpportunityPage],
    get_opportunity: Query[GetOpportunityInput, Opportunity],
    list_tasks: Query[ListTasksInput, TaskPage],
    get_task: Query[GetTaskInput, Task],
    list_notes: Query[ListNotesInput, NotePage],
    get_note: Query[GetNoteInput, Note],
    list_calls: Query[ListCallsInput, CallPage],
    get_call: Query[GetCallInput, CallActivity],
    list_emails: Query[ListEmailsInput, EmailPage],
    get_email: Query[GetEmailInput, EmailActivity],
    list_sms: Query[ListSMSInput, SMSPage],
    get_sms: Query[GetSMSInput, SMSActivity],
    list_meetings: Query[ListMeetingsInput, MeetingPage],
    get_meeting: Query[GetMeetingInput, MeetingActivity],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_leads, get_lead, list_contacts, get_contact, list_opportunities, get_opportunity, list_tasks, get_task, list_notes, get_note, list_calls, get_call, list_emails, get_email, list_sms, get_sms, list_meetings, get_meeting)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.close.connection')


class CredentialMaterialError(ValueError):
    "Stored Close credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Close stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Close stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Close credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Close credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Close connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Close project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Close project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.close.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Close configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Close configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Close configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Close configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
