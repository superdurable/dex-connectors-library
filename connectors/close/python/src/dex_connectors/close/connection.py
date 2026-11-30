# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Close connection and project credential binding."""

from typing import Any as Any

import httpx as httpx
from dex_connectors.sdk import Call as Call
from dex_connectors.sdk import ConnectionRef as ConnectionRef
from dex_connectors.sdk import Mutation, MutationDefinition, QueryDefinition
from dex_connectors.sdk import Query as Query
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey as ConnectionKey
from dex_connectors.sdk.projectconfig import LoadedProject as LoadedProject

from ._generated import definitions
from ._generated.connection import Connection as _GeneratedConnection
from ._generated.connection import new_project_connection as _project_connection
from .client import CONNECTOR_ID as CONNECTOR_ID
from .client import GET_LEAD_DEFINITION as GET_LEAD_DEFINITION
from .client import LIST_LEADS_DEFINITION as LIST_LEADS_DEFINITION
from .client import Client as Client
from .client import Config as Config
from .client import Credentials as Credentials
from .models import (
    CallActivity,
    CallPage,
    Contact,
    ContactPage,
    CreateContactInput,
    CreateEmailInput,
    CreateLeadInput,
    CreateNoteInput,
    CreateOpportunityInput,
    CreateSMSInput,
    CreateTaskInput,
    DeleteCallInput,
    DeleteContactInput,
    DeletedCall,
    DeletedContact,
    DeletedEmail,
    DeletedLead,
    DeletedMeeting,
    DeletedNote,
    DeletedOpportunity,
    DeletedSMS,
    DeletedTask,
    DeleteEmailInput,
    DeleteLeadInput,
    DeleteMeetingInput,
    DeleteNoteInput,
    DeleteOpportunityInput,
    DeleteSMSInput,
    DeleteTaskInput,
    EmailActivity,
    EmailPage,
    GetCallInput,
    GetContactInput,
    GetEmailInput,
    GetMeetingInput,
    GetNoteInput,
    GetOpportunityInput,
    GetSMSInput,
    GetTaskInput,
    ListCallsInput,
    ListContactsInput,
    ListEmailsInput,
    ListMeetingsInput,
    ListNotesInput,
    ListOpportunitiesInput,
    ListSMSInput,
    ListTasksInput,
    LogCallInput,
    MeetingActivity,
    MeetingPage,
    Note,
    NotePage,
    Opportunity,
    OpportunityPage,
    SendEmailDraftInput,
    SendSMSDraftInput,
    SMSActivity,
    SMSPage,
    Task,
    TaskPage,
    UpdateCallInput,
    UpdateContactInput,
    UpdateEmailDraftInput,
    UpdateLeadInput,
    UpdateMeetingInput,
    UpdateNoteInput,
    UpdateOpportunityInput,
    UpdateSMSDraftInput,
    UpdateTaskInput,
)
from .models import GetLeadInput as GetLeadInput
from .models import Lead as Lead
from .models import LeadPage as LeadPage
from .models import ListLeadsInput as ListLeadsInput


def _check_operation(
    actual: QueryDefinition | MutationDefinition, expected: QueryDefinition | MutationDefinition
) -> None:
    if actual.operation != expected.operation:
        raise ValueError(f"Close connection requires {expected.operation.operation_id}")


class Connection(_GeneratedConnection):
    """Named Close Queries and Mutations. Custom connections can bind just the operations their Flow uses."""

    __slots__ = ()

    def __init__(
        self,
        reference: ConnectionRef,
        list_leads: Query[ListLeadsInput, LeadPage],
        get_lead: Query[GetLeadInput, Lead],
        client: Client | None = None,
        *,
        list_contacts: Query[ListContactsInput, ContactPage] | None = None,
        get_contact: Query[GetContactInput, Contact] | None = None,
        list_opportunities: Query[ListOpportunitiesInput, OpportunityPage] | None = None,
        get_opportunity: Query[GetOpportunityInput, Opportunity] | None = None,
        list_tasks: Query[ListTasksInput, TaskPage] | None = None,
        get_task: Query[GetTaskInput, Task] | None = None,
        list_notes: Query[ListNotesInput, NotePage] | None = None,
        get_note: Query[GetNoteInput, Note] | None = None,
        list_calls: Query[ListCallsInput, CallPage] | None = None,
        get_call: Query[GetCallInput, CallActivity] | None = None,
        list_emails: Query[ListEmailsInput, EmailPage] | None = None,
        get_email: Query[GetEmailInput, EmailActivity] | None = None,
        list_sms: Query[ListSMSInput, SMSPage] | None = None,
        get_sms: Query[GetSMSInput, SMSActivity] | None = None,
        list_meetings: Query[ListMeetingsInput, MeetingPage] | None = None,
        get_meeting: Query[GetMeetingInput, MeetingActivity] | None = None,
        create_lead: Mutation[CreateLeadInput, Lead] | None = None,
        create_contact: Mutation[CreateContactInput, Contact] | None = None,
        create_opportunity: Mutation[CreateOpportunityInput, Opportunity] | None = None,
        create_task: Mutation[CreateTaskInput, Task] | None = None,
        create_note: Mutation[CreateNoteInput, Note] | None = None,
        log_call: Mutation[LogCallInput, CallActivity] | None = None,
        create_email: Mutation[CreateEmailInput, EmailActivity] | None = None,
        send_email_draft: Mutation[SendEmailDraftInput, EmailActivity] | None = None,
        create_sms: Mutation[CreateSMSInput, SMSActivity] | None = None,
        send_sms_draft: Mutation[SendSMSDraftInput, SMSActivity] | None = None,
        delete_lead: Mutation[DeleteLeadInput, DeletedLead] | None = None,
        update_lead: Mutation[UpdateLeadInput, Lead] | None = None,
        delete_contact: Mutation[DeleteContactInput, DeletedContact] | None = None,
        update_contact: Mutation[UpdateContactInput, Contact] | None = None,
        delete_opportunity: Mutation[DeleteOpportunityInput, DeletedOpportunity] | None = None,
        update_opportunity: Mutation[UpdateOpportunityInput, Opportunity] | None = None,
        delete_task: Mutation[DeleteTaskInput, DeletedTask] | None = None,
        update_task: Mutation[UpdateTaskInput, Task] | None = None,
        delete_note: Mutation[DeleteNoteInput, DeletedNote] | None = None,
        update_note: Mutation[UpdateNoteInput, Note] | None = None,
        delete_call: Mutation[DeleteCallInput, DeletedCall] | None = None,
        update_call: Mutation[UpdateCallInput, CallActivity] | None = None,
        delete_email: Mutation[DeleteEmailInput, DeletedEmail] | None = None,
        update_email_draft: Mutation[UpdateEmailDraftInput, EmailActivity] | None = None,
        delete_sms: Mutation[DeleteSMSInput, DeletedSMS] | None = None,
        update_sms_draft: Mutation[UpdateSMSDraftInput, SMSActivity] | None = None,
        delete_meeting: Mutation[DeleteMeetingInput, DeletedMeeting] | None = None,
        update_meeting: Mutation[UpdateMeetingInput, MeetingActivity] | None = None,
    ) -> None:
        """Bind the two lead Queries positionally and additional operations by keyword."""
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_leads is None or get_lead is None:
            raise ValueError("Close connection provider and operations are required")
        _check_operation(list_leads.definition(), LIST_LEADS_DEFINITION)
        _check_operation(get_lead.definition(), GET_LEAD_DEFINITION)
        self.reference = reference
        self._client = client
        self._list_leads = list_leads
        self._get_lead = get_lead
        if list_contacts is not None:
            _check_operation(list_contacts.definition(), definitions.LIST_CONTACTS_DEFINITION)
            self._list_contacts = list_contacts
        if get_contact is not None:
            _check_operation(get_contact.definition(), definitions.GET_CONTACT_DEFINITION)
            self._get_contact = get_contact
        if list_opportunities is not None:
            _check_operation(list_opportunities.definition(), definitions.LIST_OPPORTUNITIES_DEFINITION)
            self._list_opportunities = list_opportunities
        if get_opportunity is not None:
            _check_operation(get_opportunity.definition(), definitions.GET_OPPORTUNITY_DEFINITION)
            self._get_opportunity = get_opportunity
        if list_tasks is not None:
            _check_operation(list_tasks.definition(), definitions.LIST_TASKS_DEFINITION)
            self._list_tasks = list_tasks
        if get_task is not None:
            _check_operation(get_task.definition(), definitions.GET_TASK_DEFINITION)
            self._get_task = get_task
        if list_notes is not None:
            _check_operation(list_notes.definition(), definitions.LIST_NOTES_DEFINITION)
            self._list_notes = list_notes
        if get_note is not None:
            _check_operation(get_note.definition(), definitions.GET_NOTE_DEFINITION)
            self._get_note = get_note
        if list_calls is not None:
            _check_operation(list_calls.definition(), definitions.LIST_CALLS_DEFINITION)
            self._list_calls = list_calls
        if get_call is not None:
            _check_operation(get_call.definition(), definitions.GET_CALL_DEFINITION)
            self._get_call = get_call
        if list_emails is not None:
            _check_operation(list_emails.definition(), definitions.LIST_EMAILS_DEFINITION)
            self._list_emails = list_emails
        if get_email is not None:
            _check_operation(get_email.definition(), definitions.GET_EMAIL_DEFINITION)
            self._get_email = get_email
        if list_sms is not None:
            _check_operation(list_sms.definition(), definitions.LIST_SMS_DEFINITION)
            self._list_sms = list_sms
        if get_sms is not None:
            _check_operation(get_sms.definition(), definitions.GET_SMS_DEFINITION)
            self._get_sms = get_sms
        if list_meetings is not None:
            _check_operation(list_meetings.definition(), definitions.LIST_MEETINGS_DEFINITION)
            self._list_meetings = list_meetings
        if get_meeting is not None:
            _check_operation(get_meeting.definition(), definitions.GET_MEETING_DEFINITION)
            self._get_meeting = get_meeting

        if delete_lead is not None:
            _check_operation(delete_lead.definition(), definitions.DELETE_LEAD_DEFINITION)
            self._delete_lead = delete_lead
        if update_lead is not None:
            _check_operation(update_lead.definition(), definitions.UPDATE_LEAD_DEFINITION)
            self._update_lead = update_lead
        if delete_contact is not None:
            _check_operation(delete_contact.definition(), definitions.DELETE_CONTACT_DEFINITION)
            self._delete_contact = delete_contact
        if update_contact is not None:
            _check_operation(update_contact.definition(), definitions.UPDATE_CONTACT_DEFINITION)
            self._update_contact = update_contact
        if delete_opportunity is not None:
            _check_operation(delete_opportunity.definition(), definitions.DELETE_OPPORTUNITY_DEFINITION)
            self._delete_opportunity = delete_opportunity
        if update_opportunity is not None:
            _check_operation(update_opportunity.definition(), definitions.UPDATE_OPPORTUNITY_DEFINITION)
            self._update_opportunity = update_opportunity
        if delete_task is not None:
            _check_operation(delete_task.definition(), definitions.DELETE_TASK_DEFINITION)
            self._delete_task = delete_task
        if update_task is not None:
            _check_operation(update_task.definition(), definitions.UPDATE_TASK_DEFINITION)
            self._update_task = update_task
        if delete_note is not None:
            _check_operation(delete_note.definition(), definitions.DELETE_NOTE_DEFINITION)
            self._delete_note = delete_note
        if update_note is not None:
            _check_operation(update_note.definition(), definitions.UPDATE_NOTE_DEFINITION)
            self._update_note = update_note
        if delete_call is not None:
            _check_operation(delete_call.definition(), definitions.DELETE_CALL_DEFINITION)
            self._delete_call = delete_call
        if update_call is not None:
            _check_operation(update_call.definition(), definitions.UPDATE_CALL_DEFINITION)
            self._update_call = update_call
        if delete_email is not None:
            _check_operation(delete_email.definition(), definitions.DELETE_EMAIL_DEFINITION)
            self._delete_email = delete_email
        if update_email_draft is not None:
            _check_operation(update_email_draft.definition(), definitions.UPDATE_EMAIL_DRAFT_DEFINITION)
            self._update_email_draft = update_email_draft
        if delete_sms is not None:
            _check_operation(delete_sms.definition(), definitions.DELETE_SMS_DEFINITION)
            self._delete_sms = delete_sms
        if update_sms_draft is not None:
            _check_operation(update_sms_draft.definition(), definitions.UPDATE_SMS_DRAFT_DEFINITION)
            self._update_sms_draft = update_sms_draft
        if delete_meeting is not None:
            _check_operation(delete_meeting.definition(), definitions.DELETE_MEETING_DEFINITION)
            self._delete_meeting = delete_meeting
        if update_meeting is not None:
            _check_operation(update_meeting.definition(), definitions.UPDATE_MEETING_DEFINITION)
            self._update_meeting = update_meeting

        if create_lead is not None:
            _check_operation(create_lead.definition(), definitions.CREATE_LEAD_DEFINITION)
            self._create_lead = create_lead
        if create_contact is not None:
            _check_operation(create_contact.definition(), definitions.CREATE_CONTACT_DEFINITION)
            self._create_contact = create_contact
        if create_opportunity is not None:
            _check_operation(create_opportunity.definition(), definitions.CREATE_OPPORTUNITY_DEFINITION)
            self._create_opportunity = create_opportunity
        if create_task is not None:
            _check_operation(create_task.definition(), definitions.CREATE_TASK_DEFINITION)
            self._create_task = create_task
        if create_note is not None:
            _check_operation(create_note.definition(), definitions.CREATE_NOTE_DEFINITION)
            self._create_note = create_note
        if log_call is not None:
            _check_operation(log_call.definition(), definitions.LOG_CALL_DEFINITION)
            self._log_call = log_call
        if create_email is not None:
            _check_operation(create_email.definition(), definitions.CREATE_EMAIL_DEFINITION)
            self._create_email = create_email
        if send_email_draft is not None:
            _check_operation(send_email_draft.definition(), definitions.SEND_EMAIL_DRAFT_DEFINITION)
            self._send_email_draft = send_email_draft
        if create_sms is not None:
            _check_operation(create_sms.definition(), definitions.CREATE_SMS_DEFINITION)
            self._create_sms = create_sms
        if send_sms_draft is not None:
            _check_operation(send_sms_draft.definition(), definitions.SEND_SMS_DRAFT_DEFINITION)
            self._send_sms_draft = send_sms_draft

    def list_contacts(self) -> Query[ListContactsInput, ContactPage]:
        """Return the listContacts Query bound to this Close connection."""
        if not hasattr(self, "_list_contacts"):
            raise ValueError("listContacts is not bound to this Close connection")
        return self._list_contacts

    def get_contact(self) -> Query[GetContactInput, Contact]:
        """Return the getContact Query bound to this Close connection."""
        if not hasattr(self, "_get_contact"):
            raise ValueError("getContact is not bound to this Close connection")
        return self._get_contact

    def list_opportunities(self) -> Query[ListOpportunitiesInput, OpportunityPage]:
        """Return the listOpportunities Query bound to this Close connection."""
        if not hasattr(self, "_list_opportunities"):
            raise ValueError("listOpportunities is not bound to this Close connection")
        return self._list_opportunities

    def get_opportunity(self) -> Query[GetOpportunityInput, Opportunity]:
        """Return the getOpportunity Query bound to this Close connection."""
        if not hasattr(self, "_get_opportunity"):
            raise ValueError("getOpportunity is not bound to this Close connection")
        return self._get_opportunity

    def list_tasks(self) -> Query[ListTasksInput, TaskPage]:
        """Return the listTasks Query bound to this Close connection."""
        if not hasattr(self, "_list_tasks"):
            raise ValueError("listTasks is not bound to this Close connection")
        return self._list_tasks

    def get_task(self) -> Query[GetTaskInput, Task]:
        """Return the getTask Query bound to this Close connection."""
        if not hasattr(self, "_get_task"):
            raise ValueError("getTask is not bound to this Close connection")
        return self._get_task

    def list_notes(self) -> Query[ListNotesInput, NotePage]:
        """Return the listNotes Query bound to this Close connection."""
        if not hasattr(self, "_list_notes"):
            raise ValueError("listNotes is not bound to this Close connection")
        return self._list_notes

    def get_note(self) -> Query[GetNoteInput, Note]:
        """Return the getNote Query bound to this Close connection."""
        if not hasattr(self, "_get_note"):
            raise ValueError("getNote is not bound to this Close connection")
        return self._get_note

    def list_calls(self) -> Query[ListCallsInput, CallPage]:
        """Return the listCalls Query bound to this Close connection."""
        if not hasattr(self, "_list_calls"):
            raise ValueError("listCalls is not bound to this Close connection")
        return self._list_calls

    def get_call(self) -> Query[GetCallInput, CallActivity]:
        """Return the getCall Query bound to this Close connection."""
        if not hasattr(self, "_get_call"):
            raise ValueError("getCall is not bound to this Close connection")
        return self._get_call

    def list_emails(self) -> Query[ListEmailsInput, EmailPage]:
        """Return the listEmails Query bound to this Close connection."""
        if not hasattr(self, "_list_emails"):
            raise ValueError("listEmails is not bound to this Close connection")
        return self._list_emails

    def get_email(self) -> Query[GetEmailInput, EmailActivity]:
        """Return the getEmail Query bound to this Close connection."""
        if not hasattr(self, "_get_email"):
            raise ValueError("getEmail is not bound to this Close connection")
        return self._get_email

    def list_sms(self) -> Query[ListSMSInput, SMSPage]:
        """Return the listSMS Query bound to this Close connection."""
        if not hasattr(self, "_list_sms"):
            raise ValueError("listSMS is not bound to this Close connection")
        return self._list_sms

    def get_sms(self) -> Query[GetSMSInput, SMSActivity]:
        """Return the getSMS Query bound to this Close connection."""
        if not hasattr(self, "_get_sms"):
            raise ValueError("getSMS is not bound to this Close connection")
        return self._get_sms

    def list_meetings(self) -> Query[ListMeetingsInput, MeetingPage]:
        """Return the listMeetings Query bound to this Close connection."""
        if not hasattr(self, "_list_meetings"):
            raise ValueError("listMeetings is not bound to this Close connection")
        return self._list_meetings

    def get_meeting(self) -> Query[GetMeetingInput, MeetingActivity]:
        """Return the getMeeting Query bound to this Close connection."""
        if not hasattr(self, "_get_meeting"):
            raise ValueError("getMeeting is not bound to this Close connection")
        return self._get_meeting

    def delete_lead(self) -> Mutation[DeleteLeadInput, DeletedLead]:
        """Return the deleteLead Mutation bound to this Close connection."""
        if not hasattr(self, "_delete_lead"):
            raise ValueError("deleteLead is not bound to this Close connection")
        return self._delete_lead

    def update_lead(self) -> Mutation[UpdateLeadInput, Lead]:
        """Return the updateLead Mutation bound to this Close connection."""
        if not hasattr(self, "_update_lead"):
            raise ValueError("updateLead is not bound to this Close connection")
        return self._update_lead

    def delete_contact(self) -> Mutation[DeleteContactInput, DeletedContact]:
        """Return the deleteContact Mutation bound to this Close connection."""
        if not hasattr(self, "_delete_contact"):
            raise ValueError("deleteContact is not bound to this Close connection")
        return self._delete_contact

    def update_contact(self) -> Mutation[UpdateContactInput, Contact]:
        """Return the updateContact Mutation bound to this Close connection."""
        if not hasattr(self, "_update_contact"):
            raise ValueError("updateContact is not bound to this Close connection")
        return self._update_contact

    def delete_opportunity(self) -> Mutation[DeleteOpportunityInput, DeletedOpportunity]:
        """Return the deleteOpportunity Mutation bound to this Close connection."""
        if not hasattr(self, "_delete_opportunity"):
            raise ValueError("deleteOpportunity is not bound to this Close connection")
        return self._delete_opportunity

    def update_opportunity(self) -> Mutation[UpdateOpportunityInput, Opportunity]:
        """Return the updateOpportunity Mutation bound to this Close connection."""
        if not hasattr(self, "_update_opportunity"):
            raise ValueError("updateOpportunity is not bound to this Close connection")
        return self._update_opportunity

    def delete_task(self) -> Mutation[DeleteTaskInput, DeletedTask]:
        """Return the deleteTask Mutation bound to this Close connection."""
        if not hasattr(self, "_delete_task"):
            raise ValueError("deleteTask is not bound to this Close connection")
        return self._delete_task

    def update_task(self) -> Mutation[UpdateTaskInput, Task]:
        """Return the updateTask Mutation bound to this Close connection."""
        if not hasattr(self, "_update_task"):
            raise ValueError("updateTask is not bound to this Close connection")
        return self._update_task

    def delete_note(self) -> Mutation[DeleteNoteInput, DeletedNote]:
        """Return the deleteNote Mutation bound to this Close connection."""
        if not hasattr(self, "_delete_note"):
            raise ValueError("deleteNote is not bound to this Close connection")
        return self._delete_note

    def update_note(self) -> Mutation[UpdateNoteInput, Note]:
        """Return the updateNote Mutation bound to this Close connection."""
        if not hasattr(self, "_update_note"):
            raise ValueError("updateNote is not bound to this Close connection")
        return self._update_note

    def delete_call(self) -> Mutation[DeleteCallInput, DeletedCall]:
        """Return the deleteCall Mutation bound to this Close connection."""
        if not hasattr(self, "_delete_call"):
            raise ValueError("deleteCall is not bound to this Close connection")
        return self._delete_call

    def update_call(self) -> Mutation[UpdateCallInput, CallActivity]:
        """Return the updateCall Mutation bound to this Close connection."""
        if not hasattr(self, "_update_call"):
            raise ValueError("updateCall is not bound to this Close connection")
        return self._update_call

    def delete_email(self) -> Mutation[DeleteEmailInput, DeletedEmail]:
        """Return the deleteEmail Mutation bound to this Close connection."""
        if not hasattr(self, "_delete_email"):
            raise ValueError("deleteEmail is not bound to this Close connection")
        return self._delete_email

    def update_email_draft(self) -> Mutation[UpdateEmailDraftInput, EmailActivity]:
        """Return the updateEmailDraft Mutation bound to this Close connection."""
        if not hasattr(self, "_update_email_draft"):
            raise ValueError("updateEmailDraft is not bound to this Close connection")
        return self._update_email_draft

    def delete_sms(self) -> Mutation[DeleteSMSInput, DeletedSMS]:
        """Return the deleteSMS Mutation bound to this Close connection."""
        if not hasattr(self, "_delete_sms"):
            raise ValueError("deleteSMS is not bound to this Close connection")
        return self._delete_sms

    def update_sms_draft(self) -> Mutation[UpdateSMSDraftInput, SMSActivity]:
        """Return the updateSMSDraft Mutation bound to this Close connection."""
        if not hasattr(self, "_update_sms_draft"):
            raise ValueError("updateSMSDraft is not bound to this Close connection")
        return self._update_sms_draft

    def delete_meeting(self) -> Mutation[DeleteMeetingInput, DeletedMeeting]:
        """Return the deleteMeeting Mutation bound to this Close connection."""
        if not hasattr(self, "_delete_meeting"):
            raise ValueError("deleteMeeting is not bound to this Close connection")
        return self._delete_meeting

    def update_meeting(self) -> Mutation[UpdateMeetingInput, MeetingActivity]:
        """Return the updateMeeting Mutation bound to this Close connection."""
        if not hasattr(self, "_update_meeting"):
            raise ValueError("updateMeeting is not bound to this Close connection")
        return self._update_meeting

    def create_lead(self) -> Mutation[CreateLeadInput, Lead]:
        """Return the createLead Mutation bound to this Close connection."""
        if not hasattr(self, "_create_lead"):
            raise ValueError("createLead is not bound to this Close connection")
        return self._create_lead

    def create_contact(self) -> Mutation[CreateContactInput, Contact]:
        """Return the createContact Mutation bound to this Close connection."""
        if not hasattr(self, "_create_contact"):
            raise ValueError("createContact is not bound to this Close connection")
        return self._create_contact

    def create_opportunity(self) -> Mutation[CreateOpportunityInput, Opportunity]:
        """Return the createOpportunity Mutation bound to this Close connection."""
        if not hasattr(self, "_create_opportunity"):
            raise ValueError("createOpportunity is not bound to this Close connection")
        return self._create_opportunity

    def create_task(self) -> Mutation[CreateTaskInput, Task]:
        """Return the createTask Mutation bound to this Close connection."""
        if not hasattr(self, "_create_task"):
            raise ValueError("createTask is not bound to this Close connection")
        return self._create_task

    def create_note(self) -> Mutation[CreateNoteInput, Note]:
        """Return the createNote Mutation bound to this Close connection."""
        if not hasattr(self, "_create_note"):
            raise ValueError("createNote is not bound to this Close connection")
        return self._create_note

    def log_call(self) -> Mutation[LogCallInput, CallActivity]:
        """Return the logCall Mutation bound to this Close connection."""
        if not hasattr(self, "_log_call"):
            raise ValueError("logCall is not bound to this Close connection")
        return self._log_call

    def create_email(self) -> Mutation[CreateEmailInput, EmailActivity]:
        """Return the createEmail Mutation bound to this Close connection."""
        if not hasattr(self, "_create_email"):
            raise ValueError("createEmail is not bound to this Close connection")
        return self._create_email

    def send_email_draft(self) -> Mutation[SendEmailDraftInput, EmailActivity]:
        """Return the sendEmailDraft Mutation bound to this Close connection."""
        if not hasattr(self, "_send_email_draft"):
            raise ValueError("sendEmailDraft is not bound to this Close connection")
        return self._send_email_draft

    def create_sms(self) -> Mutation[CreateSMSInput, SMSActivity]:
        """Return the createSMS Mutation bound to this Close connection."""
        if not hasattr(self, "_create_sms"):
            raise ValueError("createSMS is not bound to this Close connection")
        return self._create_sms

    def send_sms_draft(self) -> Mutation[SendSMSDraftInput, SMSActivity]:
        """Return the sendSMSDraft Mutation bound to this Close connection."""
        if not hasattr(self, "_send_sms_draft"):
            raise ValueError("sendSMSDraft is not bound to this Close connection")
        return self._send_sms_draft


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind every Close operation and close the client's transport when the connection closes."""
    if client is None:
        raise ValueError("Close client is required")
    return Connection(
        reference,
        client.list_leads(),
        client.get_lead(),
        client,
        list_contacts=client.list_contacts(),
        get_contact=client.get_contact(),
        list_opportunities=client.list_opportunities(),
        get_opportunity=client.get_opportunity(),
        list_tasks=client.list_tasks(),
        get_task=client.get_task(),
        list_notes=client.list_notes(),
        get_note=client.get_note(),
        list_calls=client.list_calls(),
        get_call=client.get_call(),
        list_emails=client.list_emails(),
        get_email=client.get_email(),
        list_sms=client.list_sms(),
        get_sms=client.get_sms(),
        list_meetings=client.list_meetings(),
        get_meeting=client.get_meeting(),
        create_lead=client.create_lead(),
        create_contact=client.create_contact(),
        create_opportunity=client.create_opportunity(),
        create_task=client.create_task(),
        create_note=client.create_note(),
        log_call=client.log_call(),
        create_email=client.create_email(),
        send_email_draft=client.send_email_draft(),
        create_sms=client.create_sms(),
        send_sms_draft=client.send_sms_draft(),
        delete_lead=client.delete_lead(),
        update_lead=client.update_lead(),
        delete_contact=client.delete_contact(),
        update_contact=client.update_contact(),
        delete_opportunity=client.delete_opportunity(),
        update_opportunity=client.update_opportunity(),
        delete_task=client.delete_task(),
        update_task=client.update_task(),
        delete_note=client.delete_note(),
        update_note=client.update_note(),
        delete_call=client.delete_call(),
        update_call=client.update_call(),
        delete_email=client.delete_email(),
        update_email_draft=client.update_email_draft(),
        delete_sms=client.delete_sms(),
        update_sms_draft=client.update_sms_draft(),
        delete_meeting=client.delete_meeting(),
        update_meeting=client.update_meeting(),
    )


def new_connection_with_operations(
    list_leads: Query[ListLeadsInput, LeadPage],
    get_lead: Query[GetLeadInput, Lead],
    reference: ConnectionRef,
    *,
    list_contacts: Query[ListContactsInput, ContactPage] | None = None,
    get_contact: Query[GetContactInput, Contact] | None = None,
    list_opportunities: Query[ListOpportunitiesInput, OpportunityPage] | None = None,
    get_opportunity: Query[GetOpportunityInput, Opportunity] | None = None,
    list_tasks: Query[ListTasksInput, TaskPage] | None = None,
    get_task: Query[GetTaskInput, Task] | None = None,
    list_notes: Query[ListNotesInput, NotePage] | None = None,
    get_note: Query[GetNoteInput, Note] | None = None,
    list_calls: Query[ListCallsInput, CallPage] | None = None,
    get_call: Query[GetCallInput, CallActivity] | None = None,
    list_emails: Query[ListEmailsInput, EmailPage] | None = None,
    get_email: Query[GetEmailInput, EmailActivity] | None = None,
    list_sms: Query[ListSMSInput, SMSPage] | None = None,
    get_sms: Query[GetSMSInput, SMSActivity] | None = None,
    list_meetings: Query[ListMeetingsInput, MeetingPage] | None = None,
    get_meeting: Query[GetMeetingInput, MeetingActivity] | None = None,
    create_lead: Mutation[CreateLeadInput, Lead] | None = None,
    create_contact: Mutation[CreateContactInput, Contact] | None = None,
    create_opportunity: Mutation[CreateOpportunityInput, Opportunity] | None = None,
    create_task: Mutation[CreateTaskInput, Task] | None = None,
    create_note: Mutation[CreateNoteInput, Note] | None = None,
    log_call: Mutation[LogCallInput, CallActivity] | None = None,
    create_email: Mutation[CreateEmailInput, EmailActivity] | None = None,
    send_email_draft: Mutation[SendEmailDraftInput, EmailActivity] | None = None,
    create_sms: Mutation[CreateSMSInput, SMSActivity] | None = None,
    send_sms_draft: Mutation[SendSMSDraftInput, SMSActivity] | None = None,
    delete_lead: Mutation[DeleteLeadInput, DeletedLead] | None = None,
    update_lead: Mutation[UpdateLeadInput, Lead] | None = None,
    delete_contact: Mutation[DeleteContactInput, DeletedContact] | None = None,
    update_contact: Mutation[UpdateContactInput, Contact] | None = None,
    delete_opportunity: Mutation[DeleteOpportunityInput, DeletedOpportunity] | None = None,
    update_opportunity: Mutation[UpdateOpportunityInput, Opportunity] | None = None,
    delete_task: Mutation[DeleteTaskInput, DeletedTask] | None = None,
    update_task: Mutation[UpdateTaskInput, Task] | None = None,
    delete_note: Mutation[DeleteNoteInput, DeletedNote] | None = None,
    update_note: Mutation[UpdateNoteInput, Note] | None = None,
    delete_call: Mutation[DeleteCallInput, DeletedCall] | None = None,
    update_call: Mutation[UpdateCallInput, CallActivity] | None = None,
    delete_email: Mutation[DeleteEmailInput, DeletedEmail] | None = None,
    update_email_draft: Mutation[UpdateEmailDraftInput, EmailActivity] | None = None,
    delete_sms: Mutation[DeleteSMSInput, DeletedSMS] | None = None,
    update_sms_draft: Mutation[UpdateSMSDraftInput, SMSActivity] | None = None,
    delete_meeting: Mutation[DeleteMeetingInput, DeletedMeeting] | None = None,
    update_meeting: Mutation[UpdateMeetingInput, MeetingActivity] | None = None,
) -> Connection:
    """Bind injected operations to a connection, retaining positional lead Query arguments."""
    return Connection(
        reference,
        list_leads,
        get_lead,
        list_contacts=list_contacts,
        get_contact=get_contact,
        list_opportunities=list_opportunities,
        get_opportunity=get_opportunity,
        list_tasks=list_tasks,
        get_task=get_task,
        list_notes=list_notes,
        get_note=get_note,
        list_calls=list_calls,
        get_call=get_call,
        list_emails=list_emails,
        get_email=get_email,
        list_sms=list_sms,
        get_sms=get_sms,
        list_meetings=list_meetings,
        get_meeting=get_meeting,
        create_lead=create_lead,
        create_contact=create_contact,
        create_opportunity=create_opportunity,
        create_task=create_task,
        create_note=create_note,
        log_call=log_call,
        create_email=create_email,
        send_email_draft=send_email_draft,
        create_sms=create_sms,
        send_sms_draft=send_sms_draft,
        delete_lead=delete_lead,
        update_lead=update_lead,
        delete_contact=delete_contact,
        update_contact=update_contact,
        delete_opportunity=delete_opportunity,
        update_opportunity=update_opportunity,
        delete_task=delete_task,
        update_task=update_task,
        delete_note=delete_note,
        update_note=update_note,
        delete_call=delete_call,
        update_call=update_call,
        delete_email=delete_email,
        update_email_draft=update_email_draft,
        delete_sms=delete_sms,
        update_sms_draft=update_sms_draft,
        delete_meeting=delete_meeting,
        update_meeting=update_meeting,
    )


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Load ordinary project settings and resolve the private API key per attempt."""
    bound = _project_connection(project, connection_name, http_client)
    return Connection(
        bound.reference,
        bound.list_leads(),
        bound.get_lead(),
        bound._client,
        list_contacts=bound.list_contacts(),
        get_contact=bound.get_contact(),
        list_opportunities=bound.list_opportunities(),
        get_opportunity=bound.get_opportunity(),
        list_tasks=bound.list_tasks(),
        get_task=bound.get_task(),
        list_notes=bound.list_notes(),
        get_note=bound.get_note(),
        list_calls=bound.list_calls(),
        get_call=bound.get_call(),
        list_emails=bound.list_emails(),
        get_email=bound.get_email(),
        list_sms=bound.list_sms(),
        get_sms=bound.get_sms(),
        list_meetings=bound.list_meetings(),
        get_meeting=bound.get_meeting(),
        create_lead=bound.create_lead(),
        create_contact=bound.create_contact(),
        create_opportunity=bound.create_opportunity(),
        create_task=bound.create_task(),
        create_note=bound.create_note(),
        log_call=bound.log_call(),
        create_email=bound.create_email(),
        send_email_draft=bound.send_email_draft(),
        create_sms=bound.create_sms(),
        send_sms_draft=bound.send_sms_draft(),
        delete_lead=bound.delete_lead(),
        update_lead=bound.update_lead(),
        delete_contact=bound.delete_contact(),
        update_contact=bound.update_contact(),
        delete_opportunity=bound.delete_opportunity(),
        update_opportunity=bound.update_opportunity(),
        delete_task=bound.delete_task(),
        update_task=bound.update_task(),
        delete_note=bound.delete_note(),
        update_note=bound.update_note(),
        delete_call=bound.delete_call(),
        update_call=bound.update_call(),
        delete_email=bound.delete_email(),
        update_email_draft=bound.update_email_draft(),
        delete_sms=bound.delete_sms(),
        update_sms_draft=bound.update_sms_draft(),
        delete_meeting=bound.delete_meeting(),
        update_meeting=bound.update_meeting(),
    )
