# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Close provider client and operation bindings."""

import base64
import json
from collections.abc import Callable
from dataclasses import dataclass as dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from typing import Any, Generic, TypeVar

import httpx
from dex_connectors.sdk import BranchDefinition as BranchDefinition
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
    Mutation,
    Query,
    QueryAttempt,
    QueryDefinition,
    ReauthorizationRequiredError,
    Receipt,
)
from dex_connectors.sdk import OperationRef as OperationRef
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk import StepDefaults as StepDefaults
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    is_header_safe_credential,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
    validate_base_url,
)
from dex_connectors.sdk.retry_policy import (
    default_connector_step_execute_retry_policy as default_connector_step_execute_retry_policy,
)

from . import _creation_fields, _records, _replacement_fields, _writes
from ._generated import definitions
from ._generated.config import (
    Config as Config,
)
from ._generated.config import (
    Credentials as Credentials,
)
from ._generated.definitions import (
    CONNECTOR_ID as CONNECTOR_ID,
)
from ._generated.definitions import (
    DEFECT as DEFECT,
)
from ._generated.definitions import (
    FOUND as FOUND,
)
from ._generated.definitions import (
    GET_LEAD_DEFINITION as GET_LEAD_DEFINITION,
)
from ._generated.definitions import (
    GET_LEAD_OPERATION_ID as GET_LEAD_OPERATION_ID,
)
from ._generated.definitions import (
    INVALID_RESPONSE as INVALID_RESPONSE,
)
from ._generated.definitions import (
    LIST_LEADS_DEFINITION as LIST_LEADS_DEFINITION,
)
from ._generated.definitions import (
    LIST_LEADS_OPERATION_ID as LIST_LEADS_OPERATION_ID,
)
from ._generated.definitions import (
    LISTED as LISTED,
)
from ._generated.definitions import (
    NOT_FOUND as NOT_FOUND,
)
from ._generated.definitions import (
    PROVIDER_REJECTED as PROVIDER_REJECTED,
)
from ._limited_writes import LimitedWrite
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
    GetLeadInput,
    GetMeetingInput,
    GetNoteInput,
    GetOpportunityInput,
    GetSMSInput,
    GetTaskInput,
    Lead,
    LeadPage,
    ListCallsInput,
    ListContactsInput,
    ListEmailsInput,
    ListLeadsInput,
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

_DEFAULT_BASE_URL = "https://api.close.com/api/v1"
_DEFAULT_TIMEOUT_SECONDS = 30
_DEFAULT_MAX_RESPONSE_BYTES = 4_194_304

Output = TypeVar("Output")


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("Close configuration is required")
        if credentials is None:
            raise ValueError("Close credential source is required")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL)
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("Close timeout and max response bytes must be positive")
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def list_leads(self) -> "ListLeadsOperation":
        """Bind the lead page Query to this client."""
        return ListLeadsOperation(self)

    def get_lead(self) -> "GetLeadOperation":
        """Bind the lead lookup Query to this client."""
        return GetLeadOperation(self)

    def list_contacts(self) -> Query[ListContactsInput, ContactPage]:
        """Read a page of Close contacts for a lead."""
        return _RecordQuery(
            self,
            definitions.LIST_CONTACTS_DEFINITION,
            ListContactsInput,
            ContactPage,
            lambda page: _records.lead_page_path("/contact/", page.lead_id, page.skip, page.limit),
            lambda value: _records.decode_page(value, _records.decode_contact, ContactPage),
            LISTED,
            PROVIDER_REJECTED,
        )

    def get_contact(self) -> Query[GetContactInput, Contact]:
        """Look up one Close contact by ID."""
        return _RecordQuery(
            self,
            definitions.GET_CONTACT_DEFINITION,
            GetContactInput,
            Contact,
            lambda lookup: _records.record_path(
                "/contact/", lookup.contact_id, "cont_", "contactId must be a Close contact ID"
            ),
            _records.decode_contact,
            FOUND,
            NOT_FOUND,
        )

    def list_opportunities(self) -> Query[ListOpportunitiesInput, OpportunityPage]:
        """Read a page of Close opportunities for a lead."""
        return _RecordQuery(
            self,
            definitions.LIST_OPPORTUNITIES_DEFINITION,
            ListOpportunitiesInput,
            OpportunityPage,
            lambda page: _records.lead_page_path("/opportunity/", page.lead_id, page.skip, page.limit, 250),
            lambda value: _records.decode_page(value, _records.decode_opportunity, OpportunityPage),
            LISTED,
            PROVIDER_REJECTED,
        )

    def get_opportunity(self) -> Query[GetOpportunityInput, Opportunity]:
        """Look up one Close opportunity by ID."""
        return _RecordQuery(
            self,
            definitions.GET_OPPORTUNITY_DEFINITION,
            GetOpportunityInput,
            Opportunity,
            lambda lookup: _records.record_path(
                "/opportunity/", lookup.opportunity_id, "oppo_", "opportunityId is invalid"
            ),
            _records.decode_opportunity,
            FOUND,
            NOT_FOUND,
        )

    def list_tasks(self) -> Query[ListTasksInput, TaskPage]:
        """Read a page of Close tasks for a lead."""
        return _RecordQuery(
            self,
            definitions.LIST_TASKS_DEFINITION,
            ListTasksInput,
            TaskPage,
            lambda page: _records.lead_page_path("/task/", page.lead_id, page.skip, page.limit, 1000),
            lambda value: _records.decode_page(value, _records.decode_task, TaskPage),
            LISTED,
            PROVIDER_REJECTED,
        )

    def get_task(self) -> Query[GetTaskInput, Task]:
        """Look up one Close task by ID."""
        return _RecordQuery(
            self,
            definitions.GET_TASK_DEFINITION,
            GetTaskInput,
            Task,
            lambda lookup: _records.record_path("/task/", lookup.task_id, "task_", "taskId is invalid"),
            _records.decode_task,
            FOUND,
            NOT_FOUND,
        )

    def list_notes(self) -> Query[ListNotesInput, NotePage]:
        """Read a page of Close notes for a lead."""
        return _RecordQuery(
            self,
            definitions.LIST_NOTES_DEFINITION,
            ListNotesInput,
            NotePage,
            lambda page: _records.lead_page_path("/activity/note/", page.lead_id, page.skip, page.limit),
            lambda value: _records.decode_page(value, _records.decode_note, NotePage),
            LISTED,
            PROVIDER_REJECTED,
        )

    def get_note(self) -> Query[GetNoteInput, Note]:
        """Look up one Close note by ID."""
        return _RecordQuery(
            self,
            definitions.GET_NOTE_DEFINITION,
            GetNoteInput,
            Note,
            lambda lookup: _records.record_path(
                "/activity/note/", lookup.note_id, "acti_", "noteId is invalid"
            ),
            _records.decode_note,
            FOUND,
            NOT_FOUND,
        )

    def list_calls(self) -> Query[ListCallsInput, CallPage]:
        """Read a page of Close calls for a lead."""
        return _RecordQuery(
            self,
            definitions.LIST_CALLS_DEFINITION,
            ListCallsInput,
            CallPage,
            lambda page: _records.lead_page_path("/activity/call/", page.lead_id, page.skip, page.limit),
            lambda value: _records.decode_page(value, _records.decode_call, CallPage),
            LISTED,
            PROVIDER_REJECTED,
        )

    def get_call(self) -> Query[GetCallInput, CallActivity]:
        """Look up one Close call by ID."""
        return _RecordQuery(
            self,
            definitions.GET_CALL_DEFINITION,
            GetCallInput,
            CallActivity,
            lambda lookup: _records.record_path(
                "/activity/call/", lookup.call_id, "acti_", "callId is invalid"
            ),
            _records.decode_call,
            FOUND,
            NOT_FOUND,
        )

    def list_emails(self) -> Query[ListEmailsInput, EmailPage]:
        """Read a page of Close emails for a lead."""
        return _RecordQuery(
            self,
            definitions.LIST_EMAILS_DEFINITION,
            ListEmailsInput,
            EmailPage,
            lambda page: _records.lead_page_path("/activity/email/", page.lead_id, page.skip, page.limit),
            lambda value: _records.decode_page(value, _records.decode_email, EmailPage),
            LISTED,
            PROVIDER_REJECTED,
        )

    def get_email(self) -> Query[GetEmailInput, EmailActivity]:
        """Look up one Close email by ID."""
        return _RecordQuery(
            self,
            definitions.GET_EMAIL_DEFINITION,
            GetEmailInput,
            EmailActivity,
            lambda lookup: _records.record_path(
                "/activity/email/", lookup.email_id, "acti_", "emailId is invalid"
            ),
            _records.decode_email,
            FOUND,
            NOT_FOUND,
        )

    def list_sms(self) -> Query[ListSMSInput, SMSPage]:
        """Read a page of Close SMS messages for a lead."""
        return _RecordQuery(
            self,
            definitions.LIST_SMS_DEFINITION,
            ListSMSInput,
            SMSPage,
            lambda page: _records.lead_page_path("/activity/sms/", page.lead_id, page.skip, page.limit),
            lambda value: _records.decode_page(value, _records.decode_sms, SMSPage),
            LISTED,
            PROVIDER_REJECTED,
        )

    def get_sms(self) -> Query[GetSMSInput, SMSActivity]:
        """Look up one Close SMS message by ID."""
        return _RecordQuery(
            self,
            definitions.GET_SMS_DEFINITION,
            GetSMSInput,
            SMSActivity,
            lambda lookup: _records.record_path("/activity/sms/", lookup.sms_id, "acti_", "smsId is invalid"),
            _records.decode_sms,
            FOUND,
            NOT_FOUND,
        )

    def list_meetings(self) -> Query[ListMeetingsInput, MeetingPage]:
        """Read a page of Close meetings for a lead."""
        return _RecordQuery(
            self,
            definitions.LIST_MEETINGS_DEFINITION,
            ListMeetingsInput,
            MeetingPage,
            lambda page: _records.lead_page_path("/activity/meeting/", page.lead_id, page.skip, page.limit),
            lambda value: _records.decode_page(value, _records.decode_meeting, MeetingPage),
            LISTED,
            PROVIDER_REJECTED,
        )

    def get_meeting(self) -> Query[GetMeetingInput, MeetingActivity]:
        """Look up one Close meeting by ID."""
        return _RecordQuery(
            self,
            definitions.GET_MEETING_DEFINITION,
            GetMeetingInput,
            MeetingActivity,
            lambda lookup: _records.record_path(
                "/activity/meeting/", lookup.meeting_id, "acti_", "meetingId is invalid"
            ),
            _records.decode_meeting,
            FOUND,
            NOT_FOUND,
        )

    def delete_lead(self) -> Mutation[DeleteLeadInput, DeletedLead]:
        """Bind the deleteLead Mutation with its manifest retry policy."""
        return _writes.deletion(
            self,
            definitions.DELETE_LEAD_DEFINITION,
            DeleteLeadInput,
            DeletedLead,
            lambda input: input.lead_id,
            "/lead/",
            "lead_",
            "leadId must be a Close lead ID",
            DeletedLead,
        )

    def update_lead(self) -> Mutation[UpdateLeadInput, Lead]:
        """Bind the updateLead Mutation with its manifest retry policy."""
        return _writes.update(
            self,
            definitions.UPDATE_LEAD_DEFINITION,
            UpdateLeadInput,
            Lead,
            lambda input: input.lead_id,
            "/lead/",
            "lead_",
            "leadId and at least one valid replacement field are required",
            _replacement_fields.lead,
            _decode_complete_lead,
        )

    def delete_contact(self) -> Mutation[DeleteContactInput, DeletedContact]:
        """Bind the deleteContact Mutation with its manifest retry policy."""
        return _writes.deletion(
            self,
            definitions.DELETE_CONTACT_DEFINITION,
            DeleteContactInput,
            DeletedContact,
            lambda input: input.contact_id,
            "/contact/",
            "cont_",
            "contactId must be a Close contact ID",
            DeletedContact,
        )

    def update_contact(self) -> Mutation[UpdateContactInput, Contact]:
        """Bind the updateContact Mutation with its manifest retry policy."""
        return _writes.update(
            self,
            definitions.UPDATE_CONTACT_DEFINITION,
            UpdateContactInput,
            Contact,
            lambda input: input.contact_id,
            "/contact/",
            "cont_",
            "contactId and at least one valid replacement field are required",
            _replacement_fields.contact,
            _records.decode_contact,
        )

    def delete_opportunity(self) -> Mutation[DeleteOpportunityInput, DeletedOpportunity]:
        """Bind the deleteOpportunity Mutation with its manifest retry policy."""
        return _writes.deletion(
            self,
            definitions.DELETE_OPPORTUNITY_DEFINITION,
            DeleteOpportunityInput,
            DeletedOpportunity,
            lambda input: input.opportunity_id,
            "/opportunity/",
            "oppo_",
            "opportunityId is invalid",
            DeletedOpportunity,
        )

    def update_opportunity(self) -> Mutation[UpdateOpportunityInput, Opportunity]:
        """Bind the updateOpportunity Mutation with its manifest retry policy."""
        return _writes.update(
            self,
            definitions.UPDATE_OPPORTUNITY_DEFINITION,
            UpdateOpportunityInput,
            Opportunity,
            lambda input: input.opportunity_id,
            "/opportunity/",
            "oppo_",
            "opportunityId and at least one valid field are required",
            _replacement_fields.opportunity,
            _records.decode_opportunity,
        )

    def delete_task(self) -> Mutation[DeleteTaskInput, DeletedTask]:
        """Bind the deleteTask Mutation with its manifest retry policy."""
        return _writes.deletion(
            self,
            definitions.DELETE_TASK_DEFINITION,
            DeleteTaskInput,
            DeletedTask,
            lambda input: input.task_id,
            "/task/",
            "task_",
            "taskId is invalid",
            DeletedTask,
        )

    def update_task(self) -> Mutation[UpdateTaskInput, Task]:
        """Bind the updateTask Mutation with its manifest retry policy."""
        return _writes.update(
            self,
            definitions.UPDATE_TASK_DEFINITION,
            UpdateTaskInput,
            Task,
            lambda input: input.task_id,
            "/task/",
            "task_",
            "taskId and at least one valid field are required",
            _replacement_fields.task,
            _records.decode_task,
        )

    def delete_note(self) -> Mutation[DeleteNoteInput, DeletedNote]:
        """Bind the deleteNote Mutation with its manifest retry policy."""
        return _writes.deletion(
            self,
            definitions.DELETE_NOTE_DEFINITION,
            DeleteNoteInput,
            DeletedNote,
            lambda input: input.note_id,
            "/activity/note/",
            "acti_",
            "noteId is invalid",
            DeletedNote,
        )

    def update_note(self) -> Mutation[UpdateNoteInput, Note]:
        """Bind the updateNote Mutation with its manifest retry policy."""
        return _writes.update(
            self,
            definitions.UPDATE_NOTE_DEFINITION,
            UpdateNoteInput,
            Note,
            lambda input: input.note_id,
            "/activity/note/",
            "acti_",
            "noteId and at least one valid field are required",
            _replacement_fields.note,
            _records.decode_note,
        )

    def delete_call(self) -> Mutation[DeleteCallInput, DeletedCall]:
        """Bind the deleteCall Mutation with its manifest retry policy."""
        return _writes.deletion(
            self,
            definitions.DELETE_CALL_DEFINITION,
            DeleteCallInput,
            DeletedCall,
            lambda input: input.call_id,
            "/activity/call/",
            "acti_",
            "callId is invalid",
            DeletedCall,
        )

    def update_call(self) -> Mutation[UpdateCallInput, CallActivity]:
        """Bind the updateCall Mutation with its manifest retry policy."""
        return _writes.update(
            self,
            definitions.UPDATE_CALL_DEFINITION,
            UpdateCallInput,
            CallActivity,
            lambda input: input.call_id,
            "/activity/call/",
            "acti_",
            "callId and at least one valid field are required",
            _replacement_fields.call,
            _records.decode_call,
        )

    def delete_email(self) -> Mutation[DeleteEmailInput, DeletedEmail]:
        """Bind the deleteEmail Mutation with its manifest retry policy."""
        return _writes.deletion(
            self,
            definitions.DELETE_EMAIL_DEFINITION,
            DeleteEmailInput,
            DeletedEmail,
            lambda input: input.email_id,
            "/activity/email/",
            "acti_",
            "emailId is invalid",
            DeletedEmail,
        )

    def update_email_draft(self) -> Mutation[UpdateEmailDraftInput, EmailActivity]:
        """Bind the updateEmailDraft Mutation with its manifest retry policy."""
        return _writes.update(
            self,
            definitions.UPDATE_EMAIL_DRAFT_DEFINITION,
            UpdateEmailDraftInput,
            EmailActivity,
            lambda input: input.email_id,
            "/activity/email/",
            "acti_",
            "emailId and at least one valid content field are required",
            _replacement_fields.email,
            _records.decode_email,
        )

    def delete_sms(self) -> Mutation[DeleteSMSInput, DeletedSMS]:
        """Bind the deleteSMS Mutation with its manifest retry policy."""
        return _writes.deletion(
            self,
            definitions.DELETE_SMS_DEFINITION,
            DeleteSMSInput,
            DeletedSMS,
            lambda input: input.sms_id,
            "/activity/sms/",
            "acti_",
            "smsId is invalid",
            DeletedSMS,
        )

    def update_sms_draft(self) -> Mutation[UpdateSMSDraftInput, SMSActivity]:
        """Bind the updateSMSDraft Mutation with its manifest retry policy."""
        return _writes.update(
            self,
            definitions.UPDATE_SMS_DRAFT_DEFINITION,
            UpdateSMSDraftInput,
            SMSActivity,
            lambda input: input.sms_id,
            "/activity/sms/",
            "acti_",
            "smsId or text is invalid",
            _replacement_fields.sms,
            _records.decode_sms,
        )

    def delete_meeting(self) -> Mutation[DeleteMeetingInput, DeletedMeeting]:
        """Bind the deleteMeeting Mutation with its manifest retry policy."""
        return _writes.deletion(
            self,
            definitions.DELETE_MEETING_DEFINITION,
            DeleteMeetingInput,
            DeletedMeeting,
            lambda input: input.meeting_id,
            "/activity/meeting/",
            "acti_",
            "meetingId is invalid",
            DeletedMeeting,
        )

    def update_meeting(self) -> Mutation[UpdateMeetingInput, MeetingActivity]:
        """Bind the updateMeeting Mutation with its manifest retry policy."""
        return _writes.update(
            self,
            definitions.UPDATE_MEETING_DEFINITION,
            UpdateMeetingInput,
            MeetingActivity,
            lambda input: input.meeting_id,
            "/activity/meeting/",
            "acti_",
            "meetingId and at least one valid field are required",
            _replacement_fields.meeting,
            _records.decode_meeting,
        )

    def create_lead(self) -> Mutation[CreateLeadInput, Lead]:
        """Bind createLead with bounded sends and read-back on recovery."""
        return LimitedWrite(
            self,
            definitions.CREATE_LEAD_DEFINITION,
            CreateLeadInput,
            Lead,
            "/lead/",
            "lead_",
            "name or description is invalid",
            "created",
            _creation_fields.lead,
            _decode_complete_lead,
        )

    def create_contact(self) -> Mutation[CreateContactInput, Contact]:
        """Bind createContact with bounded sends and read-back on recovery."""
        return LimitedWrite(
            self,
            definitions.CREATE_CONTACT_DEFINITION,
            CreateContactInput,
            Contact,
            "/contact/",
            "cont_",
            "leadId, name, or title is invalid",
            "created",
            _creation_fields.contact,
            _records.decode_contact,
        )

    def create_opportunity(self) -> Mutation[CreateOpportunityInput, Opportunity]:
        """Bind createOpportunity with bounded sends and read-back on recovery."""
        return LimitedWrite(
            self,
            definitions.CREATE_OPPORTUNITY_DEFINITION,
            CreateOpportunityInput,
            Opportunity,
            "/opportunity/",
            "oppo_",
            "leadId, valueCents, statusId, or valuePeriod is invalid",
            "created",
            _creation_fields.opportunity,
            _records.decode_opportunity,
        )

    def create_task(self) -> Mutation[CreateTaskInput, Task]:
        """Bind createTask with bounded sends and read-back on recovery."""
        return LimitedWrite(
            self,
            definitions.CREATE_TASK_DEFINITION,
            CreateTaskInput,
            Task,
            "/task/",
            "task_",
            "leadId, text, assignedTo, or date is invalid",
            "created",
            _creation_fields.task,
            _records.decode_task,
        )

    def create_note(self) -> Mutation[CreateNoteInput, Note]:
        """Bind createNote with bounded sends and read-back on recovery."""
        return LimitedWrite(
            self,
            definitions.CREATE_NOTE_DEFINITION,
            CreateNoteInput,
            Note,
            "/activity/note/",
            "acti_",
            "leadId, note, or title is invalid",
            "created",
            _creation_fields.note,
            _records.decode_note,
        )

    def log_call(self) -> Mutation[LogCallInput, CallActivity]:
        """Bind logCall with bounded sends and read-back on recovery."""
        return LimitedWrite(
            self,
            definitions.LOG_CALL_DEFINITION,
            LogCallInput,
            CallActivity,
            "/activity/call/",
            "acti_",
            "leadId, direction, durationSeconds, phone, or note is invalid",
            "logged",
            _creation_fields.call,
            _records.decode_call,
        )

    def create_email(self) -> Mutation[CreateEmailInput, EmailActivity]:
        """Bind createEmail with bounded sends and read-back on recovery."""
        return LimitedWrite(
            self,
            definitions.CREATE_EMAIL_DEFINITION,
            CreateEmailInput,
            EmailActivity,
            "/activity/email/",
            "acti_",
            "leadId, status, sender, recipients, subject, or bodyText is invalid",
            "created",
            _creation_fields.email,
            _records.decode_email,
        )

    def send_email_draft(self) -> Mutation[SendEmailDraftInput, EmailActivity]:
        """Bind sendEmailDraft with bounded sends and read-back on recovery."""
        return LimitedWrite(
            self,
            definitions.SEND_EMAIL_DRAFT_DEFINITION,
            SendEmailDraftInput,
            EmailActivity,
            "/activity/email/",
            "acti_",
            "emailId is invalid",
            "sent",
            lambda input: {"status": "outbox"},
            _records.decode_email,
            lambda input: input.email_id,
            lambda value: value.status in ("outbox", "sent"),
        )

    def create_sms(self) -> Mutation[CreateSMSInput, SMSActivity]:
        """Bind createSMS with bounded sends and read-back on recovery."""
        return LimitedWrite(
            self,
            definitions.CREATE_SMS_DEFINITION,
            CreateSMSInput,
            SMSActivity,
            "/activity/sms/",
            "acti_",
            "leadId, status, phone numbers, or text is invalid",
            "created",
            _creation_fields.sms,
            _records.decode_sms,
        )

    def send_sms_draft(self) -> Mutation[SendSMSDraftInput, SMSActivity]:
        """Bind sendSMSDraft with bounded sends and read-back on recovery."""
        return LimitedWrite(
            self,
            definitions.SEND_SMS_DRAFT_DEFINITION,
            SendSMSDraftInput,
            SMSActivity,
            "/activity/sms/",
            "acti_",
            "smsId is invalid",
            "sent",
            lambda input: {"status": "outbox"},
            _records.decode_sms,
            lambda input: input.sms_id,
            lambda value: value.status in ("outbox", "sent"),
        )

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    @staticmethod
    def _basic_headers(key: str) -> dict[str, str]:
        if not key or not is_header_safe_credential(key):
            raise ValueError("connection credentials are invalid")
        return {
            "Accept": "application/json",
            "Authorization": "Basic " + base64.b64encode((key + ":").encode()).decode(),
        }

    async def invoke_get(
        self,
        call: Call,
        operation: str,
        path: str,
        empty: Output,
        success: str,
        not_found: str,
        decode: Callable[[Any], Output],
    ) -> QueryAttempt[Output]:
        """Send one GET and classify it exactly like the Go invokeGet helper."""
        try:
            credentials = await self.credentials.resolve(call)
        except (ValueError, LookupError, OSError, ReauthorizationRequiredError):
            return _failed(
                operation, DEFECT, empty, FailureKind.AUTHENTICATION, "connection credentials are unavailable"
            )
        try:
            headers = self._basic_headers(credentials.api_key.reveal())
        except ValueError:
            return _failed(
                operation, DEFECT, empty, FailureKind.AUTHENTICATION, "connection credentials are invalid"
            )
        try:
            request = self.http_client.build_request("GET", self.base_url + path, headers=headers)
        except (httpx.HTTPError, ValueError):
            return _failed(operation, DEFECT, empty, FailureKind.LOCAL_DEFECT, "request cannot be built")
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return _retry(operation, FailureKind.AVAILABILITY, "provider request failed", 0)
        try:
            status = response.status_code
            if status != 200:
                retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
                if status == 429:
                    return _retry(operation, FailureKind.RATE_LIMIT, "provider rate limit", retry_after)
                if status in (408, 409) or status >= 500:
                    return _retry(
                        operation, FailureKind.AVAILABILITY, "provider temporarily unavailable", retry_after
                    )
                if status == 404 and not_found != PROVIDER_REJECTED:
                    return _failed(
                        operation, not_found, empty, FailureKind.NOT_FOUND, "provider resource was not found"
                    )
                if status == 401:
                    return _failed(
                        operation,
                        PROVIDER_REJECTED,
                        empty,
                        FailureKind.AUTHENTICATION,
                        "provider rejected the API key",
                    )
                if status == 403:
                    return _failed(
                        operation,
                        PROVIDER_REJECTED,
                        empty,
                        FailureKind.AUTHORIZATION,
                        "provider denied the request",
                    )
                return _failed(
                    operation,
                    PROVIDER_REJECTED,
                    empty,
                    FailureKind.PROVIDER_REJECTION,
                    f"provider rejected HTTP {status}",
                )
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _failed(
                    operation,
                    INVALID_RESPONSE,
                    empty,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "provider response exceeded configured limit",
                )
            except ProviderTransportError:
                return _retry(operation, FailureKind.AVAILABILITY, "provider response was interrupted", 0)
            try:
                value = decode(json.loads(body, parse_constant=_reject_invalid_json_number))
            except (ValueError, TypeError, UnicodeDecodeError):
                return _failed(
                    operation,
                    INVALID_RESPONSE,
                    empty,
                    FailureKind.PROTOCOL,
                    "provider returned unusable JSON",
                )
            return QueryAttempt.branch_result(success, value, Receipt())
        finally:
            await response.aclose()


Input = TypeVar("Input")


class _RecordQuery(Generic[Input, Output]):
    def __init__(
        self,
        client: Client,
        definition: QueryDefinition,
        input_type: type[Input],
        output_type: Callable[[], Output],
        path: Callable[[Input], str],
        decode: Callable[[Any], Output],
        success: str,
        missing: str,
    ) -> None:
        self.client = client
        self._definition = definition
        self.input_type = input_type
        self.output_type = output_type
        self.path = path
        self.decode = decode
        self.success = success
        self.missing = missing

    def definition(self) -> QueryDefinition:
        return self._definition

    async def invoke(self, call: Call, input: Input) -> QueryAttempt[Output]:
        operation = self._definition.operation.operation_id
        try:
            if not isinstance(input, self.input_type):
                raise ValueError("unexpected Close input type")
            path = self.path(input)
        except ValueError as invalid:
            return _failed(operation, DEFECT, self.output_type(), FailureKind.VALIDATION, str(invalid))
        return await self.client.invoke_get(
            call, operation, path, self.output_type(), self.success, self.missing, self.decode
        )


class ListLeadsOperation:
    """Read one offset page of Close leads."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Close client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return LIST_LEADS_DEFINITION

    async def invoke(self, call: Call, input: ListLeadsInput) -> QueryAttempt[LeadPage]:
        """Validate the page window, read once, then select a branch or safe retry."""
        operation = LIST_LEADS_OPERATION_ID
        if (
            not isinstance(input, ListLeadsInput)
            or type(input.skip) is not int
            or type(input.limit) is not int
            or input.skip < 0
            or not 0 <= input.limit <= 100
        ):
            return _failed(operation, DEFECT, LeadPage(), FailureKind.VALIDATION, "skip or limit is invalid")
        path = f"/lead/?_skip={input.skip}&_limit={input.limit or 100}"
        return await self.client.invoke_get(
            call, operation, path, LeadPage(), LISTED, PROVIDER_REJECTED, _decode_lead_page
        )


class GetLeadOperation:
    """Read one Close lead by ID."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Close client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return GET_LEAD_DEFINITION

    async def invoke(self, call: Call, input: GetLeadInput) -> QueryAttempt[Lead]:
        """Validate the lead ID, read once, then select a branch or safe retry."""
        operation = GET_LEAD_OPERATION_ID
        if not isinstance(input, GetLeadInput) or not _records.has_record_id(input.lead_id, "lead_"):
            return _failed(
                operation, DEFECT, Lead(), FailureKind.VALIDATION, "leadId must be a Close lead ID"
            )
        return await self.client.invoke_get(
            call, operation, "/lead/" + input.lead_id + "/", Lead(), FOUND, NOT_FOUND, _decode_complete_lead
        )


def _reject_invalid_json_number(_token: str) -> None:
    raise ValueError("invalid JSON number")


def _failed(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(
        branch, value, Receipt(), Failure(kind, CONNECTOR_ID, operation, message)
    )


def _retry(operation: str, kind: FailureKind, message: str, after_seconds: float) -> QueryAttempt[Any]:
    return QueryAttempt.retry(Failure(kind, CONNECTOR_ID, operation, message), after_seconds)


def _decode_lead_page(document: Any) -> LeadPage:
    if not isinstance(document, dict):
        raise ValueError
    leads = document.get("data")
    has_more = document.get("has_more")
    if has_more is None:
        has_more = False
    if not isinstance(leads, list) or not isinstance(has_more, bool):
        raise ValueError
    return LeadPage(tuple(_decode_lead(lead) for lead in leads), has_more)


def _decode_complete_lead(document: Any) -> Lead:
    lead = _decode_lead(document)
    if not lead.id or not lead.name:
        raise ValueError
    return lead


def _decode_lead(document: Any) -> Lead:
    if not isinstance(document, dict):
        raise ValueError
    return Lead(_string(document, "id"), _string(document, "name"))


def _string(document: dict[str, Any], name: str) -> str:
    value = document.get(name)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError
    return value


Config.__doc__ = "Close HTTP settings; zero or blank values use manifest defaults."
Credentials.__doc__ = "Close API key, resolved anew for every provider attempt."
