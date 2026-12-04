// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// CallActivity identifies a recorded Close call and its result.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct CallActivity {
    /// ID is the provider-assigned activity identifier.
    #[serde(rename = "id")]
    pub id: String,
    /// LeadID identifies the parent lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Direction is inbound or outbound.
    #[serde(rename = "direction")]
    pub direction: String,
    /// Status is the provider's call state.
    #[serde(rename = "status")]
    pub status: String,
    /// DurationSeconds is the optional call duration in seconds.
    #[serde(rename = "durationSeconds")]
    pub duration_seconds: Option<i64>,
    /// Note is the plaintext call note.
    #[serde(rename = "note")]
    pub note: String,
}

/// CallPage contains a bounded page of call activities.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct CallPage {
    /// Calls contains the returned call activities.
    #[serde(rename = "calls")]
    pub calls: Vec<CallActivity>,
    /// HasMore reports whether another page exists.
    #[serde(rename = "hasMore")]
    pub has_more: bool,
}

/// Contact identifies a person and the lead that owns them.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct Contact {
    /// ID is Close's contact identifier.
    #[serde(rename = "id")]
    pub id: String,
    /// Name is the contact's name or display name.
    #[serde(rename = "name")]
    pub name: String,
    /// LeadID is the parent lead identifier.
    #[serde(rename = "leadId")]
    pub lead_id: String,
}

/// ContactPage contains a bounded contact page.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct ContactPage {
    /// Contacts holds the returned contacts.
    #[serde(rename = "contacts")]
    pub contacts: Vec<Contact>,
    /// HasMore reports whether another page exists.
    #[serde(rename = "hasMore")]
    pub has_more: bool,
}

/// EmailActivity contains the public fields needed to work with a Close email.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct EmailActivity {
    /// ID is the provider-assigned activity identifier.
    #[serde(rename = "id")]
    pub id: String,
    /// LeadID identifies the parent lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Status is draft, outbox, scheduled, sent, inbox, or error.
    #[serde(rename = "status")]
    pub status: String,
    /// Subject is the email subject.
    #[serde(rename = "subject")]
    pub subject: String,
    /// BodyText is the plaintext message body.
    #[serde(rename = "bodyText")]
    pub body_text: String,
    /// Sender is the sending email address.
    #[serde(rename = "sender")]
    pub sender: String,
    /// To contains recipient addresses.
    #[serde(rename = "to")]
    pub to: Vec<String>,
}

/// EmailPage contains a bounded page of email activities.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct EmailPage {
    /// Emails contains the returned activities.
    #[serde(rename = "emails")]
    pub emails: Vec<EmailActivity>,
    /// HasMore reports whether another page exists.
    #[serde(rename = "hasMore")]
    pub has_more: bool,
}

/// GetCallInput identifies a single Close call activity.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct GetCallInput {
    /// CallID is the Close acti_ identifier.
    #[serde(rename = "callId")]
    pub call_id: String,
}

/// GetContactInput identifies one Close contact.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct GetContactInput {
    /// ContactID is the Close cont_ identifier.
    #[serde(rename = "contactId")]
    pub contact_id: String,
}

/// GetEmailInput identifies a Close email activity.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct GetEmailInput {
    /// EmailID is the Close acti_ identifier.
    #[serde(rename = "emailId")]
    pub email_id: String,
}

/// GetLeadInput identifies one Close lead.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct GetLeadInput {
    /// LeadID is the Close lead_ identifier.
    #[serde(rename = "leadId")]
    pub lead_id: String,
}

/// GetMeetingInput identifies a Close meeting activity.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct GetMeetingInput {
    /// MeetingID is the Close acti_ identifier.
    #[serde(rename = "meetingId")]
    pub meeting_id: String,
}

/// GetNoteInput identifies one Close note activity.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct GetNoteInput {
    /// NoteID is the Close acti_ identifier.
    #[serde(rename = "noteId")]
    pub note_id: String,
}

/// GetOpportunityInput identifies a single Close opportunity.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct GetOpportunityInput {
    /// OpportunityID is the Close oppo_ identifier.
    #[serde(rename = "opportunityId")]
    pub opportunity_id: String,
}

/// GetSMSInput identifies a Close SMS activity.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct GetSMSInput {
    /// SMSID is the Close acti_ identifier.
    #[serde(rename = "smsId")]
    pub sms_id: String,
}

/// GetTaskInput identifies a single Close task.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct GetTaskInput {
    /// TaskID is the Close task_ identifier.
    #[serde(rename = "taskId")]
    pub task_id: String,
}

/// Lead identifies a Close lead and its display name.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct Lead {
    /// ID is the provider-assigned resource identity.
    #[serde(rename = "id")]
    pub id: String,
    /// Name is the resource display name.
    #[serde(rename = "name")]
    pub name: String,
}

/// LeadPage contains one page and a continuation flag.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct LeadPage {
    /// Leads contains the returned Close lead records.
    #[serde(rename = "leads")]
    pub leads: Vec<Lead>,
    /// HasMore reports whether another lead page exists.
    #[serde(rename = "hasMore")]
    pub has_more: bool,
}

/// ListCallsInput selects a page of calls on one lead.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct ListCallsInput {
    /// LeadID identifies the parent lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Skip is the zero-based offset.
    #[serde(rename = "skip")]
    pub skip: i64,
    /// Limit caps calls; zero uses 100.
    #[serde(rename = "limit")]
    pub limit: i64,
}

/// ListContactsInput selects a page under one lead.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct ListContactsInput {
    /// LeadID is the parent lead identifier.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Skip is the zero-based offset.
    #[serde(rename = "skip")]
    pub skip: i64,
    /// Limit caps returned contacts; zero uses 100.
    #[serde(rename = "limit")]
    pub limit: i64,
}

/// ListEmailsInput selects a page of emails on one lead.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct ListEmailsInput {
    /// LeadID identifies the parent lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Skip is the zero-based offset.
    #[serde(rename = "skip")]
    pub skip: i64,
    /// Limit caps emails; zero uses 100.
    #[serde(rename = "limit")]
    pub limit: i64,
}

/// ListLeadsInput selects one Close lead page.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct ListLeadsInput {
    /// Skip is the zero-based offset into the lead list.
    #[serde(rename = "skip")]
    pub skip: i64,
    /// Limit caps leads returned; zero uses 100.
    #[serde(rename = "limit")]
    pub limit: i64,
}

/// ListMeetingsInput selects a page of meetings on one lead.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct ListMeetingsInput {
    /// LeadID identifies the parent lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Skip is the zero-based offset.
    #[serde(rename = "skip")]
    pub skip: i64,
    /// Limit caps meetings; zero uses 100.
    #[serde(rename = "limit")]
    pub limit: i64,
}

/// ListNotesInput selects a page of notes on one lead.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct ListNotesInput {
    /// LeadID identifies the parent lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Skip is the zero-based offset.
    #[serde(rename = "skip")]
    pub skip: i64,
    /// Limit caps notes; zero uses 100.
    #[serde(rename = "limit")]
    pub limit: i64,
}

/// ListOpportunitiesInput selects a page under one lead.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct ListOpportunitiesInput {
    /// LeadID identifies the parent lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Skip is the zero-based offset.
    #[serde(rename = "skip")]
    pub skip: i64,
    /// Limit caps records; zero uses 100.
    #[serde(rename = "limit")]
    pub limit: i64,
}

/// ListSMSInput selects a page of SMS activities on one lead.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct ListSMSInput {
    /// LeadID identifies the parent lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Skip is the zero-based offset.
    #[serde(rename = "skip")]
    pub skip: i64,
    /// Limit caps messages; zero uses 100.
    #[serde(rename = "limit")]
    pub limit: i64,
}

/// ListTasksInput selects a page of lead tasks.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct ListTasksInput {
    /// LeadID identifies the parent lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Skip is the zero-based offset.
    #[serde(rename = "skip")]
    pub skip: i64,
    /// Limit caps records; zero uses 100.
    #[serde(rename = "limit")]
    pub limit: i64,
}

/// MeetingActivity contains a Close meeting and its user supplied note.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct MeetingActivity {
    /// ID is the provider-assigned activity identifier.
    #[serde(rename = "id")]
    pub id: String,
    /// LeadID identifies the parent lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Title is the meeting title.
    #[serde(rename = "title")]
    pub title: String,
    /// Status is the provider's meeting state.
    #[serde(rename = "status")]
    pub status: String,
    /// StartsAt is the provider timestamp for the meeting start.
    #[serde(rename = "startsAt")]
    pub starts_at: String,
    /// EndsAt is the provider timestamp for the meeting end.
    #[serde(rename = "endsAt")]
    pub ends_at: String,
    /// UserNoteHTML is the rich text note on the meeting.
    #[serde(rename = "userNoteHTML")]
    pub user_note_html: String,
}

/// MeetingPage contains a bounded page of meeting activities.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct MeetingPage {
    /// Meetings contains the returned activities.
    #[serde(rename = "meetings")]
    pub meetings: Vec<MeetingActivity>,
    /// HasMore reports whether another page exists.
    #[serde(rename = "hasMore")]
    pub has_more: bool,
}

/// Note identifies a plaintext Close note activity on a lead.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct Note {
    /// ID is the provider-assigned activity identifier.
    #[serde(rename = "id")]
    pub id: String,
    /// LeadID identifies the parent lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Note contains the plaintext body.
    #[serde(rename = "note")]
    pub note: String,
    /// Title is the optional note title.
    #[serde(rename = "title")]
    pub title: String,
    /// Pinned reports whether the note is pinned.
    #[serde(rename = "pinned")]
    pub pinned: bool,
}

/// NotePage contains a bounded page of note activities.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct NotePage {
    /// Notes contains the returned notes.
    #[serde(rename = "notes")]
    pub notes: Vec<Note>,
    /// HasMore reports whether another page exists.
    #[serde(rename = "hasMore")]
    pub has_more: bool,
}

/// Opportunity identifies a Close deal and its monetary value in cents.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct Opportunity {
    /// ID is the provider-assigned opportunity identifier.
    #[serde(rename = "id")]
    pub id: String,
    /// LeadID identifies the lead that owns the opportunity.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// ValueCents is the optional monetary value in the organization's currency, in cents.
    #[serde(rename = "valueCents")]
    pub value_cents: Option<i64>,
    /// StatusID identifies the current opportunity stage.
    #[serde(rename = "statusId")]
    pub status_id: String,
}

/// OpportunityPage contains a bounded page of opportunities.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct OpportunityPage {
    /// Opportunities contains the returned records.
    #[serde(rename = "opportunities")]
    pub opportunities: Vec<Opportunity>,
    /// HasMore reports whether another page exists.
    #[serde(rename = "hasMore")]
    pub has_more: bool,
}

/// SMSActivity contains a Close SMS activity.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct SMSActivity {
    /// ID is the provider-assigned activity identifier.
    #[serde(rename = "id")]
    pub id: String,
    /// LeadID identifies the parent lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Status is the Close delivery state.
    #[serde(rename = "status")]
    pub status: String,
    /// Text is the message content.
    #[serde(rename = "text")]
    pub text: String,
    /// LocalPhone is the sender E.164 number.
    #[serde(rename = "localPhone")]
    pub local_phone: String,
    /// RemotePhone is the recipient E.164 number.
    #[serde(rename = "remotePhone")]
    pub remote_phone: String,
}

/// SMSPage contains a bounded page of SMS activities.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct SMSPage {
    /// Messages contains the returned activities.
    #[serde(rename = "messages")]
    pub messages: Vec<SMSActivity>,
    /// HasMore reports whether another page exists.
    #[serde(rename = "hasMore")]
    pub has_more: bool,
}

/// Task identifies a Close lead task and its completion state.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct Task {
    /// ID is the provider-assigned task identifier.
    #[serde(rename = "id")]
    pub id: String,
    /// LeadID identifies the parent lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Text is the task's description.
    #[serde(rename = "text")]
    pub text: String,
    /// IsComplete reports whether the task has been completed.
    #[serde(rename = "isComplete")]
    pub is_complete: bool,
}

/// TaskPage contains a bounded page of Close tasks.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct TaskPage {
    /// Tasks contains the returned task records.
    #[serde(rename = "tasks")]
    pub tasks: Vec<Task>,
    /// HasMore reports whether another page exists.
    #[serde(rename = "hasMore")]
    pub has_more: bool,
}

/// DeleteLeadInput identifies one lead to remove.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct DeleteLeadInput {
    /// LeadID identifies the Close lead and its child records.
    #[serde(rename = "leadId")]
    pub lead_id: String,
}

/// DeletedLead confirms that a lead is absent after deletion.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct DeletedLead {
    /// LeadID identifies the absent lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
}

/// DeleteContactInput identifies one contact to remove.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct DeleteContactInput {
    /// ContactID is the Close cont_ identifier.
    #[serde(rename = "contactId")]
    pub contact_id: String,
}

/// DeletedContact confirms that a contact is absent.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct DeletedContact {
    /// ContactID identifies the absent contact.
    #[serde(rename = "contactId")]
    pub contact_id: String,
}

/// DeleteOpportunityInput identifies one opportunity to remove.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct DeleteOpportunityInput {
    /// OpportunityID identifies the opportunity to remove.
    #[serde(rename = "opportunityId")]
    pub opportunity_id: String,
}

/// DeletedOpportunity confirms that an opportunity is absent.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct DeletedOpportunity {
    /// OpportunityID identifies the absent opportunity.
    #[serde(rename = "opportunityId")]
    pub opportunity_id: String,
}

/// DeleteTaskInput identifies one task to remove.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct DeleteTaskInput {
    /// TaskID identifies the task to remove.
    #[serde(rename = "taskId")]
    pub task_id: String,
}

/// DeletedTask confirms that a task is absent.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct DeletedTask {
    /// TaskID identifies the absent task.
    #[serde(rename = "taskId")]
    pub task_id: String,
}

/// DeleteNoteInput identifies a note to remove.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct DeleteNoteInput {
    /// NoteID identifies the note to remove.
    #[serde(rename = "noteId")]
    pub note_id: String,
}

/// DeletedNote confirms that a note is absent.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct DeletedNote {
    /// NoteID identifies the absent note.
    #[serde(rename = "noteId")]
    pub note_id: String,
}

/// DeleteCallInput identifies a call activity to remove.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct DeleteCallInput {
    /// CallID identifies the call activity to remove.
    #[serde(rename = "callId")]
    pub call_id: String,
}

/// DeletedCall confirms that a call activity is absent.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct DeletedCall {
    /// CallID identifies the absent call.
    #[serde(rename = "callId")]
    pub call_id: String,
}

/// DeleteEmailInput identifies an email activity to remove.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct DeleteEmailInput {
    /// EmailID identifies the activity.
    #[serde(rename = "emailId")]
    pub email_id: String,
}

/// DeletedEmail confirms that an email activity is absent.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct DeletedEmail {
    /// EmailID identifies the absent email.
    #[serde(rename = "emailId")]
    pub email_id: String,
}

/// DeleteSMSInput identifies an SMS activity to remove.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct DeleteSMSInput {
    /// SMSID identifies the activity.
    #[serde(rename = "smsId")]
    pub sms_id: String,
}

/// DeletedSMS confirms that an SMS activity is absent.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct DeletedSMS {
    /// SMSID identifies the absent SMS.
    #[serde(rename = "smsId")]
    pub sms_id: String,
}

/// DeleteMeetingInput identifies a meeting activity to remove.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct DeleteMeetingInput {
    /// MeetingID identifies the activity.
    #[serde(rename = "meetingId")]
    pub meeting_id: String,
}

/// DeletedMeeting confirms that a meeting activity is absent.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct DeletedMeeting {
    /// MeetingID identifies the absent meeting.
    #[serde(rename = "meetingId")]
    pub meeting_id: String,
}

/// UpdateCallInput replaces selected call fields.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct UpdateCallInput {
    /// CallID identifies the call activity to change.
    #[serde(rename = "callId")]
    pub call_id: String,
    /// Note replaces the plaintext note when present.
    #[serde(rename = "note", skip_serializing_if = "Option::is_none")]
    pub note: Option<String>,
    /// OutcomeID replaces the Close call outcome when present.
    #[serde(rename = "outcomeId", skip_serializing_if = "Option::is_none")]
    pub outcome_id: Option<String>,
}

/// UpdateContactInput replaces selected contact fields.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct UpdateContactInput {
    /// ContactID identifies the contact to change.
    #[serde(rename = "contactId")]
    pub contact_id: String,
    /// Name replaces the contact name when present.
    #[serde(rename = "name", skip_serializing_if = "Option::is_none")]
    pub name: Option<String>,
    /// Title replaces the contact title when present; empty clears it.
    #[serde(rename = "title", skip_serializing_if = "Option::is_none")]
    pub title: Option<String>,
}

/// UpdateEmailDraftInput replaces content on an existing draft without sending it.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct UpdateEmailDraftInput {
    /// EmailID identifies the draft.
    #[serde(rename = "emailId")]
    pub email_id: String,
    /// Subject replaces the subject when present.
    #[serde(rename = "subject", skip_serializing_if = "Option::is_none")]
    pub subject: Option<String>,
    /// BodyText replaces the plaintext content when present.
    #[serde(rename = "bodyText", skip_serializing_if = "Option::is_none")]
    pub body_text: Option<String>,
}

/// UpdateLeadInput replaces selected fields on one lead; omitted pointers preserve existing values.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct UpdateLeadInput {
    /// LeadID identifies the Close lead to change.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Name replaces the lead's name when present.
    #[serde(rename = "name", skip_serializing_if = "Option::is_none")]
    pub name: Option<String>,
    /// Description replaces the lead's description when present; empty clears it.
    #[serde(rename = "description", skip_serializing_if = "Option::is_none")]
    pub description: Option<String>,
}

/// UpdateMeetingInput replaces selected fields on a meeting activity.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct UpdateMeetingInput {
    /// MeetingID identifies the activity.
    #[serde(rename = "meetingId")]
    pub meeting_id: String,
    /// UserNoteHTML replaces the rich text note when present; empty clears it.
    #[serde(rename = "userNoteHTML", skip_serializing_if = "Option::is_none")]
    pub user_note_html: Option<String>,
    /// OutcomeID replaces the Close meeting outcome when present.
    #[serde(rename = "outcomeId", skip_serializing_if = "Option::is_none")]
    pub outcome_id: Option<String>,
}

/// UpdateNoteInput replaces selected note fields.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct UpdateNoteInput {
    /// NoteID identifies the note to change.
    #[serde(rename = "noteId")]
    pub note_id: String,
    /// Note replaces the plaintext body when present.
    #[serde(rename = "note", skip_serializing_if = "Option::is_none")]
    pub note: Option<String>,
    /// Title replaces the title when present; empty clears it.
    #[serde(rename = "title", skip_serializing_if = "Option::is_none")]
    pub title: Option<String>,
    /// Pinned replaces the pinned state when present.
    #[serde(rename = "pinned", skip_serializing_if = "Option::is_none")]
    pub pinned: Option<bool>,
}

/// UpdateOpportunityInput replaces selected fields of one opportunity.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct UpdateOpportunityInput {
    /// OpportunityID identifies the opportunity to change.
    #[serde(rename = "opportunityId")]
    pub opportunity_id: String,
    /// ValueCents replaces the monetary value when present, including zero.
    #[serde(rename = "valueCents", skip_serializing_if = "Option::is_none")]
    pub value_cents: Option<i64>,
    /// StatusID replaces the opportunity stage when present.
    #[serde(rename = "statusId", skip_serializing_if = "Option::is_none")]
    pub status_id: Option<String>,
}

/// UpdateSMSDraftInput replaces text on an existing draft without sending it.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct UpdateSMSDraftInput {
    /// SMSID identifies the draft.
    #[serde(rename = "smsId")]
    pub sms_id: String,
    /// Text replaces the message content.
    #[serde(rename = "text")]
    pub text: String,
}

/// UpdateTaskInput replaces selected task fields.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct UpdateTaskInput {
    /// TaskID identifies the task to change.
    #[serde(rename = "taskId")]
    pub task_id: String,
    /// Text replaces the task description when present.
    #[serde(rename = "text", skip_serializing_if = "Option::is_none")]
    pub text: Option<String>,
    /// IsComplete replaces the completion state when present.
    #[serde(rename = "isComplete", skip_serializing_if = "Option::is_none")]
    pub is_complete: Option<bool>,
    /// Date replaces the due date when present as YYYY-MM-DD.
    #[serde(rename = "date", skip_serializing_if = "Option::is_none")]
    pub date: Option<String>,
    /// AssignedTo replaces the assignee with a Close user ID when present.
    #[serde(rename = "assignedTo", skip_serializing_if = "Option::is_none")]
    pub assigned_to: Option<String>,
}

/// CreateLeadInput supplies the fields for a new Close lead.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct CreateLeadInput {
    /// Name is the lead's nonempty display name.
    #[serde(rename = "name")]
    pub name: String,
    /// Description is optional free text.
    #[serde(rename = "description", skip_serializing_if = "Option::is_none")]
    pub description: Option<String>,
}

/// CreateContactInput supplies a name and existing parent lead for a new contact.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct CreateContactInput {
    /// LeadID identifies the existing parent lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Name is the contact's nonempty display name.
    #[serde(rename = "name")]
    pub name: String,
    /// Title is an optional job title.
    #[serde(rename = "title", skip_serializing_if = "Option::is_none")]
    pub title: Option<String>,
}

/// CreateOpportunityInput supplies fields for a new opportunity.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct CreateOpportunityInput {
    /// LeadID identifies an existing lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// ValueCents is optional monetary value in cents; a present zero sets a zero-value deal.
    #[serde(rename = "valueCents", skip_serializing_if = "Option::is_none")]
    pub value_cents: Option<i64>,
    /// StatusID optionally selects an opportunity stage; blank uses Close's first status.
    #[serde(rename = "statusId", skip_serializing_if = "Option::is_none")]
    pub status_id: Option<String>,
    /// ValuePeriod is one_time, monthly, or annual; blank uses one_time.
    #[serde(rename = "valuePeriod", skip_serializing_if = "Option::is_none")]
    pub value_period: Option<String>,
}

/// CreateTaskInput supplies fields for a new lead task.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct CreateTaskInput {
    /// LeadID identifies the existing lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Text is a nonempty task description.
    #[serde(rename = "text")]
    pub text: String,
    /// AssignedTo optionally identifies a Close user; blank uses the connection user.
    #[serde(rename = "assignedTo", skip_serializing_if = "Option::is_none")]
    pub assigned_to: Option<String>,
    /// Date optionally sets an ISO 8601 due date as YYYY-MM-DD; blank uses Close's default.
    #[serde(rename = "date", skip_serializing_if = "Option::is_none")]
    pub date: Option<String>,
}

/// CreateNoteInput supplies a plaintext note on an existing lead.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct CreateNoteInput {
    /// LeadID identifies the parent lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Note is the nonempty plaintext body.
    #[serde(rename = "note")]
    pub note: String,
    /// Title is an optional display title.
    #[serde(rename = "title", skip_serializing_if = "Option::is_none")]
    pub title: Option<String>,
    /// Pinned creates a pinned note when true.
    #[serde(rename = "pinned", skip_serializing_if = "Option::is_none")]
    pub pinned: Option<bool>,
}

/// LogCallInput supplies an external call to record on a lead.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct LogCallInput {
    /// LeadID identifies the existing lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Direction is inbound or outbound.
    #[serde(rename = "direction")]
    pub direction: String,
    /// DurationSeconds is the duration in seconds, from zero through 604800.
    #[serde(rename = "durationSeconds")]
    pub duration_seconds: i64,
    /// Phone is an optional E.164 number, such as +16505551234.
    #[serde(rename = "phone", skip_serializing_if = "Option::is_none")]
    pub phone: Option<String>,
    /// Note is optional plaintext context for the logged call.
    #[serde(rename = "note", skip_serializing_if = "Option::is_none")]
    pub note: Option<String>,
}

/// CreateEmailInput creates a draft or sends an email from Close.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct CreateEmailInput {
    /// LeadID identifies the parent lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Status is draft or outbox; outbox sends the email.
    #[serde(rename = "status")]
    pub status: String,
    /// Sender is required for outbox and must be an email address.
    #[serde(rename = "sender", skip_serializing_if = "Option::is_none")]
    pub sender: Option<String>,
    /// To contains one or more recipient email addresses.
    #[serde(rename = "to")]
    pub to: Vec<String>,
    /// Subject is the nonempty subject, at most 1000 characters.
    #[serde(rename = "subject")]
    pub subject: String,
    /// BodyText is nonempty plaintext content, at most 1048576 characters.
    #[serde(rename = "bodyText")]
    pub body_text: String,
}

/// SendEmailDraftInput identifies an existing email draft to send.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct SendEmailDraftInput {
    /// EmailID is the Close acti_ identifier of a draft email.
    #[serde(rename = "emailId")]
    pub email_id: String,
}

/// CreateSMSInput creates a draft or sends an outbound SMS from Close.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct CreateSMSInput {
    /// LeadID identifies the parent lead.
    #[serde(rename = "leadId")]
    pub lead_id: String,
    /// Status is draft or outbox; outbox sends the SMS.
    #[serde(rename = "status")]
    pub status: String,
    /// LocalPhone is a Close internal E.164 sender number.
    #[serde(rename = "localPhone")]
    pub local_phone: String,
    /// RemotePhone is the recipient E.164 number.
    #[serde(rename = "remotePhone")]
    pub remote_phone: String,
    /// Text is nonempty SMS content.
    #[serde(rename = "text")]
    pub text: String,
}

/// SendSMSDraftInput identifies an existing SMS draft to send.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct SendSMSDraftInput {
    /// SMSID is the Close acti_ identifier of a draft SMS.
    #[serde(rename = "smsId")]
    pub sms_id: String,
}
