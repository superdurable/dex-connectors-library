// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, failed, generated_definitions, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;
/// Selects one page of thread metadata.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ListInboxThreadsInput {
    /// InboxID is the inbox ID or address.
    #[serde(rename = "inboxId")]
    pub inbox_id: String,
    /// Folders filters by inbox, archive, spam, sent, or trash.
    pub folders: Vec<String>,
    /// Labels filters by up to 50 label IDs.
    pub labels: Vec<String>,
    /// Read filters by all-read or at-least-one-unread.
    pub read: Option<bool>,
    /// Limit is the page size, from 1 through 100.
    pub limit: i64,
    /// After is an exclusive thread ID cursor.
    pub after: String,
    /// Before is an exclusive thread ID cursor.
    pub before: String,
}
/// Searches thread metadata.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct SearchInboxThreadsInput {
    /// InboxID is the inbox ID or address.
    #[serde(rename = "inboxId")]
    pub inbox_id: String,
    /// Folders filters by inbox, archive, spam, sent, or trash.
    pub folders: Vec<String>,
    /// Labels filters by label IDs.
    pub labels: Vec<String>,
    /// Read filters by all-read or at-least-one-unread.
    pub read: Option<bool>,
    /// Limit is the page size.
    pub limit: i64,
    /// After is an exclusive thread ID cursor.
    pub after: String,
    /// Before is an exclusive thread ID cursor.
    pub before: String,
    /// Query searches subject, body, senders, recipients, and attachment names.
    pub query: String,
    /// From matches one or more senders.
    pub from: Vec<String>,
    /// To matches one or more recipients.
    pub to: Vec<String>,
    /// Cc matches one or more CC recipients.
    pub cc: Vec<String>,
    /// Bcc matches one or more BCC recipients.
    pub bcc: Vec<String>,
    /// HasAttachment filters by attachment presence.
    #[serde(rename = "hasAttachment")]
    pub has_attachment: Option<bool>,
    /// StartDate is the inclusive date or ISO 8601 timestamp.
    #[serde(rename = "startDate")]
    pub start_date: String,
    /// EndDate is the inclusive date or ISO 8601 timestamp.
    #[serde(rename = "endDate")]
    pub end_date: String,
}
/// Selects a page of thread email metadata.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ListInboxThreadEmailsInput {
    /// InboxID is the inbox ID or address.
    #[serde(rename = "inboxId")]
    pub inbox_id: String,
    /// ThreadID is the thread ID.
    #[serde(rename = "threadId")]
    pub thread_id: String,
    /// Limit is the page size, from 1 through 100.
    pub limit: i64,
    /// After is an exclusive email ID cursor.
    pub after: String,
    /// Before is an exclusive email ID cursor.
    pub before: String,
}
/// Identifies one email within a thread.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetInboxThreadEmailInput {
    /// InboxID is the inbox ID or address.
    #[serde(rename = "inboxId")]
    pub inbox_id: String,
    /// ThreadID is the thread ID.
    #[serde(rename = "threadId")]
    pub thread_id: String,
    /// EmailID is the email ID.
    #[serde(rename = "emailId")]
    pub email_id: String,
}
/// Selects a page of unsent drafts.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ListInboxDraftsInput {
    /// InboxID is the inbox ID or address.
    #[serde(rename = "inboxId")]
    pub inbox_id: String,
    /// Limit is the page size from 1 to 100.
    pub limit: i64,
    /// After is an exclusive draft ID cursor.
    pub after: String,
    /// Before is an exclusive draft ID cursor.
    pub before: String,
}
/// Identifies one unsent draft.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetInboxDraftInput {
    /// InboxID is the inbox ID or address.
    #[serde(rename = "inboxId")]
    pub inbox_id: String,
    /// DraftID is the draft ID.
    #[serde(rename = "draftId")]
    pub draft_id: String,
}
/// Is safe thread metadata without message bodies.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct InboxThread {
    /// ID is the thread ID.
    pub id: String,
    /// Subject is the latest subject.
    pub subject: String,
    /// Folder is inbox, archive, spam, sent, or trash.
    pub folder: String,
    /// Read reports whether all messages are read.
    pub read: bool,
    /// EmailCount counts messages.
    pub email_count: i64,
    /// HasAttachment reports an attachment on the latest message.
    pub has_attachment: bool,
    /// HasDraft reports an unsent draft.
    pub has_draft: bool,
    /// ReceivedAt is the latest activity timestamp.
    pub received_at: String,
    /// MatchedEmailID is the matching email in a search result.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub matched_email_id: String,
}
fn decode_inbox_thread(fields: &ProviderFields) -> Option<InboxThread> {
    Some(InboxThread {
        id: fields.value_or_default("id")?,
        subject: fields.value_or_default("subject")?,
        folder: fields.value_or_default("folder")?,
        read: fields.value_or_default("read")?,
        email_count: fields.integer("email_count")?,
        has_attachment: fields.value_or_default("has_attachment")?,
        has_draft: fields.value_or_default("has_draft")?,
        received_at: fields.value_or_default("received_at")?,
        matched_email_id: fields.value_or_default("matched_email_id")?,
    })
}
/// Is one page of thread summaries.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct InboxThreadPage {
    /// Data contains thread summaries.
    pub data: Vec<InboxThread>,
    /// HasMore indicates another page exists.
    pub has_more: bool,
}
fn decode_inbox_thread_page(fields: &ProviderFields) -> Option<InboxThreadPage> {
    Some(InboxThreadPage {
        data: fields
            .optional::<Vec<Option<ProviderFields>>>("data")
            .ok()??
            .into_iter()
            .map(|row| decode_inbox_thread(&row.unwrap_or_default()))
            .collect::<Option<_>>()?,
        has_more: fields.value_or_default("has_more")?,
    })
}
/// Exposes message metadata without body or attachments.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct InboxThreadEmail {
    /// ID is the message ID.
    pub id: String,
    /// Direction is inbound or outbound.
    pub direction: String,
    /// From is the sender.
    pub from: String,
    /// To lists recipients.
    pub to: Vec<String>,
    /// Subject is the message subject.
    pub subject: String,
    /// Read reports read state.
    pub read: bool,
    /// ReceivedAt is the arrival or send timestamp.
    pub received_at: String,
}
fn decode_inbox_thread_email(fields: &ProviderFields) -> Option<InboxThreadEmail> {
    Some(InboxThreadEmail {
        id: fields.value_or_default("id")?,
        direction: fields.value_or_default("direction")?,
        from: fields.value_or_default("from")?,
        to: fields
            .optional::<Vec<Option<String>>>("to")
            .ok()?
            .unwrap_or_default()
            .into_iter()
            .map(Option::unwrap_or_default)
            .collect(),
        subject: fields.value_or_default("subject")?,
        read: fields.value_or_default("read")?,
        received_at: fields.value_or_default("received_at")?,
    })
}
/// Is one page of email metadata.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct InboxThreadEmailPage {
    /// Data contains email metadata.
    pub data: Vec<InboxThreadEmail>,
    /// HasMore indicates another page exists.
    pub has_more: bool,
}
fn decode_inbox_thread_email_page(fields: &ProviderFields) -> Option<InboxThreadEmailPage> {
    Some(InboxThreadEmailPage {
        data: fields
            .optional::<Vec<Option<ProviderFields>>>("data")
            .ok()??
            .into_iter()
            .map(|row| decode_inbox_thread_email(&row.unwrap_or_default()))
            .collect::<Option<_>>()?,
        has_more: fields.value_or_default("has_more")?,
    })
}
/// Contains metadata without message bodies or attachments.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct InboxDraft {
    /// ID is the draft ID.
    pub id: String,
    /// Type is standalone or reply.
    pub r#type: String,
    /// ThreadID is the reply thread, if any.
    pub thread_id: String,
    /// ReplyToEmailID is the replied-to email, if any.
    pub reply_to_email_id: String,
    /// Subject is the message subject.
    pub subject: String,
    /// To lists recipients.
    pub to: Vec<String>,
    /// CreatedAt is the creation time.
    pub created_at: String,
    /// UpdatedAt is the latest update time.
    pub updated_at: String,
}
fn decode_inbox_draft(fields: &ProviderFields) -> Option<InboxDraft> {
    Some(InboxDraft {
        id: fields.value_or_default("id")?,
        r#type: fields.value_or_default("type")?,
        thread_id: fields.value_or_default("thread_id")?,
        reply_to_email_id: fields.value_or_default("reply_to_email_id")?,
        subject: fields.value_or_default("subject")?,
        to: fields
            .optional::<Vec<Option<String>>>("to")
            .ok()?
            .unwrap_or_default()
            .into_iter()
            .map(Option::unwrap_or_default)
            .collect(),
        created_at: fields.value_or_default("created_at")?,
        updated_at: fields.value_or_default("updated_at")?,
    })
}
/// Is one page of unsent draft metadata.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct InboxDraftPage {
    /// Data contains draft metadata.
    pub data: Vec<InboxDraft>,
    /// HasMore indicates another page exists.
    pub has_more: bool,
}
fn decode_inbox_draft_page(fields: &ProviderFields) -> Option<InboxDraftPage> {
    Some(InboxDraftPage {
        data: fields
            .optional::<Vec<Option<ProviderFields>>>("data")
            .ok()??
            .into_iter()
            .map(|row| decode_inbox_draft(&row.unwrap_or_default()))
            .collect::<Option<_>>()?,
        has_more: fields.value_or_default("has_more")?,
    })
}
/// The listInboxThreads query bound to a Resend connection.
pub struct ListInboxThreadsOperation(pub(crate) Arc<Client>);
impl Query for ListInboxThreadsOperation {
    type Input = ListInboxThreadsInput;
    type Output = InboxThreadPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListInboxThreads::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return failed(
                "listInboxThreads",
                "defect",
                FailureKind::Validation,
                "Invalid Resend resource selection",
            );
        };
        self.0.read(
            call,
            &self.definition(),
            &path,
            "listed",
            decode_inbox_thread_page,
        )
    }
}
/// Bind listInboxThreads to a named Resend connection and branch targets.
pub fn new_list_inbox_threads_step<I>(
    config: QueryStepConfig<I, ListInboxThreadsOperation>,
) -> Result<QueryStep<I, ListInboxThreadsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// The searchInboxThreads query bound to a Resend connection.
pub struct SearchInboxThreadsOperation(pub(crate) Arc<Client>);
impl Query for SearchInboxThreadsOperation {
    type Input = SearchInboxThreadsInput;
    type Output = InboxThreadPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::SearchInboxThreads::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return failed(
                "searchInboxThreads",
                "defect",
                FailureKind::Validation,
                "Invalid Resend resource selection",
            );
        };
        self.0.read(
            call,
            &self.definition(),
            &path,
            "listed",
            decode_inbox_thread_page,
        )
    }
}
/// Bind searchInboxThreads to a named Resend connection and branch targets.
pub fn new_search_inbox_threads_step<I>(
    config: QueryStepConfig<I, SearchInboxThreadsOperation>,
) -> Result<QueryStep<I, SearchInboxThreadsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// The listInboxThreadEmails query bound to a Resend connection.
pub struct ListInboxThreadEmailsOperation(pub(crate) Arc<Client>);
impl Query for ListInboxThreadEmailsOperation {
    type Input = ListInboxThreadEmailsInput;
    type Output = InboxThreadEmailPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListInboxThreadEmails::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return failed(
                "listInboxThreadEmails",
                "defect",
                FailureKind::Validation,
                "Invalid Resend resource selection",
            );
        };
        self.0.read(
            call,
            &self.definition(),
            &path,
            "listed",
            decode_inbox_thread_email_page,
        )
    }
}
/// Bind listInboxThreadEmails to a named Resend connection and branch targets.
pub fn new_list_inbox_thread_emails_step<I>(
    config: QueryStepConfig<I, ListInboxThreadEmailsOperation>,
) -> Result<QueryStep<I, ListInboxThreadEmailsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// The getInboxThreadEmail query bound to a Resend connection.
pub struct GetInboxThreadEmailOperation(pub(crate) Arc<Client>);
impl Query for GetInboxThreadEmailOperation {
    type Input = GetInboxThreadEmailInput;
    type Output = InboxThreadEmail;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetInboxThreadEmail::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return failed(
                "getInboxThreadEmail",
                "defect",
                FailureKind::Validation,
                "Invalid Resend resource selection",
            );
        };
        self.0
            .read(call, &self.definition(), &path, "found", |fields| {
                let value = decode_inbox_thread_email(fields)?;
                (!value.id.is_empty()).then_some(value)
            })
    }
}
/// Bind getInboxThreadEmail to a named Resend connection and branch targets.
pub fn new_get_inbox_thread_email_step<I>(
    config: QueryStepConfig<I, GetInboxThreadEmailOperation>,
) -> Result<QueryStep<I, GetInboxThreadEmailOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// The listInboxDrafts query bound to a Resend connection.
pub struct ListInboxDraftsOperation(pub(crate) Arc<Client>);
impl Query for ListInboxDraftsOperation {
    type Input = ListInboxDraftsInput;
    type Output = InboxDraftPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListInboxDrafts::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return failed(
                "listInboxDrafts",
                "defect",
                FailureKind::Validation,
                "Invalid Resend resource selection",
            );
        };
        self.0.read(
            call,
            &self.definition(),
            &path,
            "listed",
            decode_inbox_draft_page,
        )
    }
}
/// Bind listInboxDrafts to a named Resend connection and branch targets.
pub fn new_list_inbox_drafts_step<I>(
    config: QueryStepConfig<I, ListInboxDraftsOperation>,
) -> Result<QueryStep<I, ListInboxDraftsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// The getInboxDraft query bound to a Resend connection.
pub struct GetInboxDraftOperation(pub(crate) Arc<Client>);
impl Query for GetInboxDraftOperation {
    type Input = GetInboxDraftInput;
    type Output = InboxDraft;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetInboxDraft::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return failed(
                "getInboxDraft",
                "defect",
                FailureKind::Validation,
                "Invalid Resend resource selection",
            );
        };
        self.0
            .read(call, &self.definition(), &path, "found", |fields| {
                let value = decode_inbox_draft(fields)?;
                (!value.id.is_empty()).then_some(value)
            })
    }
}
/// Bind getInboxDraft to a named Resend connection and branch targets.
pub fn new_get_inbox_draft_step<I>(
    config: QueryStepConfig<I, GetInboxDraftOperation>,
) -> Result<QueryStep<I, GetInboxDraftOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

use crate::resource_query_parameters::{append, cursors, segment};
use std::collections::BTreeMap;

fn thread_filters(
    limit: i64,
    after: &str,
    before: &str,
    folders: &[String],
    labels: &[String],
    read: Option<bool>,
) -> Option<BTreeMap<&'static str, String>> {
    let mut fields = cursors(limit, after, before)?;
    if !folders
        .iter()
        .all(|v| matches!(v.as_str(), "inbox" | "archive" | "spam" | "trash" | "sent"))
    {
        return None;
    }
    fields.insert("folders", folders.join(","));
    fields.insert("labels", joined_filter(labels, 50)?);
    if let Some(read) = read {
        fields.insert("read", read.to_string());
    }
    Some(fields)
}

fn joined_filter(values: &[String], maximum: usize) -> Option<String> {
    (values.len() <= maximum && values.iter().all(|v| !v.trim().is_empty()))
        .then(|| values.join(","))
}

impl ListInboxThreadsInput {
    fn route(&self) -> Option<String> {
        let query = thread_filters(
            self.limit,
            &self.after,
            &self.before,
            &self.folders,
            &self.labels,
            self.read,
        )?;
        Some(append(
            format!("/inboxes/{}/threads", segment(&self.inbox_id)?),
            query,
        ))
    }
}
impl SearchInboxThreadsInput {
    fn route(&self) -> Option<String> {
        if self.query.len() > 256 {
            return None;
        }
        let mut query = thread_filters(
            self.limit,
            &self.after,
            &self.before,
            &self.folders,
            &self.labels,
            self.read,
        )?;
        for (key, entries) in [
            ("from", &self.from),
            ("to", &self.to),
            ("cc", &self.cc),
            ("bcc", &self.bcc),
        ] {
            query.insert(key, joined_filter(entries, 20)?);
        }
        query.insert("query", self.query.clone());
        query.insert("start_date", self.start_date.clone());
        query.insert("end_date", self.end_date.clone());
        if let Some(flag) = self.has_attachment {
            query.insert("has_attachment", flag.to_string());
        }
        // Go appends /search to the decoded URL path before escaping the full path.
        let inbox = segment(&self.inbox_id)?
            .replace("%2F", "/")
            .replace("%2C", ",")
            .replace("%3B", ";");
        Some(append(format!("/inboxes/{inbox}/threads/search"), query))
    }
}
impl GetInboxThreadEmailInput {
    fn route(&self) -> Option<String> {
        Some(format!(
            "/inboxes/{}/threads/{}/emails/{}",
            segment(&self.inbox_id)?,
            segment(&self.thread_id)?,
            segment(&self.email_id)?
        ))
    }
}
impl ListInboxThreadEmailsInput {
    fn route(&self) -> Option<String> {
        Some(append(
            format!(
                "/inboxes/{}/threads/{}/emails",
                segment(&self.inbox_id)?,
                segment(&self.thread_id)?
            ),
            cursors(self.limit, &self.after, &self.before)?,
        ))
    }
}
impl ListInboxDraftsInput {
    fn route(&self) -> Option<String> {
        Some(append(
            format!("/inboxes/{}/drafts", segment(&self.inbox_id)?),
            cursors(self.limit, &self.after, &self.before)?,
        ))
    }
}
impl GetInboxDraftInput {
    fn route(&self) -> Option<String> {
        Some(format!(
            "/inboxes/{}/drafts/{}",
            segment(&self.inbox_id)?,
            segment(&self.draft_id)?
        ))
    }
}
