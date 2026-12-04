# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CallActivity, CallPage, Contact, ContactPage, CreateContactInput, CreateEmailInput, CreateLeadInput, CreateNoteInput, CreateOpportunityInput, CreateSMSInput, CreateTaskInput, DeleteCallInput, DeleteContactInput, DeleteEmailInput, DeleteLeadInput, DeleteMeetingInput, DeleteNoteInput, DeleteOpportunityInput, DeleteSMSInput, DeleteTaskInput, DeletedCall, DeletedContact, DeletedEmail, DeletedLead, DeletedMeeting, DeletedNote, DeletedOpportunity, DeletedSMS, DeletedTask, EmailActivity, EmailPage, GetCallInput, GetContactInput, GetEmailInput, GetLeadInput, GetMeetingInput, GetNoteInput, GetOpportunityInput, GetSMSInput, GetTaskInput, Lead, LeadPage, ListCallsInput, ListContactsInput, ListEmailsInput, ListLeadsInput, ListMeetingsInput, ListNotesInput, ListOpportunitiesInput, ListSMSInput, ListTasksInput, LogCallInput, MeetingActivity, MeetingPage, Note, NotePage, Opportunity, OpportunityPage, SMSActivity, SMSPage, SendEmailDraftInput, SendSMSDraftInput, Task, TaskPage, UpdateCallInput, UpdateContactInput, UpdateEmailDraftInput, UpdateLeadInput, UpdateMeetingInput, UpdateNoteInput, UpdateOpportunityInput, UpdateSMSDraftInput, UpdateTaskInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_CONTACT_DEFINITION, CREATE_EMAIL_DEFINITION, CREATE_LEAD_DEFINITION, CREATE_NOTE_DEFINITION, CREATE_OPPORTUNITY_DEFINITION, CREATE_SMS_DEFINITION, CREATE_TASK_DEFINITION, DEFECT, DELETED, DELETE_CALL_DEFINITION, DELETE_CONTACT_DEFINITION, DELETE_EMAIL_DEFINITION, DELETE_LEAD_DEFINITION, DELETE_MEETING_DEFINITION, DELETE_NOTE_DEFINITION, DELETE_OPPORTUNITY_DEFINITION, DELETE_SMS_DEFINITION, DELETE_TASK_DEFINITION, FOUND, GET_CALL_DEFINITION, GET_CONTACT_DEFINITION, GET_EMAIL_DEFINITION, GET_LEAD_DEFINITION, GET_MEETING_DEFINITION, GET_NOTE_DEFINITION, GET_OPPORTUNITY_DEFINITION, GET_SMS_DEFINITION, GET_TASK_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CALLS_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_EMAILS_DEFINITION, LIST_LEADS_DEFINITION, LIST_MEETINGS_DEFINITION, LIST_NOTES_DEFINITION, LIST_OPPORTUNITIES_DEFINITION, LIST_SMS_DEFINITION, LIST_TASKS_DEFINITION, LOGGED, LOG_CALL_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, SEND_EMAIL_DRAFT_DEFINITION, SEND_SMS_DRAFT_DEFINITION, SENT, UNCERTAIN, UPDATED, UPDATE_CALL_DEFINITION, UPDATE_CONTACT_DEFINITION, UPDATE_EMAIL_DRAFT_DEFINITION, UPDATE_LEAD_DEFINITION, UPDATE_MEETING_DEFINITION, UPDATE_NOTE_DEFINITION, UPDATE_OPPORTUNITY_DEFINITION, UPDATE_SMS_DRAFT_DEFINITION, UPDATE_TASK_DEFINITION

def list_leads_listed(value: LeadPage, failure: Failure | None = None) -> Case[LeadPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_leads_listed, '__module__', "dex_connectors.close.closemock")

def list_leads_provider_rejected(value: LeadPage, failure: Failure | None = None) -> Case[LeadPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_leads_provider_rejected, '__module__', "dex_connectors.close.closemock")

def list_leads_invalid_response(value: LeadPage, failure: Failure | None = None) -> Case[LeadPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_leads_invalid_response, '__module__', "dex_connectors.close.closemock")

def list_leads_defect(value: LeadPage, failure: Failure | None = None) -> Case[LeadPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_leads_defect, '__module__', "dex_connectors.close.closemock")

def list_leads_retry(failure: Failure, after_seconds: float = 0) -> Case[LeadPage]:
    return Case.retry(failure, after_seconds)

setattr(list_leads_retry, '__module__', "dex_connectors.close.closemock")

def list_leads_default_answer() -> Case[LeadPage]:
    return Case.branch_result(LISTED, LeadPage(leads=(Lead(id='lead_meridian1', name='Meridian Labs'),), has_more=False))

setattr(list_leads_default_answer, '__module__', "dex_connectors.close.closemock")

def list_leads_invalid_key() -> Case[LeadPage]:
    return Case.branch_result(PROVIDER_REJECTED, LeadPage(), Failure(FailureKind.AUTHENTICATION, CONNECTOR_ID, "listLeads", "Close rejected the token."))

setattr(list_leads_invalid_key, '__module__', "dex_connectors.close.closemock")

def get_lead_found(value: Lead, failure: Failure | None = None) -> Case[Lead]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_lead_found, '__module__', "dex_connectors.close.closemock")

def get_lead_not_found(value: Lead, failure: Failure | None = None) -> Case[Lead]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_lead_not_found, '__module__', "dex_connectors.close.closemock")

def get_lead_provider_rejected(value: Lead, failure: Failure | None = None) -> Case[Lead]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_lead_provider_rejected, '__module__', "dex_connectors.close.closemock")

def get_lead_invalid_response(value: Lead, failure: Failure | None = None) -> Case[Lead]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_lead_invalid_response, '__module__', "dex_connectors.close.closemock")

def get_lead_defect(value: Lead, failure: Failure | None = None) -> Case[Lead]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_lead_defect, '__module__', "dex_connectors.close.closemock")

def get_lead_retry(failure: Failure, after_seconds: float = 0) -> Case[Lead]:
    return Case.retry(failure, after_seconds)

setattr(get_lead_retry, '__module__', "dex_connectors.close.closemock")

def get_lead_default_answer() -> Case[Lead]:
    return Case.branch_result(FOUND, Lead(id='lead_meridian1', name='Meridian Labs'))

setattr(get_lead_default_answer, '__module__', "dex_connectors.close.closemock")

def get_lead_invalid_key() -> Case[Lead]:
    return Case.branch_result(PROVIDER_REJECTED, Lead(), Failure(FailureKind.AUTHENTICATION, CONNECTOR_ID, "getLead", "Close rejected the token."))

setattr(get_lead_invalid_key, '__module__', "dex_connectors.close.closemock")

def list_contacts_listed(value: ContactPage, failure: Failure | None = None) -> Case[ContactPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contacts_listed, '__module__', "dex_connectors.close.closemock")

def list_contacts_provider_rejected(value: ContactPage, failure: Failure | None = None) -> Case[ContactPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contacts_provider_rejected, '__module__', "dex_connectors.close.closemock")

def list_contacts_invalid_response(value: ContactPage, failure: Failure | None = None) -> Case[ContactPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contacts_invalid_response, '__module__', "dex_connectors.close.closemock")

def list_contacts_defect(value: ContactPage, failure: Failure | None = None) -> Case[ContactPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contacts_defect, '__module__', "dex_connectors.close.closemock")

def list_contacts_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contacts_retry, '__module__', "dex_connectors.close.closemock")

def list_contacts_listed_default() -> Case[ContactPage]:
    return Case.branch_result(LISTED, ContactPage(contacts=(Contact(id='cont_meridian1', name='Ada', lead_id='lead_meridian1'),), has_more=False))

setattr(list_contacts_listed_default, '__module__', "dex_connectors.close.closemock")

def get_contact_found(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contact_found, '__module__', "dex_connectors.close.closemock")

def get_contact_not_found(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contact_not_found, '__module__', "dex_connectors.close.closemock")

def get_contact_provider_rejected(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contact_provider_rejected, '__module__', "dex_connectors.close.closemock")

def get_contact_invalid_response(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contact_invalid_response, '__module__', "dex_connectors.close.closemock")

def get_contact_defect(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contact_defect, '__module__', "dex_connectors.close.closemock")

def get_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[Contact]:
    return Case.retry(failure, after_seconds)

setattr(get_contact_retry, '__module__', "dex_connectors.close.closemock")

def get_contact_found_default() -> Case[Contact]:
    return Case.branch_result(FOUND, Contact(id='cont_meridian1', name='Ada', lead_id='lead_meridian1'))

setattr(get_contact_found_default, '__module__', "dex_connectors.close.closemock")

def list_opportunities_listed(value: OpportunityPage, failure: Failure | None = None) -> Case[OpportunityPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_opportunities_listed, '__module__', "dex_connectors.close.closemock")

def list_opportunities_provider_rejected(value: OpportunityPage, failure: Failure | None = None) -> Case[OpportunityPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_opportunities_provider_rejected, '__module__', "dex_connectors.close.closemock")

def list_opportunities_invalid_response(value: OpportunityPage, failure: Failure | None = None) -> Case[OpportunityPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_opportunities_invalid_response, '__module__', "dex_connectors.close.closemock")

def list_opportunities_defect(value: OpportunityPage, failure: Failure | None = None) -> Case[OpportunityPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_opportunities_defect, '__module__', "dex_connectors.close.closemock")

def list_opportunities_retry(failure: Failure, after_seconds: float = 0) -> Case[OpportunityPage]:
    return Case.retry(failure, after_seconds)

setattr(list_opportunities_retry, '__module__', "dex_connectors.close.closemock")

def list_opportunities_listed_default() -> Case[OpportunityPage]:
    return Case.branch_result(LISTED, OpportunityPage(opportunities=(Opportunity(id='oppo_meridian1', lead_id='lead_meridian1', value_cents=50000, status_id='stat_active1'),), has_more=False))

setattr(list_opportunities_listed_default, '__module__', "dex_connectors.close.closemock")

def get_opportunity_found(value: Opportunity, failure: Failure | None = None) -> Case[Opportunity]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_opportunity_found, '__module__', "dex_connectors.close.closemock")

def get_opportunity_not_found(value: Opportunity, failure: Failure | None = None) -> Case[Opportunity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_opportunity_not_found, '__module__', "dex_connectors.close.closemock")

def get_opportunity_provider_rejected(value: Opportunity, failure: Failure | None = None) -> Case[Opportunity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_opportunity_provider_rejected, '__module__', "dex_connectors.close.closemock")

def get_opportunity_invalid_response(value: Opportunity, failure: Failure | None = None) -> Case[Opportunity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_opportunity_invalid_response, '__module__', "dex_connectors.close.closemock")

def get_opportunity_defect(value: Opportunity, failure: Failure | None = None) -> Case[Opportunity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_opportunity_defect, '__module__', "dex_connectors.close.closemock")

def get_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[Opportunity]:
    return Case.retry(failure, after_seconds)

setattr(get_opportunity_retry, '__module__', "dex_connectors.close.closemock")

def get_opportunity_found_default() -> Case[Opportunity]:
    return Case.branch_result(FOUND, Opportunity(id='oppo_meridian1', lead_id='lead_meridian1', value_cents=50000, status_id='stat_active1'))

setattr(get_opportunity_found_default, '__module__', "dex_connectors.close.closemock")

def list_tasks_listed(value: TaskPage, failure: Failure | None = None) -> Case[TaskPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_tasks_listed, '__module__', "dex_connectors.close.closemock")

def list_tasks_provider_rejected(value: TaskPage, failure: Failure | None = None) -> Case[TaskPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_tasks_provider_rejected, '__module__', "dex_connectors.close.closemock")

def list_tasks_invalid_response(value: TaskPage, failure: Failure | None = None) -> Case[TaskPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_tasks_invalid_response, '__module__', "dex_connectors.close.closemock")

def list_tasks_defect(value: TaskPage, failure: Failure | None = None) -> Case[TaskPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_tasks_defect, '__module__', "dex_connectors.close.closemock")

def list_tasks_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskPage]:
    return Case.retry(failure, after_seconds)

setattr(list_tasks_retry, '__module__', "dex_connectors.close.closemock")

def list_tasks_listed_default() -> Case[TaskPage]:
    return Case.branch_result(LISTED, TaskPage(tasks=(Task(id='task_meridian1', lead_id='lead_meridian1', text='Review proposal', is_complete=False),), has_more=False))

setattr(list_tasks_listed_default, '__module__', "dex_connectors.close.closemock")

def get_task_found(value: Task, failure: Failure | None = None) -> Case[Task]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_task_found, '__module__', "dex_connectors.close.closemock")

def get_task_not_found(value: Task, failure: Failure | None = None) -> Case[Task]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_task_not_found, '__module__', "dex_connectors.close.closemock")

def get_task_provider_rejected(value: Task, failure: Failure | None = None) -> Case[Task]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_task_provider_rejected, '__module__', "dex_connectors.close.closemock")

def get_task_invalid_response(value: Task, failure: Failure | None = None) -> Case[Task]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_task_invalid_response, '__module__', "dex_connectors.close.closemock")

def get_task_defect(value: Task, failure: Failure | None = None) -> Case[Task]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_task_defect, '__module__', "dex_connectors.close.closemock")

def get_task_retry(failure: Failure, after_seconds: float = 0) -> Case[Task]:
    return Case.retry(failure, after_seconds)

setattr(get_task_retry, '__module__', "dex_connectors.close.closemock")

def get_task_found_default() -> Case[Task]:
    return Case.branch_result(FOUND, Task(id='task_meridian1', lead_id='lead_meridian1', text='Review proposal', is_complete=False))

setattr(get_task_found_default, '__module__', "dex_connectors.close.closemock")

def list_notes_listed(value: NotePage, failure: Failure | None = None) -> Case[NotePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_notes_listed, '__module__', "dex_connectors.close.closemock")

def list_notes_provider_rejected(value: NotePage, failure: Failure | None = None) -> Case[NotePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_notes_provider_rejected, '__module__', "dex_connectors.close.closemock")

def list_notes_invalid_response(value: NotePage, failure: Failure | None = None) -> Case[NotePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_notes_invalid_response, '__module__', "dex_connectors.close.closemock")

def list_notes_defect(value: NotePage, failure: Failure | None = None) -> Case[NotePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_notes_defect, '__module__', "dex_connectors.close.closemock")

def list_notes_retry(failure: Failure, after_seconds: float = 0) -> Case[NotePage]:
    return Case.retry(failure, after_seconds)

setattr(list_notes_retry, '__module__', "dex_connectors.close.closemock")

def list_notes_listed_default() -> Case[NotePage]:
    return Case.branch_result(LISTED, NotePage(notes=(Note(id='acti_meridian1', lead_id='lead_meridian1', note='Proposal reviewed', pinned=False),), has_more=False))

setattr(list_notes_listed_default, '__module__', "dex_connectors.close.closemock")

def get_note_found(value: Note, failure: Failure | None = None) -> Case[Note]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_note_found, '__module__', "dex_connectors.close.closemock")

def get_note_not_found(value: Note, failure: Failure | None = None) -> Case[Note]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_note_not_found, '__module__', "dex_connectors.close.closemock")

def get_note_provider_rejected(value: Note, failure: Failure | None = None) -> Case[Note]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_note_provider_rejected, '__module__', "dex_connectors.close.closemock")

def get_note_invalid_response(value: Note, failure: Failure | None = None) -> Case[Note]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_note_invalid_response, '__module__', "dex_connectors.close.closemock")

def get_note_defect(value: Note, failure: Failure | None = None) -> Case[Note]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_note_defect, '__module__', "dex_connectors.close.closemock")

def get_note_retry(failure: Failure, after_seconds: float = 0) -> Case[Note]:
    return Case.retry(failure, after_seconds)

setattr(get_note_retry, '__module__', "dex_connectors.close.closemock")

def get_note_found_default() -> Case[Note]:
    return Case.branch_result(FOUND, Note(id='acti_meridian1', lead_id='lead_meridian1', note='Proposal reviewed', pinned=False))

setattr(get_note_found_default, '__module__', "dex_connectors.close.closemock")

def list_calls_listed(value: CallPage, failure: Failure | None = None) -> Case[CallPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_calls_listed, '__module__', "dex_connectors.close.closemock")

def list_calls_provider_rejected(value: CallPage, failure: Failure | None = None) -> Case[CallPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_calls_provider_rejected, '__module__', "dex_connectors.close.closemock")

def list_calls_invalid_response(value: CallPage, failure: Failure | None = None) -> Case[CallPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_calls_invalid_response, '__module__', "dex_connectors.close.closemock")

def list_calls_defect(value: CallPage, failure: Failure | None = None) -> Case[CallPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_calls_defect, '__module__', "dex_connectors.close.closemock")

def list_calls_retry(failure: Failure, after_seconds: float = 0) -> Case[CallPage]:
    return Case.retry(failure, after_seconds)

setattr(list_calls_retry, '__module__', "dex_connectors.close.closemock")

def list_calls_listed_default() -> Case[CallPage]:
    return Case.branch_result(LISTED, CallPage(calls=(CallActivity(id='acti_call_meridian1', lead_id='lead_meridian1', direction='outbound', status='completed', duration_seconds=120),), has_more=False))

setattr(list_calls_listed_default, '__module__', "dex_connectors.close.closemock")

def get_call_found(value: CallActivity, failure: Failure | None = None) -> Case[CallActivity]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_call_found, '__module__', "dex_connectors.close.closemock")

def get_call_not_found(value: CallActivity, failure: Failure | None = None) -> Case[CallActivity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_call_not_found, '__module__', "dex_connectors.close.closemock")

def get_call_provider_rejected(value: CallActivity, failure: Failure | None = None) -> Case[CallActivity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_call_provider_rejected, '__module__', "dex_connectors.close.closemock")

def get_call_invalid_response(value: CallActivity, failure: Failure | None = None) -> Case[CallActivity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_call_invalid_response, '__module__', "dex_connectors.close.closemock")

def get_call_defect(value: CallActivity, failure: Failure | None = None) -> Case[CallActivity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_call_defect, '__module__', "dex_connectors.close.closemock")

def get_call_retry(failure: Failure, after_seconds: float = 0) -> Case[CallActivity]:
    return Case.retry(failure, after_seconds)

setattr(get_call_retry, '__module__', "dex_connectors.close.closemock")

def get_call_found_default() -> Case[CallActivity]:
    return Case.branch_result(FOUND, CallActivity(id='acti_call_meridian1', lead_id='lead_meridian1', direction='outbound', status='completed', duration_seconds=120))

setattr(get_call_found_default, '__module__', "dex_connectors.close.closemock")

def list_emails_listed(value: EmailPage, failure: Failure | None = None) -> Case[EmailPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_emails_listed, '__module__', "dex_connectors.close.closemock")

def list_emails_provider_rejected(value: EmailPage, failure: Failure | None = None) -> Case[EmailPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_emails_provider_rejected, '__module__', "dex_connectors.close.closemock")

def list_emails_invalid_response(value: EmailPage, failure: Failure | None = None) -> Case[EmailPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_emails_invalid_response, '__module__', "dex_connectors.close.closemock")

def list_emails_defect(value: EmailPage, failure: Failure | None = None) -> Case[EmailPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_emails_defect, '__module__', "dex_connectors.close.closemock")

def list_emails_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailPage]:
    return Case.retry(failure, after_seconds)

setattr(list_emails_retry, '__module__', "dex_connectors.close.closemock")

def list_emails_listed_default() -> Case[EmailPage]:
    return Case.branch_result(LISTED, EmailPage(emails=(EmailActivity(id='acti_email_meridian1', lead_id='lead_meridian1', status='draft', subject='Follow-up'),), has_more=False))

setattr(list_emails_listed_default, '__module__', "dex_connectors.close.closemock")

def get_email_found(value: EmailActivity, failure: Failure | None = None) -> Case[EmailActivity]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_email_found, '__module__', "dex_connectors.close.closemock")

def get_email_not_found(value: EmailActivity, failure: Failure | None = None) -> Case[EmailActivity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_email_not_found, '__module__', "dex_connectors.close.closemock")

def get_email_provider_rejected(value: EmailActivity, failure: Failure | None = None) -> Case[EmailActivity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_email_provider_rejected, '__module__', "dex_connectors.close.closemock")

def get_email_invalid_response(value: EmailActivity, failure: Failure | None = None) -> Case[EmailActivity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_email_invalid_response, '__module__', "dex_connectors.close.closemock")

def get_email_defect(value: EmailActivity, failure: Failure | None = None) -> Case[EmailActivity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_email_defect, '__module__', "dex_connectors.close.closemock")

def get_email_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailActivity]:
    return Case.retry(failure, after_seconds)

setattr(get_email_retry, '__module__', "dex_connectors.close.closemock")

def get_email_found_default() -> Case[EmailActivity]:
    return Case.branch_result(FOUND, EmailActivity(id='acti_email_meridian1', lead_id='lead_meridian1', status='draft', subject='Follow-up'))

setattr(get_email_found_default, '__module__', "dex_connectors.close.closemock")

def list_sms_listed(value: SMSPage, failure: Failure | None = None) -> Case[SMSPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_sms_listed, '__module__', "dex_connectors.close.closemock")

def list_sms_provider_rejected(value: SMSPage, failure: Failure | None = None) -> Case[SMSPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_sms_provider_rejected, '__module__', "dex_connectors.close.closemock")

def list_sms_invalid_response(value: SMSPage, failure: Failure | None = None) -> Case[SMSPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_sms_invalid_response, '__module__', "dex_connectors.close.closemock")

def list_sms_defect(value: SMSPage, failure: Failure | None = None) -> Case[SMSPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_sms_defect, '__module__', "dex_connectors.close.closemock")

def list_sms_retry(failure: Failure, after_seconds: float = 0) -> Case[SMSPage]:
    return Case.retry(failure, after_seconds)

setattr(list_sms_retry, '__module__', "dex_connectors.close.closemock")

def list_sms_listed_default() -> Case[SMSPage]:
    return Case.branch_result(LISTED, SMSPage(messages=(SMSActivity(id='acti_sms_meridian1', lead_id='lead_meridian1', status='draft', text='Hello'),), has_more=False))

setattr(list_sms_listed_default, '__module__', "dex_connectors.close.closemock")

def get_sms_found(value: SMSActivity, failure: Failure | None = None) -> Case[SMSActivity]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_sms_found, '__module__', "dex_connectors.close.closemock")

def get_sms_not_found(value: SMSActivity, failure: Failure | None = None) -> Case[SMSActivity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_sms_not_found, '__module__', "dex_connectors.close.closemock")

def get_sms_provider_rejected(value: SMSActivity, failure: Failure | None = None) -> Case[SMSActivity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_sms_provider_rejected, '__module__', "dex_connectors.close.closemock")

def get_sms_invalid_response(value: SMSActivity, failure: Failure | None = None) -> Case[SMSActivity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_sms_invalid_response, '__module__', "dex_connectors.close.closemock")

def get_sms_defect(value: SMSActivity, failure: Failure | None = None) -> Case[SMSActivity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_sms_defect, '__module__', "dex_connectors.close.closemock")

def get_sms_retry(failure: Failure, after_seconds: float = 0) -> Case[SMSActivity]:
    return Case.retry(failure, after_seconds)

setattr(get_sms_retry, '__module__', "dex_connectors.close.closemock")

def get_sms_found_default() -> Case[SMSActivity]:
    return Case.branch_result(FOUND, SMSActivity(id='acti_sms_meridian1', lead_id='lead_meridian1', status='draft', text='Hello'))

setattr(get_sms_found_default, '__module__', "dex_connectors.close.closemock")

def list_meetings_listed(value: MeetingPage, failure: Failure | None = None) -> Case[MeetingPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_meetings_listed, '__module__', "dex_connectors.close.closemock")

def list_meetings_provider_rejected(value: MeetingPage, failure: Failure | None = None) -> Case[MeetingPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_meetings_provider_rejected, '__module__', "dex_connectors.close.closemock")

def list_meetings_invalid_response(value: MeetingPage, failure: Failure | None = None) -> Case[MeetingPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_meetings_invalid_response, '__module__', "dex_connectors.close.closemock")

def list_meetings_defect(value: MeetingPage, failure: Failure | None = None) -> Case[MeetingPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_meetings_defect, '__module__', "dex_connectors.close.closemock")

def list_meetings_retry(failure: Failure, after_seconds: float = 0) -> Case[MeetingPage]:
    return Case.retry(failure, after_seconds)

setattr(list_meetings_retry, '__module__', "dex_connectors.close.closemock")

def list_meetings_listed_default() -> Case[MeetingPage]:
    return Case.branch_result(LISTED, MeetingPage(meetings=(MeetingActivity(id='acti_meeting_meridian1', lead_id='lead_meridian1', title='Review', status='completed'),), has_more=False))

setattr(list_meetings_listed_default, '__module__', "dex_connectors.close.closemock")

def get_meeting_found(value: MeetingActivity, failure: Failure | None = None) -> Case[MeetingActivity]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_meeting_found, '__module__', "dex_connectors.close.closemock")

def get_meeting_not_found(value: MeetingActivity, failure: Failure | None = None) -> Case[MeetingActivity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_meeting_not_found, '__module__', "dex_connectors.close.closemock")

def get_meeting_provider_rejected(value: MeetingActivity, failure: Failure | None = None) -> Case[MeetingActivity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_meeting_provider_rejected, '__module__', "dex_connectors.close.closemock")

def get_meeting_invalid_response(value: MeetingActivity, failure: Failure | None = None) -> Case[MeetingActivity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_meeting_invalid_response, '__module__', "dex_connectors.close.closemock")

def get_meeting_defect(value: MeetingActivity, failure: Failure | None = None) -> Case[MeetingActivity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_meeting_defect, '__module__', "dex_connectors.close.closemock")

def get_meeting_retry(failure: Failure, after_seconds: float = 0) -> Case[MeetingActivity]:
    return Case.retry(failure, after_seconds)

setattr(get_meeting_retry, '__module__', "dex_connectors.close.closemock")

def get_meeting_found_default() -> Case[MeetingActivity]:
    return Case.branch_result(FOUND, MeetingActivity(id='acti_meeting_meridian1', lead_id='lead_meridian1', title='Review', status='completed'))

setattr(get_meeting_found_default, '__module__', "dex_connectors.close.closemock")

def delete_lead_deleted(value: DeletedLead, failure: Failure | None = None) -> Case[DeletedLead]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_lead_deleted, '__module__', "dex_connectors.close.closemock")

def delete_lead_provider_rejected(value: DeletedLead, failure: Failure | None = None) -> Case[DeletedLead]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_lead_provider_rejected, '__module__', "dex_connectors.close.closemock")

def delete_lead_invalid_response(value: DeletedLead, failure: Failure | None = None) -> Case[DeletedLead]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_lead_invalid_response, '__module__', "dex_connectors.close.closemock")

def delete_lead_defect(value: DeletedLead, failure: Failure | None = None) -> Case[DeletedLead]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_lead_defect, '__module__', "dex_connectors.close.closemock")

def delete_lead_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedLead]:
    return Case.retry(failure, after_seconds)

setattr(delete_lead_retry, '__module__', "dex_connectors.close.closemock")

def delete_lead_deleted_default() -> Case[DeletedLead]:
    return Case.branch_result(DELETED, DeletedLead(lead_id='lead_meridian1'))

setattr(delete_lead_deleted_default, '__module__', "dex_connectors.close.closemock")

def update_lead_updated(value: Lead, failure: Failure | None = None) -> Case[Lead]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_lead_updated, '__module__', "dex_connectors.close.closemock")

def update_lead_not_found(value: Lead, failure: Failure | None = None) -> Case[Lead]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_lead_not_found, '__module__', "dex_connectors.close.closemock")

def update_lead_provider_rejected(value: Lead, failure: Failure | None = None) -> Case[Lead]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_lead_provider_rejected, '__module__', "dex_connectors.close.closemock")

def update_lead_invalid_response(value: Lead, failure: Failure | None = None) -> Case[Lead]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_lead_invalid_response, '__module__', "dex_connectors.close.closemock")

def update_lead_defect(value: Lead, failure: Failure | None = None) -> Case[Lead]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_lead_defect, '__module__', "dex_connectors.close.closemock")

def update_lead_retry(failure: Failure, after_seconds: float = 0) -> Case[Lead]:
    return Case.retry(failure, after_seconds)

setattr(update_lead_retry, '__module__', "dex_connectors.close.closemock")

def update_lead_updated_default() -> Case[Lead]:
    return Case.branch_result(UPDATED, Lead(id='lead_meridian1', name='Meridian Research'))

setattr(update_lead_updated_default, '__module__', "dex_connectors.close.closemock")

def delete_contact_deleted(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_contact_deleted, '__module__', "dex_connectors.close.closemock")

def delete_contact_provider_rejected(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_contact_provider_rejected, '__module__', "dex_connectors.close.closemock")

def delete_contact_invalid_response(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_contact_invalid_response, '__module__', "dex_connectors.close.closemock")

def delete_contact_defect(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_contact_defect, '__module__', "dex_connectors.close.closemock")

def delete_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedContact]:
    return Case.retry(failure, after_seconds)

setattr(delete_contact_retry, '__module__', "dex_connectors.close.closemock")

def delete_contact_deleted_default() -> Case[DeletedContact]:
    return Case.branch_result(DELETED, DeletedContact(contact_id='cont_meridian1'))

setattr(delete_contact_deleted_default, '__module__', "dex_connectors.close.closemock")

def update_contact_updated(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_contact_updated, '__module__', "dex_connectors.close.closemock")

def update_contact_not_found(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_contact_not_found, '__module__', "dex_connectors.close.closemock")

def update_contact_provider_rejected(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_contact_provider_rejected, '__module__', "dex_connectors.close.closemock")

def update_contact_invalid_response(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_contact_invalid_response, '__module__', "dex_connectors.close.closemock")

def update_contact_defect(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_contact_defect, '__module__', "dex_connectors.close.closemock")

def update_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[Contact]:
    return Case.retry(failure, after_seconds)

setattr(update_contact_retry, '__module__', "dex_connectors.close.closemock")

def update_contact_updated_default() -> Case[Contact]:
    return Case.branch_result(UPDATED, Contact(id='cont_meridian1', name='Ada', lead_id='lead_meridian1'))

setattr(update_contact_updated_default, '__module__', "dex_connectors.close.closemock")

def delete_opportunity_deleted(value: DeletedOpportunity, failure: Failure | None = None) -> Case[DeletedOpportunity]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_opportunity_deleted, '__module__', "dex_connectors.close.closemock")

def delete_opportunity_provider_rejected(value: DeletedOpportunity, failure: Failure | None = None) -> Case[DeletedOpportunity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_opportunity_provider_rejected, '__module__', "dex_connectors.close.closemock")

def delete_opportunity_invalid_response(value: DeletedOpportunity, failure: Failure | None = None) -> Case[DeletedOpportunity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_opportunity_invalid_response, '__module__', "dex_connectors.close.closemock")

def delete_opportunity_defect(value: DeletedOpportunity, failure: Failure | None = None) -> Case[DeletedOpportunity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_opportunity_defect, '__module__', "dex_connectors.close.closemock")

def delete_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedOpportunity]:
    return Case.retry(failure, after_seconds)

setattr(delete_opportunity_retry, '__module__', "dex_connectors.close.closemock")

def delete_opportunity_deleted_default() -> Case[DeletedOpportunity]:
    return Case.branch_result(DELETED, DeletedOpportunity(opportunity_id='oppo_meridian1'))

setattr(delete_opportunity_deleted_default, '__module__', "dex_connectors.close.closemock")

def update_opportunity_updated(value: Opportunity, failure: Failure | None = None) -> Case[Opportunity]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_opportunity_updated, '__module__', "dex_connectors.close.closemock")

def update_opportunity_not_found(value: Opportunity, failure: Failure | None = None) -> Case[Opportunity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_opportunity_not_found, '__module__', "dex_connectors.close.closemock")

def update_opportunity_provider_rejected(value: Opportunity, failure: Failure | None = None) -> Case[Opportunity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_opportunity_provider_rejected, '__module__', "dex_connectors.close.closemock")

def update_opportunity_invalid_response(value: Opportunity, failure: Failure | None = None) -> Case[Opportunity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_opportunity_invalid_response, '__module__', "dex_connectors.close.closemock")

def update_opportunity_defect(value: Opportunity, failure: Failure | None = None) -> Case[Opportunity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_opportunity_defect, '__module__', "dex_connectors.close.closemock")

def update_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[Opportunity]:
    return Case.retry(failure, after_seconds)

setattr(update_opportunity_retry, '__module__', "dex_connectors.close.closemock")

def update_opportunity_updated_default() -> Case[Opportunity]:
    return Case.branch_result(UPDATED, Opportunity(id='oppo_meridian1', lead_id='lead_meridian1', value_cents=60000, status_id='stat_active1'))

setattr(update_opportunity_updated_default, '__module__', "dex_connectors.close.closemock")

def delete_task_deleted(value: DeletedTask, failure: Failure | None = None) -> Case[DeletedTask]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_task_deleted, '__module__', "dex_connectors.close.closemock")

def delete_task_provider_rejected(value: DeletedTask, failure: Failure | None = None) -> Case[DeletedTask]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_task_provider_rejected, '__module__', "dex_connectors.close.closemock")

def delete_task_invalid_response(value: DeletedTask, failure: Failure | None = None) -> Case[DeletedTask]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_task_invalid_response, '__module__', "dex_connectors.close.closemock")

def delete_task_defect(value: DeletedTask, failure: Failure | None = None) -> Case[DeletedTask]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_task_defect, '__module__', "dex_connectors.close.closemock")

def delete_task_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedTask]:
    return Case.retry(failure, after_seconds)

setattr(delete_task_retry, '__module__', "dex_connectors.close.closemock")

def delete_task_deleted_default() -> Case[DeletedTask]:
    return Case.branch_result(DELETED, DeletedTask(task_id='task_meridian1'))

setattr(delete_task_deleted_default, '__module__', "dex_connectors.close.closemock")

def update_task_updated(value: Task, failure: Failure | None = None) -> Case[Task]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_task_updated, '__module__', "dex_connectors.close.closemock")

def update_task_not_found(value: Task, failure: Failure | None = None) -> Case[Task]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_task_not_found, '__module__', "dex_connectors.close.closemock")

def update_task_provider_rejected(value: Task, failure: Failure | None = None) -> Case[Task]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_task_provider_rejected, '__module__', "dex_connectors.close.closemock")

def update_task_invalid_response(value: Task, failure: Failure | None = None) -> Case[Task]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_task_invalid_response, '__module__', "dex_connectors.close.closemock")

def update_task_defect(value: Task, failure: Failure | None = None) -> Case[Task]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_task_defect, '__module__', "dex_connectors.close.closemock")

def update_task_retry(failure: Failure, after_seconds: float = 0) -> Case[Task]:
    return Case.retry(failure, after_seconds)

setattr(update_task_retry, '__module__', "dex_connectors.close.closemock")

def update_task_updated_default() -> Case[Task]:
    return Case.branch_result(UPDATED, Task(id='task_meridian1', lead_id='lead_meridian1', text='Review proposal', is_complete=True))

setattr(update_task_updated_default, '__module__', "dex_connectors.close.closemock")

def delete_note_deleted(value: DeletedNote, failure: Failure | None = None) -> Case[DeletedNote]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_note_deleted, '__module__', "dex_connectors.close.closemock")

def delete_note_provider_rejected(value: DeletedNote, failure: Failure | None = None) -> Case[DeletedNote]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_note_provider_rejected, '__module__', "dex_connectors.close.closemock")

def delete_note_invalid_response(value: DeletedNote, failure: Failure | None = None) -> Case[DeletedNote]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_note_invalid_response, '__module__', "dex_connectors.close.closemock")

def delete_note_defect(value: DeletedNote, failure: Failure | None = None) -> Case[DeletedNote]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_note_defect, '__module__', "dex_connectors.close.closemock")

def delete_note_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedNote]:
    return Case.retry(failure, after_seconds)

setattr(delete_note_retry, '__module__', "dex_connectors.close.closemock")

def delete_note_deleted_default() -> Case[DeletedNote]:
    return Case.branch_result(DELETED, DeletedNote(note_id='acti_meridian1'))

setattr(delete_note_deleted_default, '__module__', "dex_connectors.close.closemock")

def update_note_updated(value: Note, failure: Failure | None = None) -> Case[Note]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_note_updated, '__module__', "dex_connectors.close.closemock")

def update_note_not_found(value: Note, failure: Failure | None = None) -> Case[Note]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_note_not_found, '__module__', "dex_connectors.close.closemock")

def update_note_provider_rejected(value: Note, failure: Failure | None = None) -> Case[Note]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_note_provider_rejected, '__module__', "dex_connectors.close.closemock")

def update_note_invalid_response(value: Note, failure: Failure | None = None) -> Case[Note]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_note_invalid_response, '__module__', "dex_connectors.close.closemock")

def update_note_defect(value: Note, failure: Failure | None = None) -> Case[Note]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_note_defect, '__module__', "dex_connectors.close.closemock")

def update_note_retry(failure: Failure, after_seconds: float = 0) -> Case[Note]:
    return Case.retry(failure, after_seconds)

setattr(update_note_retry, '__module__', "dex_connectors.close.closemock")

def update_note_updated_default() -> Case[Note]:
    return Case.branch_result(UPDATED, Note(id='acti_meridian1', lead_id='lead_meridian1', note='Proposal reviewed', pinned=True))

setattr(update_note_updated_default, '__module__', "dex_connectors.close.closemock")

def delete_call_deleted(value: DeletedCall, failure: Failure | None = None) -> Case[DeletedCall]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_call_deleted, '__module__', "dex_connectors.close.closemock")

def delete_call_provider_rejected(value: DeletedCall, failure: Failure | None = None) -> Case[DeletedCall]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_call_provider_rejected, '__module__', "dex_connectors.close.closemock")

def delete_call_invalid_response(value: DeletedCall, failure: Failure | None = None) -> Case[DeletedCall]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_call_invalid_response, '__module__', "dex_connectors.close.closemock")

def delete_call_defect(value: DeletedCall, failure: Failure | None = None) -> Case[DeletedCall]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_call_defect, '__module__', "dex_connectors.close.closemock")

def delete_call_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedCall]:
    return Case.retry(failure, after_seconds)

setattr(delete_call_retry, '__module__', "dex_connectors.close.closemock")

def delete_call_deleted_default() -> Case[DeletedCall]:
    return Case.branch_result(DELETED, DeletedCall(call_id='acti_call_meridian1'))

setattr(delete_call_deleted_default, '__module__', "dex_connectors.close.closemock")

def update_call_updated(value: CallActivity, failure: Failure | None = None) -> Case[CallActivity]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_call_updated, '__module__', "dex_connectors.close.closemock")

def update_call_not_found(value: CallActivity, failure: Failure | None = None) -> Case[CallActivity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_call_not_found, '__module__', "dex_connectors.close.closemock")

def update_call_provider_rejected(value: CallActivity, failure: Failure | None = None) -> Case[CallActivity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_call_provider_rejected, '__module__', "dex_connectors.close.closemock")

def update_call_invalid_response(value: CallActivity, failure: Failure | None = None) -> Case[CallActivity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_call_invalid_response, '__module__', "dex_connectors.close.closemock")

def update_call_defect(value: CallActivity, failure: Failure | None = None) -> Case[CallActivity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_call_defect, '__module__', "dex_connectors.close.closemock")

def update_call_retry(failure: Failure, after_seconds: float = 0) -> Case[CallActivity]:
    return Case.retry(failure, after_seconds)

setattr(update_call_retry, '__module__', "dex_connectors.close.closemock")

def update_call_updated_default() -> Case[CallActivity]:
    return Case.branch_result(UPDATED, CallActivity(id='acti_call_meridian1', lead_id='lead_meridian1', direction='outbound', status='completed', duration_seconds=120, note='Follow-up agreed'))

setattr(update_call_updated_default, '__module__', "dex_connectors.close.closemock")

def delete_email_deleted(value: DeletedEmail, failure: Failure | None = None) -> Case[DeletedEmail]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_email_deleted, '__module__', "dex_connectors.close.closemock")

def delete_email_provider_rejected(value: DeletedEmail, failure: Failure | None = None) -> Case[DeletedEmail]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_email_provider_rejected, '__module__', "dex_connectors.close.closemock")

def delete_email_invalid_response(value: DeletedEmail, failure: Failure | None = None) -> Case[DeletedEmail]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_email_invalid_response, '__module__', "dex_connectors.close.closemock")

def delete_email_defect(value: DeletedEmail, failure: Failure | None = None) -> Case[DeletedEmail]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_email_defect, '__module__', "dex_connectors.close.closemock")

def delete_email_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedEmail]:
    return Case.retry(failure, after_seconds)

setattr(delete_email_retry, '__module__', "dex_connectors.close.closemock")

def delete_email_deleted_default() -> Case[DeletedEmail]:
    return Case.branch_result(DELETED, DeletedEmail(email_id='acti_email_meridian1'))

setattr(delete_email_deleted_default, '__module__', "dex_connectors.close.closemock")

def update_email_draft_updated(value: EmailActivity, failure: Failure | None = None) -> Case[EmailActivity]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_email_draft_updated, '__module__', "dex_connectors.close.closemock")

def update_email_draft_not_found(value: EmailActivity, failure: Failure | None = None) -> Case[EmailActivity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_email_draft_not_found, '__module__', "dex_connectors.close.closemock")

def update_email_draft_provider_rejected(value: EmailActivity, failure: Failure | None = None) -> Case[EmailActivity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_email_draft_provider_rejected, '__module__', "dex_connectors.close.closemock")

def update_email_draft_invalid_response(value: EmailActivity, failure: Failure | None = None) -> Case[EmailActivity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_email_draft_invalid_response, '__module__', "dex_connectors.close.closemock")

def update_email_draft_defect(value: EmailActivity, failure: Failure | None = None) -> Case[EmailActivity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_email_draft_defect, '__module__', "dex_connectors.close.closemock")

def update_email_draft_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailActivity]:
    return Case.retry(failure, after_seconds)

setattr(update_email_draft_retry, '__module__', "dex_connectors.close.closemock")

def update_email_draft_updated_default() -> Case[EmailActivity]:
    return Case.branch_result(UPDATED, EmailActivity(id='acti_email_meridian1', lead_id='lead_meridian1', status='draft', subject='Updated'))

setattr(update_email_draft_updated_default, '__module__', "dex_connectors.close.closemock")

def delete_sms_deleted(value: DeletedSMS, failure: Failure | None = None) -> Case[DeletedSMS]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_sms_deleted, '__module__', "dex_connectors.close.closemock")

def delete_sms_provider_rejected(value: DeletedSMS, failure: Failure | None = None) -> Case[DeletedSMS]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_sms_provider_rejected, '__module__', "dex_connectors.close.closemock")

def delete_sms_invalid_response(value: DeletedSMS, failure: Failure | None = None) -> Case[DeletedSMS]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_sms_invalid_response, '__module__', "dex_connectors.close.closemock")

def delete_sms_defect(value: DeletedSMS, failure: Failure | None = None) -> Case[DeletedSMS]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_sms_defect, '__module__', "dex_connectors.close.closemock")

def delete_sms_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedSMS]:
    return Case.retry(failure, after_seconds)

setattr(delete_sms_retry, '__module__', "dex_connectors.close.closemock")

def delete_sms_deleted_default() -> Case[DeletedSMS]:
    return Case.branch_result(DELETED, DeletedSMS(sms_id='acti_sms_meridian1'))

setattr(delete_sms_deleted_default, '__module__', "dex_connectors.close.closemock")

def update_sms_draft_updated(value: SMSActivity, failure: Failure | None = None) -> Case[SMSActivity]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_sms_draft_updated, '__module__', "dex_connectors.close.closemock")

def update_sms_draft_not_found(value: SMSActivity, failure: Failure | None = None) -> Case[SMSActivity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_sms_draft_not_found, '__module__', "dex_connectors.close.closemock")

def update_sms_draft_provider_rejected(value: SMSActivity, failure: Failure | None = None) -> Case[SMSActivity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_sms_draft_provider_rejected, '__module__', "dex_connectors.close.closemock")

def update_sms_draft_invalid_response(value: SMSActivity, failure: Failure | None = None) -> Case[SMSActivity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_sms_draft_invalid_response, '__module__', "dex_connectors.close.closemock")

def update_sms_draft_defect(value: SMSActivity, failure: Failure | None = None) -> Case[SMSActivity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_sms_draft_defect, '__module__', "dex_connectors.close.closemock")

def update_sms_draft_retry(failure: Failure, after_seconds: float = 0) -> Case[SMSActivity]:
    return Case.retry(failure, after_seconds)

setattr(update_sms_draft_retry, '__module__', "dex_connectors.close.closemock")

def update_sms_draft_updated_default() -> Case[SMSActivity]:
    return Case.branch_result(UPDATED, SMSActivity(id='acti_sms_meridian1', lead_id='lead_meridian1', status='draft', text='Updated'))

setattr(update_sms_draft_updated_default, '__module__', "dex_connectors.close.closemock")

def delete_meeting_deleted(value: DeletedMeeting, failure: Failure | None = None) -> Case[DeletedMeeting]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_meeting_deleted, '__module__', "dex_connectors.close.closemock")

def delete_meeting_provider_rejected(value: DeletedMeeting, failure: Failure | None = None) -> Case[DeletedMeeting]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_meeting_provider_rejected, '__module__', "dex_connectors.close.closemock")

def delete_meeting_invalid_response(value: DeletedMeeting, failure: Failure | None = None) -> Case[DeletedMeeting]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_meeting_invalid_response, '__module__', "dex_connectors.close.closemock")

def delete_meeting_defect(value: DeletedMeeting, failure: Failure | None = None) -> Case[DeletedMeeting]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_meeting_defect, '__module__', "dex_connectors.close.closemock")

def delete_meeting_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedMeeting]:
    return Case.retry(failure, after_seconds)

setattr(delete_meeting_retry, '__module__', "dex_connectors.close.closemock")

def delete_meeting_deleted_default() -> Case[DeletedMeeting]:
    return Case.branch_result(DELETED, DeletedMeeting(meeting_id='acti_meeting_meridian1'))

setattr(delete_meeting_deleted_default, '__module__', "dex_connectors.close.closemock")

def update_meeting_updated(value: MeetingActivity, failure: Failure | None = None) -> Case[MeetingActivity]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_meeting_updated, '__module__', "dex_connectors.close.closemock")

def update_meeting_not_found(value: MeetingActivity, failure: Failure | None = None) -> Case[MeetingActivity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_meeting_not_found, '__module__', "dex_connectors.close.closemock")

def update_meeting_provider_rejected(value: MeetingActivity, failure: Failure | None = None) -> Case[MeetingActivity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_meeting_provider_rejected, '__module__', "dex_connectors.close.closemock")

def update_meeting_invalid_response(value: MeetingActivity, failure: Failure | None = None) -> Case[MeetingActivity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_meeting_invalid_response, '__module__', "dex_connectors.close.closemock")

def update_meeting_defect(value: MeetingActivity, failure: Failure | None = None) -> Case[MeetingActivity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_meeting_defect, '__module__', "dex_connectors.close.closemock")

def update_meeting_retry(failure: Failure, after_seconds: float = 0) -> Case[MeetingActivity]:
    return Case.retry(failure, after_seconds)

setattr(update_meeting_retry, '__module__', "dex_connectors.close.closemock")

def update_meeting_updated_default() -> Case[MeetingActivity]:
    return Case.branch_result(UPDATED, MeetingActivity(id='acti_meeting_meridian1', lead_id='lead_meridian1', title='Review', status='completed', user_note_html='<p>Follow-up</p>'))

setattr(update_meeting_updated_default, '__module__', "dex_connectors.close.closemock")

def send_email_draft_sent(value: EmailActivity, failure: Failure | None = None) -> Case[EmailActivity]:
    return Case.branch_result(SENT, value, failure)

setattr(send_email_draft_sent, '__module__', "dex_connectors.close.closemock")

def send_email_draft_provider_rejected(value: EmailActivity, failure: Failure | None = None) -> Case[EmailActivity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_email_draft_provider_rejected, '__module__', "dex_connectors.close.closemock")

def send_email_draft_uncertain(value: EmailActivity, failure: Failure) -> Case[EmailActivity]:
    return Case.uncertain(value, failure)

setattr(send_email_draft_uncertain, '__module__', "dex_connectors.close.closemock")

def send_email_draft_defect(value: EmailActivity, failure: Failure | None = None) -> Case[EmailActivity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_email_draft_defect, '__module__', "dex_connectors.close.closemock")

def send_email_draft_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailActivity]:
    return Case.retry(failure, after_seconds)

setattr(send_email_draft_retry, '__module__', "dex_connectors.close.closemock")

def send_email_draft_sent_default() -> Case[EmailActivity]:
    return Case.branch_result(SENT, EmailActivity(id='acti_email_meridian1', lead_id='lead_meridian1', status='outbox', subject='Follow-up'))

setattr(send_email_draft_sent_default, '__module__', "dex_connectors.close.closemock")

def send_sms_draft_sent(value: SMSActivity, failure: Failure | None = None) -> Case[SMSActivity]:
    return Case.branch_result(SENT, value, failure)

setattr(send_sms_draft_sent, '__module__', "dex_connectors.close.closemock")

def send_sms_draft_provider_rejected(value: SMSActivity, failure: Failure | None = None) -> Case[SMSActivity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_sms_draft_provider_rejected, '__module__', "dex_connectors.close.closemock")

def send_sms_draft_uncertain(value: SMSActivity, failure: Failure) -> Case[SMSActivity]:
    return Case.uncertain(value, failure)

setattr(send_sms_draft_uncertain, '__module__', "dex_connectors.close.closemock")

def send_sms_draft_defect(value: SMSActivity, failure: Failure | None = None) -> Case[SMSActivity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_sms_draft_defect, '__module__', "dex_connectors.close.closemock")

def send_sms_draft_retry(failure: Failure, after_seconds: float = 0) -> Case[SMSActivity]:
    return Case.retry(failure, after_seconds)

setattr(send_sms_draft_retry, '__module__', "dex_connectors.close.closemock")

def send_sms_draft_sent_default() -> Case[SMSActivity]:
    return Case.branch_result(SENT, SMSActivity(id='acti_sms_meridian1', lead_id='lead_meridian1', status='outbox', text='Hello'))

setattr(send_sms_draft_sent_default, '__module__', "dex_connectors.close.closemock")

def create_sms_created(value: SMSActivity, failure: Failure | None = None) -> Case[SMSActivity]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_sms_created, '__module__', "dex_connectors.close.closemock")

def create_sms_provider_rejected(value: SMSActivity, failure: Failure | None = None) -> Case[SMSActivity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_sms_provider_rejected, '__module__', "dex_connectors.close.closemock")

def create_sms_uncertain(value: SMSActivity, failure: Failure) -> Case[SMSActivity]:
    return Case.uncertain(value, failure)

setattr(create_sms_uncertain, '__module__', "dex_connectors.close.closemock")

def create_sms_defect(value: SMSActivity, failure: Failure | None = None) -> Case[SMSActivity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_sms_defect, '__module__', "dex_connectors.close.closemock")

def create_sms_retry(failure: Failure, after_seconds: float = 0) -> Case[SMSActivity]:
    return Case.retry(failure, after_seconds)

setattr(create_sms_retry, '__module__', "dex_connectors.close.closemock")

def create_sms_created_default() -> Case[SMSActivity]:
    return Case.branch_result(CREATED, SMSActivity(id='acti_sms_meridian1', lead_id='lead_meridian1', status='draft', text='Hello'))

setattr(create_sms_created_default, '__module__', "dex_connectors.close.closemock")

def create_email_created(value: EmailActivity, failure: Failure | None = None) -> Case[EmailActivity]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_email_created, '__module__', "dex_connectors.close.closemock")

def create_email_provider_rejected(value: EmailActivity, failure: Failure | None = None) -> Case[EmailActivity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_email_provider_rejected, '__module__', "dex_connectors.close.closemock")

def create_email_uncertain(value: EmailActivity, failure: Failure) -> Case[EmailActivity]:
    return Case.uncertain(value, failure)

setattr(create_email_uncertain, '__module__', "dex_connectors.close.closemock")

def create_email_defect(value: EmailActivity, failure: Failure | None = None) -> Case[EmailActivity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_email_defect, '__module__', "dex_connectors.close.closemock")

def create_email_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailActivity]:
    return Case.retry(failure, after_seconds)

setattr(create_email_retry, '__module__', "dex_connectors.close.closemock")

def create_email_created_default() -> Case[EmailActivity]:
    return Case.branch_result(CREATED, EmailActivity(id='acti_email_meridian1', lead_id='lead_meridian1', status='draft', subject='Follow-up'))

setattr(create_email_created_default, '__module__', "dex_connectors.close.closemock")

def log_call_logged(value: CallActivity, failure: Failure | None = None) -> Case[CallActivity]:
    return Case.branch_result(LOGGED, value, failure)

setattr(log_call_logged, '__module__', "dex_connectors.close.closemock")

def log_call_provider_rejected(value: CallActivity, failure: Failure | None = None) -> Case[CallActivity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(log_call_provider_rejected, '__module__', "dex_connectors.close.closemock")

def log_call_uncertain(value: CallActivity, failure: Failure) -> Case[CallActivity]:
    return Case.uncertain(value, failure)

setattr(log_call_uncertain, '__module__', "dex_connectors.close.closemock")

def log_call_defect(value: CallActivity, failure: Failure | None = None) -> Case[CallActivity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(log_call_defect, '__module__', "dex_connectors.close.closemock")

def log_call_retry(failure: Failure, after_seconds: float = 0) -> Case[CallActivity]:
    return Case.retry(failure, after_seconds)

setattr(log_call_retry, '__module__', "dex_connectors.close.closemock")

def log_call_logged_default() -> Case[CallActivity]:
    return Case.branch_result(LOGGED, CallActivity(id='acti_call_meridian1', lead_id='lead_meridian1', direction='outbound', status='completed', duration_seconds=120))

setattr(log_call_logged_default, '__module__', "dex_connectors.close.closemock")

def create_note_created(value: Note, failure: Failure | None = None) -> Case[Note]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_note_created, '__module__', "dex_connectors.close.closemock")

def create_note_provider_rejected(value: Note, failure: Failure | None = None) -> Case[Note]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_note_provider_rejected, '__module__', "dex_connectors.close.closemock")

def create_note_uncertain(value: Note, failure: Failure) -> Case[Note]:
    return Case.uncertain(value, failure)

setattr(create_note_uncertain, '__module__', "dex_connectors.close.closemock")

def create_note_defect(value: Note, failure: Failure | None = None) -> Case[Note]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_note_defect, '__module__', "dex_connectors.close.closemock")

def create_note_retry(failure: Failure, after_seconds: float = 0) -> Case[Note]:
    return Case.retry(failure, after_seconds)

setattr(create_note_retry, '__module__', "dex_connectors.close.closemock")

def create_note_created_default() -> Case[Note]:
    return Case.branch_result(CREATED, Note(id='acti_meridian1', lead_id='lead_meridian1', note='Proposal reviewed', pinned=False))

setattr(create_note_created_default, '__module__', "dex_connectors.close.closemock")

def create_task_created(value: Task, failure: Failure | None = None) -> Case[Task]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_task_created, '__module__', "dex_connectors.close.closemock")

def create_task_provider_rejected(value: Task, failure: Failure | None = None) -> Case[Task]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_task_provider_rejected, '__module__', "dex_connectors.close.closemock")

def create_task_uncertain(value: Task, failure: Failure) -> Case[Task]:
    return Case.uncertain(value, failure)

setattr(create_task_uncertain, '__module__', "dex_connectors.close.closemock")

def create_task_defect(value: Task, failure: Failure | None = None) -> Case[Task]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_task_defect, '__module__', "dex_connectors.close.closemock")

def create_task_retry(failure: Failure, after_seconds: float = 0) -> Case[Task]:
    return Case.retry(failure, after_seconds)

setattr(create_task_retry, '__module__', "dex_connectors.close.closemock")

def create_task_created_default() -> Case[Task]:
    return Case.branch_result(CREATED, Task(id='task_meridian1', lead_id='lead_meridian1', text='Review proposal', is_complete=False))

setattr(create_task_created_default, '__module__', "dex_connectors.close.closemock")

def create_opportunity_created(value: Opportunity, failure: Failure | None = None) -> Case[Opportunity]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_opportunity_created, '__module__', "dex_connectors.close.closemock")

def create_opportunity_provider_rejected(value: Opportunity, failure: Failure | None = None) -> Case[Opportunity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_opportunity_provider_rejected, '__module__', "dex_connectors.close.closemock")

def create_opportunity_uncertain(value: Opportunity, failure: Failure) -> Case[Opportunity]:
    return Case.uncertain(value, failure)

setattr(create_opportunity_uncertain, '__module__', "dex_connectors.close.closemock")

def create_opportunity_defect(value: Opportunity, failure: Failure | None = None) -> Case[Opportunity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_opportunity_defect, '__module__', "dex_connectors.close.closemock")

def create_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[Opportunity]:
    return Case.retry(failure, after_seconds)

setattr(create_opportunity_retry, '__module__', "dex_connectors.close.closemock")

def create_opportunity_created_default() -> Case[Opportunity]:
    return Case.branch_result(CREATED, Opportunity(id='oppo_meridian1', lead_id='lead_meridian1', value_cents=50000, status_id='stat_active1'))

setattr(create_opportunity_created_default, '__module__', "dex_connectors.close.closemock")

def create_lead_created(value: Lead, failure: Failure | None = None) -> Case[Lead]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_lead_created, '__module__', "dex_connectors.close.closemock")

def create_lead_provider_rejected(value: Lead, failure: Failure | None = None) -> Case[Lead]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_lead_provider_rejected, '__module__', "dex_connectors.close.closemock")

def create_lead_uncertain(value: Lead, failure: Failure) -> Case[Lead]:
    return Case.uncertain(value, failure)

setattr(create_lead_uncertain, '__module__', "dex_connectors.close.closemock")

def create_lead_defect(value: Lead, failure: Failure | None = None) -> Case[Lead]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_lead_defect, '__module__', "dex_connectors.close.closemock")

def create_lead_retry(failure: Failure, after_seconds: float = 0) -> Case[Lead]:
    return Case.retry(failure, after_seconds)

setattr(create_lead_retry, '__module__', "dex_connectors.close.closemock")

def create_lead_created_default() -> Case[Lead]:
    return Case.branch_result(CREATED, Lead(id='lead_meridian1', name='Meridian Labs'))

setattr(create_lead_created_default, '__module__', "dex_connectors.close.closemock")

def create_contact_created(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_contact_created, '__module__', "dex_connectors.close.closemock")

def create_contact_provider_rejected(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_contact_provider_rejected, '__module__', "dex_connectors.close.closemock")

def create_contact_uncertain(value: Contact, failure: Failure) -> Case[Contact]:
    return Case.uncertain(value, failure)

setattr(create_contact_uncertain, '__module__', "dex_connectors.close.closemock")

def create_contact_defect(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_contact_defect, '__module__', "dex_connectors.close.closemock")

def create_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[Contact]:
    return Case.retry(failure, after_seconds)

setattr(create_contact_retry, '__module__', "dex_connectors.close.closemock")

def create_contact_created_default() -> Case[Contact]:
    return Case.branch_result(CREATED, Contact(id='cont_meridian1', name='Ada', lead_id='lead_meridian1'))

setattr(create_contact_created_default, '__module__', "dex_connectors.close.closemock")


class Mock:

    def __init__(self, connection_name: str = "close") -> None:
        self.list_leads_script: Query[ListLeadsInput, LeadPage] = Query(LIST_LEADS_DEFINITION)
        self.list_leads_script.default(list_leads_default_answer())
        self.get_lead_script: Query[GetLeadInput, Lead] = Query(GET_LEAD_DEFINITION)
        self.get_lead_script.default(get_lead_default_answer())
        self.list_contacts_script: Query[ListContactsInput, ContactPage] = Query(LIST_CONTACTS_DEFINITION)
        self.list_contacts_script.default(list_contacts_listed_default())
        self.get_contact_script: Query[GetContactInput, Contact] = Query(GET_CONTACT_DEFINITION)
        self.get_contact_script.default(get_contact_found_default())
        self.list_opportunities_script: Query[ListOpportunitiesInput, OpportunityPage] = Query(LIST_OPPORTUNITIES_DEFINITION)
        self.list_opportunities_script.default(list_opportunities_listed_default())
        self.get_opportunity_script: Query[GetOpportunityInput, Opportunity] = Query(GET_OPPORTUNITY_DEFINITION)
        self.get_opportunity_script.default(get_opportunity_found_default())
        self.list_tasks_script: Query[ListTasksInput, TaskPage] = Query(LIST_TASKS_DEFINITION)
        self.list_tasks_script.default(list_tasks_listed_default())
        self.get_task_script: Query[GetTaskInput, Task] = Query(GET_TASK_DEFINITION)
        self.get_task_script.default(get_task_found_default())
        self.list_notes_script: Query[ListNotesInput, NotePage] = Query(LIST_NOTES_DEFINITION)
        self.list_notes_script.default(list_notes_listed_default())
        self.get_note_script: Query[GetNoteInput, Note] = Query(GET_NOTE_DEFINITION)
        self.get_note_script.default(get_note_found_default())
        self.list_calls_script: Query[ListCallsInput, CallPage] = Query(LIST_CALLS_DEFINITION)
        self.list_calls_script.default(list_calls_listed_default())
        self.get_call_script: Query[GetCallInput, CallActivity] = Query(GET_CALL_DEFINITION)
        self.get_call_script.default(get_call_found_default())
        self.list_emails_script: Query[ListEmailsInput, EmailPage] = Query(LIST_EMAILS_DEFINITION)
        self.list_emails_script.default(list_emails_listed_default())
        self.get_email_script: Query[GetEmailInput, EmailActivity] = Query(GET_EMAIL_DEFINITION)
        self.get_email_script.default(get_email_found_default())
        self.list_sms_script: Query[ListSMSInput, SMSPage] = Query(LIST_SMS_DEFINITION)
        self.list_sms_script.default(list_sms_listed_default())
        self.get_sms_script: Query[GetSMSInput, SMSActivity] = Query(GET_SMS_DEFINITION)
        self.get_sms_script.default(get_sms_found_default())
        self.list_meetings_script: Query[ListMeetingsInput, MeetingPage] = Query(LIST_MEETINGS_DEFINITION)
        self.list_meetings_script.default(list_meetings_listed_default())
        self.get_meeting_script: Query[GetMeetingInput, MeetingActivity] = Query(GET_MEETING_DEFINITION)
        self.get_meeting_script.default(get_meeting_found_default())
        self.delete_lead_script: Mutation[DeleteLeadInput, DeletedLead] = Mutation(DELETE_LEAD_DEFINITION)
        self.delete_lead_script.default(delete_lead_deleted_default())
        self.update_lead_script: Mutation[UpdateLeadInput, Lead] = Mutation(UPDATE_LEAD_DEFINITION)
        self.update_lead_script.default(update_lead_updated_default())
        self.delete_contact_script: Mutation[DeleteContactInput, DeletedContact] = Mutation(DELETE_CONTACT_DEFINITION)
        self.delete_contact_script.default(delete_contact_deleted_default())
        self.update_contact_script: Mutation[UpdateContactInput, Contact] = Mutation(UPDATE_CONTACT_DEFINITION)
        self.update_contact_script.default(update_contact_updated_default())
        self.delete_opportunity_script: Mutation[DeleteOpportunityInput, DeletedOpportunity] = Mutation(DELETE_OPPORTUNITY_DEFINITION)
        self.delete_opportunity_script.default(delete_opportunity_deleted_default())
        self.update_opportunity_script: Mutation[UpdateOpportunityInput, Opportunity] = Mutation(UPDATE_OPPORTUNITY_DEFINITION)
        self.update_opportunity_script.default(update_opportunity_updated_default())
        self.delete_task_script: Mutation[DeleteTaskInput, DeletedTask] = Mutation(DELETE_TASK_DEFINITION)
        self.delete_task_script.default(delete_task_deleted_default())
        self.update_task_script: Mutation[UpdateTaskInput, Task] = Mutation(UPDATE_TASK_DEFINITION)
        self.update_task_script.default(update_task_updated_default())
        self.delete_note_script: Mutation[DeleteNoteInput, DeletedNote] = Mutation(DELETE_NOTE_DEFINITION)
        self.delete_note_script.default(delete_note_deleted_default())
        self.update_note_script: Mutation[UpdateNoteInput, Note] = Mutation(UPDATE_NOTE_DEFINITION)
        self.update_note_script.default(update_note_updated_default())
        self.delete_call_script: Mutation[DeleteCallInput, DeletedCall] = Mutation(DELETE_CALL_DEFINITION)
        self.delete_call_script.default(delete_call_deleted_default())
        self.update_call_script: Mutation[UpdateCallInput, CallActivity] = Mutation(UPDATE_CALL_DEFINITION)
        self.update_call_script.default(update_call_updated_default())
        self.delete_email_script: Mutation[DeleteEmailInput, DeletedEmail] = Mutation(DELETE_EMAIL_DEFINITION)
        self.delete_email_script.default(delete_email_deleted_default())
        self.update_email_draft_script: Mutation[UpdateEmailDraftInput, EmailActivity] = Mutation(UPDATE_EMAIL_DRAFT_DEFINITION)
        self.update_email_draft_script.default(update_email_draft_updated_default())
        self.delete_sms_script: Mutation[DeleteSMSInput, DeletedSMS] = Mutation(DELETE_SMS_DEFINITION)
        self.delete_sms_script.default(delete_sms_deleted_default())
        self.update_sms_draft_script: Mutation[UpdateSMSDraftInput, SMSActivity] = Mutation(UPDATE_SMS_DRAFT_DEFINITION)
        self.update_sms_draft_script.default(update_sms_draft_updated_default())
        self.delete_meeting_script: Mutation[DeleteMeetingInput, DeletedMeeting] = Mutation(DELETE_MEETING_DEFINITION)
        self.delete_meeting_script.default(delete_meeting_deleted_default())
        self.update_meeting_script: Mutation[UpdateMeetingInput, MeetingActivity] = Mutation(UPDATE_MEETING_DEFINITION)
        self.update_meeting_script.default(update_meeting_updated_default())
        self.send_email_draft_script: Mutation[SendEmailDraftInput, EmailActivity] = Mutation(SEND_EMAIL_DRAFT_DEFINITION)
        self.send_email_draft_script.default(send_email_draft_sent_default())
        self.send_sms_draft_script: Mutation[SendSMSDraftInput, SMSActivity] = Mutation(SEND_SMS_DRAFT_DEFINITION)
        self.send_sms_draft_script.default(send_sms_draft_sent_default())
        self.create_sms_script: Mutation[CreateSMSInput, SMSActivity] = Mutation(CREATE_SMS_DEFINITION)
        self.create_sms_script.default(create_sms_created_default())
        self.create_email_script: Mutation[CreateEmailInput, EmailActivity] = Mutation(CREATE_EMAIL_DEFINITION)
        self.create_email_script.default(create_email_created_default())
        self.log_call_script: Mutation[LogCallInput, CallActivity] = Mutation(LOG_CALL_DEFINITION)
        self.log_call_script.default(log_call_logged_default())
        self.create_note_script: Mutation[CreateNoteInput, Note] = Mutation(CREATE_NOTE_DEFINITION)
        self.create_note_script.default(create_note_created_default())
        self.create_task_script: Mutation[CreateTaskInput, Task] = Mutation(CREATE_TASK_DEFINITION)
        self.create_task_script.default(create_task_created_default())
        self.create_opportunity_script: Mutation[CreateOpportunityInput, Opportunity] = Mutation(CREATE_OPPORTUNITY_DEFINITION)
        self.create_opportunity_script.default(create_opportunity_created_default())
        self.create_lead_script: Mutation[CreateLeadInput, Lead] = Mutation(CREATE_LEAD_DEFINITION)
        self.create_lead_script.default(create_lead_created_default())
        self.create_contact_script: Mutation[CreateContactInput, Contact] = Mutation(CREATE_CONTACT_DEFINITION)
        self.create_contact_script.default(create_contact_created_default())
        self._connection = new_connection_with_operations(
            list_leads=self.list_leads_script,
            get_lead=self.get_lead_script,
            list_contacts=self.list_contacts_script,
            get_contact=self.get_contact_script,
            list_opportunities=self.list_opportunities_script,
            get_opportunity=self.get_opportunity_script,
            list_tasks=self.list_tasks_script,
            get_task=self.get_task_script,
            list_notes=self.list_notes_script,
            get_note=self.get_note_script,
            list_calls=self.list_calls_script,
            get_call=self.get_call_script,
            list_emails=self.list_emails_script,
            get_email=self.get_email_script,
            list_sms=self.list_sms_script,
            get_sms=self.get_sms_script,
            list_meetings=self.list_meetings_script,
            get_meeting=self.get_meeting_script,
            delete_lead=self.delete_lead_script,
            update_lead=self.update_lead_script,
            delete_contact=self.delete_contact_script,
            update_contact=self.update_contact_script,
            delete_opportunity=self.delete_opportunity_script,
            update_opportunity=self.update_opportunity_script,
            delete_task=self.delete_task_script,
            update_task=self.update_task_script,
            delete_note=self.delete_note_script,
            update_note=self.update_note_script,
            delete_call=self.delete_call_script,
            update_call=self.update_call_script,
            delete_email=self.delete_email_script,
            update_email_draft=self.update_email_draft_script,
            delete_sms=self.delete_sms_script,
            update_sms_draft=self.update_sms_draft_script,
            delete_meeting=self.delete_meeting_script,
            update_meeting=self.update_meeting_script,
            send_email_draft=self.send_email_draft_script,
            send_sms_draft=self.send_sms_draft_script,
            create_sms=self.create_sms_script,
            create_email=self.create_email_script,
            log_call=self.log_call_script,
            create_note=self.create_note_script,
            create_task=self.create_task_script,
            create_opportunity=self.create_opportunity_script,
            create_lead=self.create_lead_script,
            create_contact=self.create_contact_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.close.closemock")

__all__ = [
    "Mock",
    "list_leads_listed",
    "list_leads_provider_rejected",
    "list_leads_invalid_response",
    "list_leads_defect",
    "list_leads_retry",
    "list_leads_default_answer",
    "list_leads_invalid_key",
    "get_lead_found",
    "get_lead_not_found",
    "get_lead_provider_rejected",
    "get_lead_invalid_response",
    "get_lead_defect",
    "get_lead_retry",
    "get_lead_default_answer",
    "get_lead_invalid_key",
    "list_contacts_listed",
    "list_contacts_provider_rejected",
    "list_contacts_invalid_response",
    "list_contacts_defect",
    "list_contacts_retry",
    "list_contacts_listed_default",
    "get_contact_found",
    "get_contact_not_found",
    "get_contact_provider_rejected",
    "get_contact_invalid_response",
    "get_contact_defect",
    "get_contact_retry",
    "get_contact_found_default",
    "list_opportunities_listed",
    "list_opportunities_provider_rejected",
    "list_opportunities_invalid_response",
    "list_opportunities_defect",
    "list_opportunities_retry",
    "list_opportunities_listed_default",
    "get_opportunity_found",
    "get_opportunity_not_found",
    "get_opportunity_provider_rejected",
    "get_opportunity_invalid_response",
    "get_opportunity_defect",
    "get_opportunity_retry",
    "get_opportunity_found_default",
    "list_tasks_listed",
    "list_tasks_provider_rejected",
    "list_tasks_invalid_response",
    "list_tasks_defect",
    "list_tasks_retry",
    "list_tasks_listed_default",
    "get_task_found",
    "get_task_not_found",
    "get_task_provider_rejected",
    "get_task_invalid_response",
    "get_task_defect",
    "get_task_retry",
    "get_task_found_default",
    "list_notes_listed",
    "list_notes_provider_rejected",
    "list_notes_invalid_response",
    "list_notes_defect",
    "list_notes_retry",
    "list_notes_listed_default",
    "get_note_found",
    "get_note_not_found",
    "get_note_provider_rejected",
    "get_note_invalid_response",
    "get_note_defect",
    "get_note_retry",
    "get_note_found_default",
    "list_calls_listed",
    "list_calls_provider_rejected",
    "list_calls_invalid_response",
    "list_calls_defect",
    "list_calls_retry",
    "list_calls_listed_default",
    "get_call_found",
    "get_call_not_found",
    "get_call_provider_rejected",
    "get_call_invalid_response",
    "get_call_defect",
    "get_call_retry",
    "get_call_found_default",
    "list_emails_listed",
    "list_emails_provider_rejected",
    "list_emails_invalid_response",
    "list_emails_defect",
    "list_emails_retry",
    "list_emails_listed_default",
    "get_email_found",
    "get_email_not_found",
    "get_email_provider_rejected",
    "get_email_invalid_response",
    "get_email_defect",
    "get_email_retry",
    "get_email_found_default",
    "list_sms_listed",
    "list_sms_provider_rejected",
    "list_sms_invalid_response",
    "list_sms_defect",
    "list_sms_retry",
    "list_sms_listed_default",
    "get_sms_found",
    "get_sms_not_found",
    "get_sms_provider_rejected",
    "get_sms_invalid_response",
    "get_sms_defect",
    "get_sms_retry",
    "get_sms_found_default",
    "list_meetings_listed",
    "list_meetings_provider_rejected",
    "list_meetings_invalid_response",
    "list_meetings_defect",
    "list_meetings_retry",
    "list_meetings_listed_default",
    "get_meeting_found",
    "get_meeting_not_found",
    "get_meeting_provider_rejected",
    "get_meeting_invalid_response",
    "get_meeting_defect",
    "get_meeting_retry",
    "get_meeting_found_default",
    "delete_lead_deleted",
    "delete_lead_provider_rejected",
    "delete_lead_invalid_response",
    "delete_lead_defect",
    "delete_lead_retry",
    "delete_lead_deleted_default",
    "update_lead_updated",
    "update_lead_not_found",
    "update_lead_provider_rejected",
    "update_lead_invalid_response",
    "update_lead_defect",
    "update_lead_retry",
    "update_lead_updated_default",
    "delete_contact_deleted",
    "delete_contact_provider_rejected",
    "delete_contact_invalid_response",
    "delete_contact_defect",
    "delete_contact_retry",
    "delete_contact_deleted_default",
    "update_contact_updated",
    "update_contact_not_found",
    "update_contact_provider_rejected",
    "update_contact_invalid_response",
    "update_contact_defect",
    "update_contact_retry",
    "update_contact_updated_default",
    "delete_opportunity_deleted",
    "delete_opportunity_provider_rejected",
    "delete_opportunity_invalid_response",
    "delete_opportunity_defect",
    "delete_opportunity_retry",
    "delete_opportunity_deleted_default",
    "update_opportunity_updated",
    "update_opportunity_not_found",
    "update_opportunity_provider_rejected",
    "update_opportunity_invalid_response",
    "update_opportunity_defect",
    "update_opportunity_retry",
    "update_opportunity_updated_default",
    "delete_task_deleted",
    "delete_task_provider_rejected",
    "delete_task_invalid_response",
    "delete_task_defect",
    "delete_task_retry",
    "delete_task_deleted_default",
    "update_task_updated",
    "update_task_not_found",
    "update_task_provider_rejected",
    "update_task_invalid_response",
    "update_task_defect",
    "update_task_retry",
    "update_task_updated_default",
    "delete_note_deleted",
    "delete_note_provider_rejected",
    "delete_note_invalid_response",
    "delete_note_defect",
    "delete_note_retry",
    "delete_note_deleted_default",
    "update_note_updated",
    "update_note_not_found",
    "update_note_provider_rejected",
    "update_note_invalid_response",
    "update_note_defect",
    "update_note_retry",
    "update_note_updated_default",
    "delete_call_deleted",
    "delete_call_provider_rejected",
    "delete_call_invalid_response",
    "delete_call_defect",
    "delete_call_retry",
    "delete_call_deleted_default",
    "update_call_updated",
    "update_call_not_found",
    "update_call_provider_rejected",
    "update_call_invalid_response",
    "update_call_defect",
    "update_call_retry",
    "update_call_updated_default",
    "delete_email_deleted",
    "delete_email_provider_rejected",
    "delete_email_invalid_response",
    "delete_email_defect",
    "delete_email_retry",
    "delete_email_deleted_default",
    "update_email_draft_updated",
    "update_email_draft_not_found",
    "update_email_draft_provider_rejected",
    "update_email_draft_invalid_response",
    "update_email_draft_defect",
    "update_email_draft_retry",
    "update_email_draft_updated_default",
    "delete_sms_deleted",
    "delete_sms_provider_rejected",
    "delete_sms_invalid_response",
    "delete_sms_defect",
    "delete_sms_retry",
    "delete_sms_deleted_default",
    "update_sms_draft_updated",
    "update_sms_draft_not_found",
    "update_sms_draft_provider_rejected",
    "update_sms_draft_invalid_response",
    "update_sms_draft_defect",
    "update_sms_draft_retry",
    "update_sms_draft_updated_default",
    "delete_meeting_deleted",
    "delete_meeting_provider_rejected",
    "delete_meeting_invalid_response",
    "delete_meeting_defect",
    "delete_meeting_retry",
    "delete_meeting_deleted_default",
    "update_meeting_updated",
    "update_meeting_not_found",
    "update_meeting_provider_rejected",
    "update_meeting_invalid_response",
    "update_meeting_defect",
    "update_meeting_retry",
    "update_meeting_updated_default",
    "send_email_draft_sent",
    "send_email_draft_provider_rejected",
    "send_email_draft_uncertain",
    "send_email_draft_defect",
    "send_email_draft_retry",
    "send_email_draft_sent_default",
    "send_sms_draft_sent",
    "send_sms_draft_provider_rejected",
    "send_sms_draft_uncertain",
    "send_sms_draft_defect",
    "send_sms_draft_retry",
    "send_sms_draft_sent_default",
    "create_sms_created",
    "create_sms_provider_rejected",
    "create_sms_uncertain",
    "create_sms_defect",
    "create_sms_retry",
    "create_sms_created_default",
    "create_email_created",
    "create_email_provider_rejected",
    "create_email_uncertain",
    "create_email_defect",
    "create_email_retry",
    "create_email_created_default",
    "log_call_logged",
    "log_call_provider_rejected",
    "log_call_uncertain",
    "log_call_defect",
    "log_call_retry",
    "log_call_logged_default",
    "create_note_created",
    "create_note_provider_rejected",
    "create_note_uncertain",
    "create_note_defect",
    "create_note_retry",
    "create_note_created_default",
    "create_task_created",
    "create_task_provider_rejected",
    "create_task_uncertain",
    "create_task_defect",
    "create_task_retry",
    "create_task_created_default",
    "create_opportunity_created",
    "create_opportunity_provider_rejected",
    "create_opportunity_uncertain",
    "create_opportunity_defect",
    "create_opportunity_retry",
    "create_opportunity_created_default",
    "create_lead_created",
    "create_lead_provider_rejected",
    "create_lead_uncertain",
    "create_lead_defect",
    "create_lead_retry",
    "create_lead_created_default",
    "create_contact_created",
    "create_contact_provider_rejected",
    "create_contact_uncertain",
    "create_contact_defect",
    "create_contact_retry",
    "create_contact_created_default",
]
