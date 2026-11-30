# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Close connection and project credential binding."""

from typing import Any as Any

import httpx as httpx
from dex_connectors.sdk import Call as Call
from dex_connectors.sdk import ConnectionRef as ConnectionRef
from dex_connectors.sdk import Query as Query
from dex_connectors.sdk import QueryDefinition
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
    MeetingActivity,
    MeetingPage,
    Note,
    NotePage,
    Opportunity,
    OpportunityPage,
    SMSActivity,
    SMSPage,
    Task,
    TaskPage,
)
from .models import GetLeadInput as GetLeadInput
from .models import Lead as Lead
from .models import LeadPage as LeadPage
from .models import ListLeadsInput as ListLeadsInput


def _check_operation(actual: QueryDefinition, expected: QueryDefinition) -> None:
    if actual.operation != expected.operation:
        raise ValueError(f"Close connection requires {expected.operation.operation_id}")


class Connection(_GeneratedConnection):
    """Named Close Queries. Custom connections can bind just the operations their Flow uses."""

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
    ) -> None:
        """Bind the two lead Queries positionally and additional Queries by keyword."""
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


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind every Close Query and close the client's transport when the connection closes."""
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
) -> Connection:
    """Bind injected Queries to a connection, retaining positional lead Query arguments."""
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
    )
