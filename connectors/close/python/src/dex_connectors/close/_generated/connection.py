# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_CONTACT_DEFINITION, CREATE_EMAIL_DEFINITION, CREATE_LEAD_DEFINITION, CREATE_NOTE_DEFINITION, CREATE_OPPORTUNITY_DEFINITION, CREATE_SMS_DEFINITION, CREATE_TASK_DEFINITION, DELETE_CALL_DEFINITION, DELETE_CONTACT_DEFINITION, DELETE_EMAIL_DEFINITION, DELETE_LEAD_DEFINITION, DELETE_MEETING_DEFINITION, DELETE_NOTE_DEFINITION, DELETE_OPPORTUNITY_DEFINITION, DELETE_SMS_DEFINITION, DELETE_TASK_DEFINITION, GET_CALL_DEFINITION, GET_CONTACT_DEFINITION, GET_EMAIL_DEFINITION, GET_LEAD_DEFINITION, GET_MEETING_DEFINITION, GET_NOTE_DEFINITION, GET_OPPORTUNITY_DEFINITION, GET_SMS_DEFINITION, GET_TASK_DEFINITION, LIST_CALLS_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_EMAILS_DEFINITION, LIST_LEADS_DEFINITION, LIST_MEETINGS_DEFINITION, LIST_NOTES_DEFINITION, LIST_OPPORTUNITIES_DEFINITION, LIST_SMS_DEFINITION, LIST_TASKS_DEFINITION, LOG_CALL_DEFINITION, SEND_EMAIL_DRAFT_DEFINITION, SEND_SMS_DRAFT_DEFINITION, UPDATE_CALL_DEFINITION, UPDATE_CONTACT_DEFINITION, UPDATE_EMAIL_DRAFT_DEFINITION, UPDATE_LEAD_DEFINITION, UPDATE_MEETING_DEFINITION, UPDATE_NOTE_DEFINITION, UPDATE_OPPORTUNITY_DEFINITION, UPDATE_SMS_DRAFT_DEFINITION, UPDATE_TASK_DEFINITION
from ..models import CallActivity, CallPage, Contact, ContactPage, CreateContactInput, CreateEmailInput, CreateLeadInput, CreateNoteInput, CreateOpportunityInput, CreateSMSInput, CreateTaskInput, DeleteCallInput, DeleteContactInput, DeleteEmailInput, DeleteLeadInput, DeleteMeetingInput, DeleteNoteInput, DeleteOpportunityInput, DeleteSMSInput, DeleteTaskInput, DeletedCall, DeletedContact, DeletedEmail, DeletedLead, DeletedMeeting, DeletedNote, DeletedOpportunity, DeletedSMS, DeletedTask, EmailActivity, EmailPage, GetCallInput, GetContactInput, GetEmailInput, GetLeadInput, GetMeetingInput, GetNoteInput, GetOpportunityInput, GetSMSInput, GetTaskInput, Lead, LeadPage, ListCallsInput, ListContactsInput, ListEmailsInput, ListLeadsInput, ListMeetingsInput, ListNotesInput, ListOpportunitiesInput, ListSMSInput, ListTasksInput, LogCallInput, MeetingActivity, MeetingPage, Note, NotePage, Opportunity, OpportunityPage, SMSActivity, SMSPage, SendEmailDraftInput, SendSMSDraftInput, Task, TaskPage, UpdateCallInput, UpdateContactInput, UpdateEmailDraftInput, UpdateLeadInput, UpdateMeetingInput, UpdateNoteInput, UpdateOpportunityInput, UpdateSMSDraftInput, UpdateTaskInput

class Connection:

    __slots__ = ('_list_leads', '_get_lead', '_list_contacts', '_get_contact', '_list_opportunities', '_get_opportunity', '_list_tasks', '_get_task', '_list_notes', '_get_note', '_list_calls', '_get_call', '_list_emails', '_get_email', '_list_sms', '_get_sms', '_list_meetings', '_get_meeting', '_delete_lead', '_update_lead', '_delete_contact', '_update_contact', '_delete_opportunity', '_update_opportunity', '_delete_task', '_update_task', '_delete_note', '_update_note', '_delete_call', '_update_call', '_delete_email', '_update_email_draft', '_delete_sms', '_update_sms_draft', '_delete_meeting', '_update_meeting', '_send_email_draft', '_send_sms_draft', '_create_sms', '_create_email', '_log_call', '_create_note', '_create_task', '_create_opportunity', '_create_lead', '_create_contact', '_client', 'reference')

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
        delete_lead: Mutation[DeleteLeadInput, DeletedLead],
        update_lead: Mutation[UpdateLeadInput, Lead],
        delete_contact: Mutation[DeleteContactInput, DeletedContact],
        update_contact: Mutation[UpdateContactInput, Contact],
        delete_opportunity: Mutation[DeleteOpportunityInput, DeletedOpportunity],
        update_opportunity: Mutation[UpdateOpportunityInput, Opportunity],
        delete_task: Mutation[DeleteTaskInput, DeletedTask],
        update_task: Mutation[UpdateTaskInput, Task],
        delete_note: Mutation[DeleteNoteInput, DeletedNote],
        update_note: Mutation[UpdateNoteInput, Note],
        delete_call: Mutation[DeleteCallInput, DeletedCall],
        update_call: Mutation[UpdateCallInput, CallActivity],
        delete_email: Mutation[DeleteEmailInput, DeletedEmail],
        update_email_draft: Mutation[UpdateEmailDraftInput, EmailActivity],
        delete_sms: Mutation[DeleteSMSInput, DeletedSMS],
        update_sms_draft: Mutation[UpdateSMSDraftInput, SMSActivity],
        delete_meeting: Mutation[DeleteMeetingInput, DeletedMeeting],
        update_meeting: Mutation[UpdateMeetingInput, MeetingActivity],
        send_email_draft: Mutation[SendEmailDraftInput, EmailActivity],
        send_sms_draft: Mutation[SendSMSDraftInput, SMSActivity],
        create_sms: Mutation[CreateSMSInput, SMSActivity],
        create_email: Mutation[CreateEmailInput, EmailActivity],
        log_call: Mutation[LogCallInput, CallActivity],
        create_note: Mutation[CreateNoteInput, Note],
        create_task: Mutation[CreateTaskInput, Task],
        create_opportunity: Mutation[CreateOpportunityInput, Opportunity],
        create_lead: Mutation[CreateLeadInput, Lead],
        create_contact: Mutation[CreateContactInput, Contact],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_leads is None or get_lead is None or list_contacts is None or get_contact is None or list_opportunities is None or get_opportunity is None or list_tasks is None or get_task is None or list_notes is None or get_note is None or list_calls is None or get_call is None or list_emails is None or get_email is None or list_sms is None or get_sms is None or list_meetings is None or get_meeting is None or delete_lead is None or update_lead is None or delete_contact is None or update_contact is None or delete_opportunity is None or update_opportunity is None or delete_task is None or update_task is None or delete_note is None or update_note is None or delete_call is None or update_call is None or delete_email is None or update_email_draft is None or delete_sms is None or update_sms_draft is None or delete_meeting is None or update_meeting is None or send_email_draft is None or send_sms_draft is None or create_sms is None or create_email is None or log_call is None or create_note is None or create_task is None or create_opportunity is None or create_lead is None or create_contact is None:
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
        if delete_lead.definition().operation != DELETE_LEAD_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if update_lead.definition().operation != UPDATE_LEAD_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if delete_contact.definition().operation != DELETE_CONTACT_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if update_contact.definition().operation != UPDATE_CONTACT_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if delete_opportunity.definition().operation != DELETE_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if update_opportunity.definition().operation != UPDATE_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if delete_task.definition().operation != DELETE_TASK_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if update_task.definition().operation != UPDATE_TASK_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if delete_note.definition().operation != DELETE_NOTE_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if update_note.definition().operation != UPDATE_NOTE_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if delete_call.definition().operation != DELETE_CALL_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if update_call.definition().operation != UPDATE_CALL_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if delete_email.definition().operation != DELETE_EMAIL_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if update_email_draft.definition().operation != UPDATE_EMAIL_DRAFT_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if delete_sms.definition().operation != DELETE_SMS_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if update_sms_draft.definition().operation != UPDATE_SMS_DRAFT_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if delete_meeting.definition().operation != DELETE_MEETING_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if update_meeting.definition().operation != UPDATE_MEETING_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if send_email_draft.definition().operation != SEND_EMAIL_DRAFT_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if send_sms_draft.definition().operation != SEND_SMS_DRAFT_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if create_sms.definition().operation != CREATE_SMS_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if create_email.definition().operation != CREATE_EMAIL_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if log_call.definition().operation != LOG_CALL_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if create_note.definition().operation != CREATE_NOTE_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if create_task.definition().operation != CREATE_TASK_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if create_opportunity.definition().operation != CREATE_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if create_lead.definition().operation != CREATE_LEAD_DEFINITION.operation:
            raise ValueError("Close connection operation identity differs")
        if create_contact.definition().operation != CREATE_CONTACT_DEFINITION.operation:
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
        self._delete_lead = delete_lead
        self._update_lead = update_lead
        self._delete_contact = delete_contact
        self._update_contact = update_contact
        self._delete_opportunity = delete_opportunity
        self._update_opportunity = update_opportunity
        self._delete_task = delete_task
        self._update_task = update_task
        self._delete_note = delete_note
        self._update_note = update_note
        self._delete_call = delete_call
        self._update_call = update_call
        self._delete_email = delete_email
        self._update_email_draft = update_email_draft
        self._delete_sms = delete_sms
        self._update_sms_draft = update_sms_draft
        self._delete_meeting = delete_meeting
        self._update_meeting = update_meeting
        self._send_email_draft = send_email_draft
        self._send_sms_draft = send_sms_draft
        self._create_sms = create_sms
        self._create_email = create_email
        self._log_call = log_call
        self._create_note = create_note
        self._create_task = create_task
        self._create_opportunity = create_opportunity
        self._create_lead = create_lead
        self._create_contact = create_contact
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

    def delete_lead(self) -> Mutation[DeleteLeadInput, DeletedLead]:
        return self._delete_lead

    def update_lead(self) -> Mutation[UpdateLeadInput, Lead]:
        return self._update_lead

    def delete_contact(self) -> Mutation[DeleteContactInput, DeletedContact]:
        return self._delete_contact

    def update_contact(self) -> Mutation[UpdateContactInput, Contact]:
        return self._update_contact

    def delete_opportunity(self) -> Mutation[DeleteOpportunityInput, DeletedOpportunity]:
        return self._delete_opportunity

    def update_opportunity(self) -> Mutation[UpdateOpportunityInput, Opportunity]:
        return self._update_opportunity

    def delete_task(self) -> Mutation[DeleteTaskInput, DeletedTask]:
        return self._delete_task

    def update_task(self) -> Mutation[UpdateTaskInput, Task]:
        return self._update_task

    def delete_note(self) -> Mutation[DeleteNoteInput, DeletedNote]:
        return self._delete_note

    def update_note(self) -> Mutation[UpdateNoteInput, Note]:
        return self._update_note

    def delete_call(self) -> Mutation[DeleteCallInput, DeletedCall]:
        return self._delete_call

    def update_call(self) -> Mutation[UpdateCallInput, CallActivity]:
        return self._update_call

    def delete_email(self) -> Mutation[DeleteEmailInput, DeletedEmail]:
        return self._delete_email

    def update_email_draft(self) -> Mutation[UpdateEmailDraftInput, EmailActivity]:
        return self._update_email_draft

    def delete_sms(self) -> Mutation[DeleteSMSInput, DeletedSMS]:
        return self._delete_sms

    def update_sms_draft(self) -> Mutation[UpdateSMSDraftInput, SMSActivity]:
        return self._update_sms_draft

    def delete_meeting(self) -> Mutation[DeleteMeetingInput, DeletedMeeting]:
        return self._delete_meeting

    def update_meeting(self) -> Mutation[UpdateMeetingInput, MeetingActivity]:
        return self._update_meeting

    def send_email_draft(self) -> Mutation[SendEmailDraftInput, EmailActivity]:
        return self._send_email_draft

    def send_sms_draft(self) -> Mutation[SendSMSDraftInput, SMSActivity]:
        return self._send_sms_draft

    def create_sms(self) -> Mutation[CreateSMSInput, SMSActivity]:
        return self._create_sms

    def create_email(self) -> Mutation[CreateEmailInput, EmailActivity]:
        return self._create_email

    def log_call(self) -> Mutation[LogCallInput, CallActivity]:
        return self._log_call

    def create_note(self) -> Mutation[CreateNoteInput, Note]:
        return self._create_note

    def create_task(self) -> Mutation[CreateTaskInput, Task]:
        return self._create_task

    def create_opportunity(self) -> Mutation[CreateOpportunityInput, Opportunity]:
        return self._create_opportunity

    def create_lead(self) -> Mutation[CreateLeadInput, Lead]:
        return self._create_lead

    def create_contact(self) -> Mutation[CreateContactInput, Contact]:
        return self._create_contact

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
    return Connection(reference, client.list_leads(), client.get_lead(), client.list_contacts(), client.get_contact(), client.list_opportunities(), client.get_opportunity(), client.list_tasks(), client.get_task(), client.list_notes(), client.get_note(), client.list_calls(), client.get_call(), client.list_emails(), client.get_email(), client.list_sms(), client.get_sms(), client.list_meetings(), client.get_meeting(), client.delete_lead(), client.update_lead(), client.delete_contact(), client.update_contact(), client.delete_opportunity(), client.update_opportunity(), client.delete_task(), client.update_task(), client.delete_note(), client.update_note(), client.delete_call(), client.update_call(), client.delete_email(), client.update_email_draft(), client.delete_sms(), client.update_sms_draft(), client.delete_meeting(), client.update_meeting(), client.send_email_draft(), client.send_sms_draft(), client.create_sms(), client.create_email(), client.log_call(), client.create_note(), client.create_task(), client.create_opportunity(), client.create_lead(), client.create_contact(), client)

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
    delete_lead: Mutation[DeleteLeadInput, DeletedLead],
    update_lead: Mutation[UpdateLeadInput, Lead],
    delete_contact: Mutation[DeleteContactInput, DeletedContact],
    update_contact: Mutation[UpdateContactInput, Contact],
    delete_opportunity: Mutation[DeleteOpportunityInput, DeletedOpportunity],
    update_opportunity: Mutation[UpdateOpportunityInput, Opportunity],
    delete_task: Mutation[DeleteTaskInput, DeletedTask],
    update_task: Mutation[UpdateTaskInput, Task],
    delete_note: Mutation[DeleteNoteInput, DeletedNote],
    update_note: Mutation[UpdateNoteInput, Note],
    delete_call: Mutation[DeleteCallInput, DeletedCall],
    update_call: Mutation[UpdateCallInput, CallActivity],
    delete_email: Mutation[DeleteEmailInput, DeletedEmail],
    update_email_draft: Mutation[UpdateEmailDraftInput, EmailActivity],
    delete_sms: Mutation[DeleteSMSInput, DeletedSMS],
    update_sms_draft: Mutation[UpdateSMSDraftInput, SMSActivity],
    delete_meeting: Mutation[DeleteMeetingInput, DeletedMeeting],
    update_meeting: Mutation[UpdateMeetingInput, MeetingActivity],
    send_email_draft: Mutation[SendEmailDraftInput, EmailActivity],
    send_sms_draft: Mutation[SendSMSDraftInput, SMSActivity],
    create_sms: Mutation[CreateSMSInput, SMSActivity],
    create_email: Mutation[CreateEmailInput, EmailActivity],
    log_call: Mutation[LogCallInput, CallActivity],
    create_note: Mutation[CreateNoteInput, Note],
    create_task: Mutation[CreateTaskInput, Task],
    create_opportunity: Mutation[CreateOpportunityInput, Opportunity],
    create_lead: Mutation[CreateLeadInput, Lead],
    create_contact: Mutation[CreateContactInput, Contact],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_leads, get_lead, list_contacts, get_contact, list_opportunities, get_opportunity, list_tasks, get_task, list_notes, get_note, list_calls, get_call, list_emails, get_email, list_sms, get_sms, list_meetings, get_meeting, delete_lead, update_lead, delete_contact, update_contact, delete_opportunity, update_opportunity, delete_task, update_task, delete_note, update_note, delete_call, update_call, delete_email, update_email_draft, delete_sms, update_sms_draft, delete_meeting, update_meeting, send_email_draft, send_sms_draft, create_sms, create_email, log_call, create_note, create_task, create_opportunity, create_lead, create_contact)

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
