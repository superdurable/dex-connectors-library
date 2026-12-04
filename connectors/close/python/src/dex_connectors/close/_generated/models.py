# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# ListLeadsInput selects one Close lead page.
@dataclass(frozen=True, slots=True)
class ListLeadsInput:
    # Skip is the zero-based offset into the lead list.
    skip: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit caps leads returned; zero uses 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListLeadsInput, '__module__', 'dex_connectors.close.models')


# Lead identifies a Close lead and its display name.
@dataclass(frozen=True, slots=True)
class Lead:
    # ID is the provider-assigned resource identity.
    id: str = ''
    # Name is the resource display name.
    name: str = ''


setattr(Lead, '__module__', 'dex_connectors.close.models')


# LeadPage contains one page and a continuation flag.
@dataclass(frozen=True, slots=True)
class LeadPage:
    # Leads contains the returned Close lead records.
    leads: tuple[Lead, ...] = ()
    # HasMore reports whether another lead page exists.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'leads', _replace_nil_slices(self.leads, 1))


LeadPage.__annotations__['leads'] = tuple[Lead, ...] | None
LeadPage.__dataclass_fields__['leads'].type = tuple[Lead, ...] | None
setattr(LeadPage, '__module__', 'dex_connectors.close.models')


# GetLeadInput identifies one Close lead.
@dataclass(frozen=True, slots=True)
class GetLeadInput:
    # LeadID is the Close lead_ identifier.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})


setattr(GetLeadInput, '__module__', 'dex_connectors.close.models')


# ListContactsInput selects a page under one lead.
@dataclass(frozen=True, slots=True)
class ListContactsInput:
    # LeadID is the parent lead identifier.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Skip is the zero-based offset.
    skip: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit caps returned contacts; zero uses 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListContactsInput, '__module__', 'dex_connectors.close.models')


# Contact identifies a person and the lead that owns them.
@dataclass(frozen=True, slots=True)
class Contact:
    # ID is Close's contact identifier.
    id: str = ''
    # Name is the contact's name or display name.
    name: str = ''
    # LeadID is the parent lead identifier.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})


setattr(Contact, '__module__', 'dex_connectors.close.models')


# ContactPage contains a bounded contact page.
@dataclass(frozen=True, slots=True)
class ContactPage:
    # Contacts holds the returned contacts.
    contacts: tuple[Contact, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'contacts', _replace_nil_slices(self.contacts, 1))


ContactPage.__annotations__['contacts'] = tuple[Contact, ...] | None
ContactPage.__dataclass_fields__['contacts'].type = tuple[Contact, ...] | None
setattr(ContactPage, '__module__', 'dex_connectors.close.models')


# GetContactInput identifies one Close contact.
@dataclass(frozen=True, slots=True)
class GetContactInput:
    # ContactID is the Close cont_ identifier.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})


setattr(GetContactInput, '__module__', 'dex_connectors.close.models')


# ListOpportunitiesInput selects a page under one lead.
@dataclass(frozen=True, slots=True)
class ListOpportunitiesInput:
    # LeadID identifies the parent lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Skip is the zero-based offset.
    skip: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit caps records; zero uses 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListOpportunitiesInput, '__module__', 'dex_connectors.close.models')


# Opportunity identifies a Close deal and its monetary value in cents.
@dataclass(frozen=True, slots=True)
class Opportunity:
    # ID is the provider-assigned opportunity identifier.
    id: str = ''
    # LeadID identifies the lead that owns the opportunity.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # ValueCents is the optional monetary value in the organization's currency, in cents.
    value_cents: int | None = _dataclass_field(default=None, metadata={'dex_json_name': 'valueCents'})
    # StatusID identifies the current opportunity stage.
    status_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'statusId'})


setattr(Opportunity, '__module__', 'dex_connectors.close.models')


# OpportunityPage contains a bounded page of opportunities.
@dataclass(frozen=True, slots=True)
class OpportunityPage:
    # Opportunities contains the returned records.
    opportunities: tuple[Opportunity, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'opportunities', _replace_nil_slices(self.opportunities, 1))


OpportunityPage.__annotations__['opportunities'] = tuple[Opportunity, ...] | None
OpportunityPage.__dataclass_fields__['opportunities'].type = tuple[Opportunity, ...] | None
setattr(OpportunityPage, '__module__', 'dex_connectors.close.models')


# GetOpportunityInput identifies a single Close opportunity.
@dataclass(frozen=True, slots=True)
class GetOpportunityInput:
    # OpportunityID is the Close oppo_ identifier.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})


setattr(GetOpportunityInput, '__module__', 'dex_connectors.close.models')


# ListTasksInput selects a page of lead tasks.
@dataclass(frozen=True, slots=True)
class ListTasksInput:
    # LeadID identifies the parent lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Skip is the zero-based offset.
    skip: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit caps records; zero uses 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListTasksInput, '__module__', 'dex_connectors.close.models')


# Task identifies a Close lead task and its completion state.
@dataclass(frozen=True, slots=True)
class Task:
    # ID is the provider-assigned task identifier.
    id: str = ''
    # LeadID identifies the parent lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Text is the task's description.
    text: str = ''
    # IsComplete reports whether the task has been completed.
    is_complete: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isComplete'})


setattr(Task, '__module__', 'dex_connectors.close.models')


# TaskPage contains a bounded page of Close tasks.
@dataclass(frozen=True, slots=True)
class TaskPage:
    # Tasks contains the returned task records.
    tasks: tuple[Task, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'tasks', _replace_nil_slices(self.tasks, 1))


TaskPage.__annotations__['tasks'] = tuple[Task, ...] | None
TaskPage.__dataclass_fields__['tasks'].type = tuple[Task, ...] | None
setattr(TaskPage, '__module__', 'dex_connectors.close.models')


# GetTaskInput identifies a single Close task.
@dataclass(frozen=True, slots=True)
class GetTaskInput:
    # TaskID is the Close task_ identifier.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})


setattr(GetTaskInput, '__module__', 'dex_connectors.close.models')


# ListNotesInput selects a page of notes on one lead.
@dataclass(frozen=True, slots=True)
class ListNotesInput:
    # LeadID identifies the parent lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Skip is the zero-based offset.
    skip: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit caps notes; zero uses 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListNotesInput, '__module__', 'dex_connectors.close.models')


# Note identifies a plaintext Close note activity on a lead.
@dataclass(frozen=True, slots=True)
class Note:
    # ID is the provider-assigned activity identifier.
    id: str = ''
    # LeadID identifies the parent lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Note contains the plaintext body.
    note: str = ''
    # Title is the optional note title.
    title: str = ''
    # Pinned reports whether the note is pinned.
    pinned: bool = False


setattr(Note, '__module__', 'dex_connectors.close.models')


# NotePage contains a bounded page of note activities.
@dataclass(frozen=True, slots=True)
class NotePage:
    # Notes contains the returned notes.
    notes: tuple[Note, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'notes', _replace_nil_slices(self.notes, 1))


NotePage.__annotations__['notes'] = tuple[Note, ...] | None
NotePage.__dataclass_fields__['notes'].type = tuple[Note, ...] | None
setattr(NotePage, '__module__', 'dex_connectors.close.models')


# GetNoteInput identifies one Close note activity.
@dataclass(frozen=True, slots=True)
class GetNoteInput:
    # NoteID is the Close acti_ identifier.
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})


setattr(GetNoteInput, '__module__', 'dex_connectors.close.models')


# ListCallsInput selects a page of calls on one lead.
@dataclass(frozen=True, slots=True)
class ListCallsInput:
    # LeadID identifies the parent lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Skip is the zero-based offset.
    skip: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit caps calls; zero uses 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListCallsInput, '__module__', 'dex_connectors.close.models')


# CallActivity identifies a recorded Close call and its result.
@dataclass(frozen=True, slots=True)
class CallActivity:
    # ID is the provider-assigned activity identifier.
    id: str = ''
    # LeadID identifies the parent lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Direction is inbound or outbound.
    direction: str = ''
    # Status is the provider's call state.
    status: str = ''
    # DurationSeconds is the optional call duration in seconds.
    duration_seconds: int | None = _dataclass_field(default=None, metadata={'dex_json_name': 'durationSeconds'})
    # Note is the plaintext call note.
    note: str = ''


setattr(CallActivity, '__module__', 'dex_connectors.close.models')


# CallPage contains a bounded page of call activities.
@dataclass(frozen=True, slots=True)
class CallPage:
    # Calls contains the returned call activities.
    calls: tuple[CallActivity, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'calls', _replace_nil_slices(self.calls, 1))


CallPage.__annotations__['calls'] = tuple[CallActivity, ...] | None
CallPage.__dataclass_fields__['calls'].type = tuple[CallActivity, ...] | None
setattr(CallPage, '__module__', 'dex_connectors.close.models')


# GetCallInput identifies a single Close call activity.
@dataclass(frozen=True, slots=True)
class GetCallInput:
    # CallID is the Close acti_ identifier.
    call_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'callId'})


setattr(GetCallInput, '__module__', 'dex_connectors.close.models')


# ListEmailsInput selects a page of emails on one lead.
@dataclass(frozen=True, slots=True)
class ListEmailsInput:
    # LeadID identifies the parent lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Skip is the zero-based offset.
    skip: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit caps emails; zero uses 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListEmailsInput, '__module__', 'dex_connectors.close.models')


# EmailActivity contains the public fields needed to work with a Close email.
@dataclass(frozen=True, slots=True)
class EmailActivity:
    # ID is the provider-assigned activity identifier.
    id: str = ''
    # LeadID identifies the parent lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Status is draft, outbox, scheduled, sent, inbox, or error.
    status: str = ''
    # Subject is the email subject.
    subject: str = ''
    # BodyText is the plaintext message body.
    body_text: str = _dataclass_field(default='', metadata={'dex_json_name': 'bodyText'})
    # Sender is the sending email address.
    sender: str = ''
    # To contains recipient addresses.
    to: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'to', _replace_nil_slices(self.to, 1))


EmailActivity.__annotations__['to'] = tuple[str, ...] | None
EmailActivity.__dataclass_fields__['to'].type = tuple[str, ...] | None
setattr(EmailActivity, '__module__', 'dex_connectors.close.models')


# EmailPage contains a bounded page of email activities.
@dataclass(frozen=True, slots=True)
class EmailPage:
    # Emails contains the returned activities.
    emails: tuple[EmailActivity, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'emails', _replace_nil_slices(self.emails, 1))


EmailPage.__annotations__['emails'] = tuple[EmailActivity, ...] | None
EmailPage.__dataclass_fields__['emails'].type = tuple[EmailActivity, ...] | None
setattr(EmailPage, '__module__', 'dex_connectors.close.models')


# GetEmailInput identifies a Close email activity.
@dataclass(frozen=True, slots=True)
class GetEmailInput:
    # EmailID is the Close acti_ identifier.
    email_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailId'})


setattr(GetEmailInput, '__module__', 'dex_connectors.close.models')


# ListSMSInput selects a page of SMS activities on one lead.
@dataclass(frozen=True, slots=True)
class ListSMSInput:
    # LeadID identifies the parent lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Skip is the zero-based offset.
    skip: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit caps messages; zero uses 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListSMSInput, '__module__', 'dex_connectors.close.models')


# SMSActivity contains a Close SMS activity.
@dataclass(frozen=True, slots=True)
class SMSActivity:
    # ID is the provider-assigned activity identifier.
    id: str = ''
    # LeadID identifies the parent lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Status is the Close delivery state.
    status: str = ''
    # Text is the message content.
    text: str = ''
    # LocalPhone is the sender E.164 number.
    local_phone: str = _dataclass_field(default='', metadata={'dex_json_name': 'localPhone'})
    # RemotePhone is the recipient E.164 number.
    remote_phone: str = _dataclass_field(default='', metadata={'dex_json_name': 'remotePhone'})


setattr(SMSActivity, '__module__', 'dex_connectors.close.models')


# SMSPage contains a bounded page of SMS activities.
@dataclass(frozen=True, slots=True)
class SMSPage:
    # Messages contains the returned activities.
    messages: tuple[SMSActivity, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'messages', _replace_nil_slices(self.messages, 1))


SMSPage.__annotations__['messages'] = tuple[SMSActivity, ...] | None
SMSPage.__dataclass_fields__['messages'].type = tuple[SMSActivity, ...] | None
setattr(SMSPage, '__module__', 'dex_connectors.close.models')


# GetSMSInput identifies a Close SMS activity.
@dataclass(frozen=True, slots=True)
class GetSMSInput:
    # SMSID is the Close acti_ identifier.
    sms_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'smsId'})


setattr(GetSMSInput, '__module__', 'dex_connectors.close.models')


# ListMeetingsInput selects a page of meetings on one lead.
@dataclass(frozen=True, slots=True)
class ListMeetingsInput:
    # LeadID identifies the parent lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Skip is the zero-based offset.
    skip: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit caps meetings; zero uses 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListMeetingsInput, '__module__', 'dex_connectors.close.models')


# MeetingActivity contains a Close meeting and its user supplied note.
@dataclass(frozen=True, slots=True)
class MeetingActivity:
    # ID is the provider-assigned activity identifier.
    id: str = ''
    # LeadID identifies the parent lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Title is the meeting title.
    title: str = ''
    # Status is the provider's meeting state.
    status: str = ''
    # StartsAt is the provider timestamp for the meeting start.
    starts_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'startsAt'})
    # EndsAt is the provider timestamp for the meeting end.
    ends_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'endsAt'})
    # UserNoteHTML is the rich text note on the meeting.
    user_note_html: str = _dataclass_field(default='', metadata={'dex_json_name': 'userNoteHTML'})


setattr(MeetingActivity, '__module__', 'dex_connectors.close.models')


# MeetingPage contains a bounded page of meeting activities.
@dataclass(frozen=True, slots=True)
class MeetingPage:
    # Meetings contains the returned activities.
    meetings: tuple[MeetingActivity, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'meetings', _replace_nil_slices(self.meetings, 1))


MeetingPage.__annotations__['meetings'] = tuple[MeetingActivity, ...] | None
MeetingPage.__dataclass_fields__['meetings'].type = tuple[MeetingActivity, ...] | None
setattr(MeetingPage, '__module__', 'dex_connectors.close.models')


# GetMeetingInput identifies a Close meeting activity.
@dataclass(frozen=True, slots=True)
class GetMeetingInput:
    # MeetingID is the Close acti_ identifier.
    meeting_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'meetingId'})


setattr(GetMeetingInput, '__module__', 'dex_connectors.close.models')


# DeleteLeadInput identifies one lead to remove.
@dataclass(frozen=True, slots=True)
class DeleteLeadInput:
    # LeadID identifies the Close lead and its child records.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})


setattr(DeleteLeadInput, '__module__', 'dex_connectors.close.models')


# DeletedLead confirms that a lead is absent after deletion.
@dataclass(frozen=True, slots=True)
class DeletedLead:
    # LeadID identifies the absent lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})


setattr(DeletedLead, '__module__', 'dex_connectors.close.models')


# UpdateLeadInput replaces selected fields on one lead; omitted pointers preserve existing values.
@dataclass(frozen=True, slots=True)
class UpdateLeadInput:
    # LeadID identifies the Close lead to change.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Name replaces the lead's name when present.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Description replaces the lead's description when present; empty clears it.
    description: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateLeadInput, '__module__', 'dex_connectors.close.models')


# DeleteContactInput identifies one contact to remove.
@dataclass(frozen=True, slots=True)
class DeleteContactInput:
    # ContactID is the Close cont_ identifier.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})


setattr(DeleteContactInput, '__module__', 'dex_connectors.close.models')


# DeletedContact confirms that a contact is absent.
@dataclass(frozen=True, slots=True)
class DeletedContact:
    # ContactID identifies the absent contact.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})


setattr(DeletedContact, '__module__', 'dex_connectors.close.models')


# UpdateContactInput replaces selected contact fields.
@dataclass(frozen=True, slots=True)
class UpdateContactInput:
    # ContactID identifies the contact to change.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # Name replaces the contact name when present.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Title replaces the contact title when present; empty clears it.
    title: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateContactInput, '__module__', 'dex_connectors.close.models')


# DeleteOpportunityInput identifies one opportunity to remove.
@dataclass(frozen=True, slots=True)
class DeleteOpportunityInput:
    # OpportunityID identifies the opportunity to remove.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})


setattr(DeleteOpportunityInput, '__module__', 'dex_connectors.close.models')


# DeletedOpportunity confirms that an opportunity is absent.
@dataclass(frozen=True, slots=True)
class DeletedOpportunity:
    # OpportunityID identifies the absent opportunity.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})


setattr(DeletedOpportunity, '__module__', 'dex_connectors.close.models')


# UpdateOpportunityInput replaces selected fields of one opportunity.
@dataclass(frozen=True, slots=True)
class UpdateOpportunityInput:
    # OpportunityID identifies the opportunity to change.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})
    # ValueCents replaces the monetary value when present, including zero.
    value_cents: int | None = _dataclass_field(default=None, metadata={'dex_json_name': 'valueCents', 'dex_json_omit_default': True})
    # StatusID replaces the opportunity stage when present.
    status_id: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'statusId', 'dex_json_omit_default': True})


setattr(UpdateOpportunityInput, '__module__', 'dex_connectors.close.models')


# DeleteTaskInput identifies one task to remove.
@dataclass(frozen=True, slots=True)
class DeleteTaskInput:
    # TaskID identifies the task to remove.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})


setattr(DeleteTaskInput, '__module__', 'dex_connectors.close.models')


# DeletedTask confirms that a task is absent.
@dataclass(frozen=True, slots=True)
class DeletedTask:
    # TaskID identifies the absent task.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})


setattr(DeletedTask, '__module__', 'dex_connectors.close.models')


# UpdateTaskInput replaces selected task fields.
@dataclass(frozen=True, slots=True)
class UpdateTaskInput:
    # TaskID identifies the task to change.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})
    # Text replaces the task description when present.
    text: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # IsComplete replaces the completion state when present.
    is_complete: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'isComplete', 'dex_json_omit_default': True})
    # Date replaces the due date when present as YYYY-MM-DD.
    date: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # AssignedTo replaces the assignee with a Close user ID when present.
    assigned_to: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'assignedTo', 'dex_json_omit_default': True})


setattr(UpdateTaskInput, '__module__', 'dex_connectors.close.models')


# DeleteNoteInput identifies a note to remove.
@dataclass(frozen=True, slots=True)
class DeleteNoteInput:
    # NoteID identifies the note to remove.
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})


setattr(DeleteNoteInput, '__module__', 'dex_connectors.close.models')


# DeletedNote confirms that a note is absent.
@dataclass(frozen=True, slots=True)
class DeletedNote:
    # NoteID identifies the absent note.
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})


setattr(DeletedNote, '__module__', 'dex_connectors.close.models')


# UpdateNoteInput replaces selected note fields.
@dataclass(frozen=True, slots=True)
class UpdateNoteInput:
    # NoteID identifies the note to change.
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})
    # Note replaces the plaintext body when present.
    note: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Title replaces the title when present; empty clears it.
    title: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Pinned replaces the pinned state when present.
    pinned: bool | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateNoteInput, '__module__', 'dex_connectors.close.models')


# DeleteCallInput identifies a call activity to remove.
@dataclass(frozen=True, slots=True)
class DeleteCallInput:
    # CallID identifies the call activity to remove.
    call_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'callId'})


setattr(DeleteCallInput, '__module__', 'dex_connectors.close.models')


# DeletedCall confirms that a call activity is absent.
@dataclass(frozen=True, slots=True)
class DeletedCall:
    # CallID identifies the absent call.
    call_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'callId'})


setattr(DeletedCall, '__module__', 'dex_connectors.close.models')


# UpdateCallInput replaces selected call fields.
@dataclass(frozen=True, slots=True)
class UpdateCallInput:
    # CallID identifies the call activity to change.
    call_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'callId'})
    # Note replaces the plaintext note when present.
    note: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # OutcomeID replaces the Close call outcome when present.
    outcome_id: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'outcomeId', 'dex_json_omit_default': True})


setattr(UpdateCallInput, '__module__', 'dex_connectors.close.models')


# DeleteEmailInput identifies an email activity to remove.
@dataclass(frozen=True, slots=True)
class DeleteEmailInput:
    # EmailID identifies the activity.
    email_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailId'})


setattr(DeleteEmailInput, '__module__', 'dex_connectors.close.models')


# DeletedEmail confirms that an email activity is absent.
@dataclass(frozen=True, slots=True)
class DeletedEmail:
    # EmailID identifies the absent email.
    email_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailId'})


setattr(DeletedEmail, '__module__', 'dex_connectors.close.models')


# UpdateEmailDraftInput replaces content on an existing draft without sending it.
@dataclass(frozen=True, slots=True)
class UpdateEmailDraftInput:
    # EmailID identifies the draft.
    email_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailId'})
    # Subject replaces the subject when present.
    subject: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # BodyText replaces the plaintext content when present.
    body_text: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'bodyText', 'dex_json_omit_default': True})


setattr(UpdateEmailDraftInput, '__module__', 'dex_connectors.close.models')


# DeleteSMSInput identifies an SMS activity to remove.
@dataclass(frozen=True, slots=True)
class DeleteSMSInput:
    # SMSID identifies the activity.
    sms_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'smsId'})


setattr(DeleteSMSInput, '__module__', 'dex_connectors.close.models')


# DeletedSMS confirms that an SMS activity is absent.
@dataclass(frozen=True, slots=True)
class DeletedSMS:
    # SMSID identifies the absent SMS.
    sms_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'smsId'})


setattr(DeletedSMS, '__module__', 'dex_connectors.close.models')


# UpdateSMSDraftInput replaces text on an existing draft without sending it.
@dataclass(frozen=True, slots=True)
class UpdateSMSDraftInput:
    # SMSID identifies the draft.
    sms_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'smsId'})
    # Text replaces the message content.
    text: str = ''


setattr(UpdateSMSDraftInput, '__module__', 'dex_connectors.close.models')


# DeleteMeetingInput identifies a meeting activity to remove.
@dataclass(frozen=True, slots=True)
class DeleteMeetingInput:
    # MeetingID identifies the activity.
    meeting_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'meetingId'})


setattr(DeleteMeetingInput, '__module__', 'dex_connectors.close.models')


# DeletedMeeting confirms that a meeting activity is absent.
@dataclass(frozen=True, slots=True)
class DeletedMeeting:
    # MeetingID identifies the absent meeting.
    meeting_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'meetingId'})


setattr(DeletedMeeting, '__module__', 'dex_connectors.close.models')


# UpdateMeetingInput replaces selected fields on a meeting activity.
@dataclass(frozen=True, slots=True)
class UpdateMeetingInput:
    # MeetingID identifies the activity.
    meeting_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'meetingId'})
    # UserNoteHTML replaces the rich text note when present; empty clears it.
    user_note_html: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'userNoteHTML', 'dex_json_omit_default': True})
    # OutcomeID replaces the Close meeting outcome when present.
    outcome_id: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'outcomeId', 'dex_json_omit_default': True})


setattr(UpdateMeetingInput, '__module__', 'dex_connectors.close.models')


# SendEmailDraftInput identifies an existing email draft to send.
@dataclass(frozen=True, slots=True)
class SendEmailDraftInput:
    # EmailID is the Close acti_ identifier of a draft email.
    email_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailId'})


setattr(SendEmailDraftInput, '__module__', 'dex_connectors.close.models')


# SendSMSDraftInput identifies an existing SMS draft to send.
@dataclass(frozen=True, slots=True)
class SendSMSDraftInput:
    # SMSID is the Close acti_ identifier of a draft SMS.
    sms_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'smsId'})


setattr(SendSMSDraftInput, '__module__', 'dex_connectors.close.models')


# CreateSMSInput creates a draft or sends an outbound SMS from Close.
@dataclass(frozen=True, slots=True)
class CreateSMSInput:
    # LeadID identifies the parent lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Status is draft or outbox; outbox sends the SMS.
    status: str = ''
    # LocalPhone is a Close internal E.164 sender number.
    local_phone: str = _dataclass_field(default='', metadata={'dex_json_name': 'localPhone'})
    # RemotePhone is the recipient E.164 number.
    remote_phone: str = _dataclass_field(default='', metadata={'dex_json_name': 'remotePhone'})
    # Text is nonempty SMS content.
    text: str = ''


setattr(CreateSMSInput, '__module__', 'dex_connectors.close.models')


# CreateEmailInput creates a draft or sends an email from Close.
@dataclass(frozen=True, slots=True)
class CreateEmailInput:
    # LeadID identifies the parent lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Status is draft or outbox; outbox sends the email.
    status: str = ''
    # Sender is required for outbox and must be an email address.
    sender: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # To contains one or more recipient email addresses.
    to: tuple[str, ...] = ()
    # Subject is the nonempty subject, at most 1000 characters.
    subject: str = ''
    # BodyText is nonempty plaintext content, at most 1048576 characters.
    body_text: str = _dataclass_field(default='', metadata={'dex_json_name': 'bodyText'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'to', _replace_nil_slices(self.to, 1))


CreateEmailInput.__annotations__['to'] = tuple[str, ...] | None
CreateEmailInput.__dataclass_fields__['to'].type = tuple[str, ...] | None
setattr(CreateEmailInput, '__module__', 'dex_connectors.close.models')


# LogCallInput supplies an external call to record on a lead.
@dataclass(frozen=True, slots=True)
class LogCallInput:
    # LeadID identifies the existing lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Direction is inbound or outbound.
    direction: str = ''
    # DurationSeconds is the duration in seconds, from zero through 604800.
    duration_seconds: int = _dataclass_field(default=0, metadata={'dex_json_name': 'durationSeconds'})
    # Phone is an optional E.164 number, such as +16505551234.
    phone: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Note is optional plaintext context for the logged call.
    note: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(LogCallInput, '__module__', 'dex_connectors.close.models')


# CreateNoteInput supplies a plaintext note on an existing lead.
@dataclass(frozen=True, slots=True)
class CreateNoteInput:
    # LeadID identifies the parent lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Note is the nonempty plaintext body.
    note: str = ''
    # Title is an optional display title.
    title: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Pinned creates a pinned note when true.
    pinned: bool = _dataclass_field(default=False, metadata={'dex_json_omit_default': True})


setattr(CreateNoteInput, '__module__', 'dex_connectors.close.models')


# CreateTaskInput supplies fields for a new lead task.
@dataclass(frozen=True, slots=True)
class CreateTaskInput:
    # LeadID identifies the existing lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Text is a nonempty task description.
    text: str = ''
    # AssignedTo optionally identifies a Close user; blank uses the connection user.
    assigned_to: str = _dataclass_field(default='', metadata={'dex_json_name': 'assignedTo', 'dex_json_omit_default': True})
    # Date optionally sets an ISO 8601 due date as YYYY-MM-DD; blank uses Close's default.
    date: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateTaskInput, '__module__', 'dex_connectors.close.models')


# CreateOpportunityInput supplies fields for a new opportunity.
@dataclass(frozen=True, slots=True)
class CreateOpportunityInput:
    # LeadID identifies an existing lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # ValueCents is optional monetary value in cents; a present zero sets a zero-value deal.
    value_cents: int | None = _dataclass_field(default=None, metadata={'dex_json_name': 'valueCents', 'dex_json_omit_default': True})
    # StatusID optionally selects an opportunity stage; blank uses Close's first status.
    status_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'statusId', 'dex_json_omit_default': True})
    # ValuePeriod is one_time, monthly, or annual; blank uses one_time.
    value_period: str = _dataclass_field(default='', metadata={'dex_json_name': 'valuePeriod', 'dex_json_omit_default': True})


setattr(CreateOpportunityInput, '__module__', 'dex_connectors.close.models')


# CreateLeadInput supplies the fields for a new Close lead.
@dataclass(frozen=True, slots=True)
class CreateLeadInput:
    # Name is the lead's nonempty display name.
    name: str = ''
    # Description is optional free text.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateLeadInput, '__module__', 'dex_connectors.close.models')


# CreateContactInput supplies a name and existing parent lead for a new contact.
@dataclass(frozen=True, slots=True)
class CreateContactInput:
    # LeadID identifies the existing parent lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Name is the contact's nonempty display name.
    name: str = ''
    # Title is an optional job title.
    title: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateContactInput, '__module__', 'dex_connectors.close.models')
