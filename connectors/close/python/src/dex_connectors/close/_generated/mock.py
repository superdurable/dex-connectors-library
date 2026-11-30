# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CallActivity, CallPage, Contact, ContactPage, EmailActivity, EmailPage, GetCallInput, GetContactInput, GetEmailInput, GetLeadInput, GetMeetingInput, GetNoteInput, GetOpportunityInput, GetSMSInput, GetTaskInput, Lead, LeadPage, ListCallsInput, ListContactsInput, ListEmailsInput, ListLeadsInput, ListMeetingsInput, ListNotesInput, ListOpportunitiesInput, ListSMSInput, ListTasksInput, MeetingActivity, MeetingPage, Note, NotePage, Opportunity, OpportunityPage, SMSActivity, SMSPage, Task, TaskPage
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_CALL_DEFINITION, GET_CONTACT_DEFINITION, GET_EMAIL_DEFINITION, GET_LEAD_DEFINITION, GET_MEETING_DEFINITION, GET_NOTE_DEFINITION, GET_OPPORTUNITY_DEFINITION, GET_SMS_DEFINITION, GET_TASK_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CALLS_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_EMAILS_DEFINITION, LIST_LEADS_DEFINITION, LIST_MEETINGS_DEFINITION, LIST_NOTES_DEFINITION, LIST_OPPORTUNITIES_DEFINITION, LIST_SMS_DEFINITION, LIST_TASKS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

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
]
