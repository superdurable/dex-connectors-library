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
