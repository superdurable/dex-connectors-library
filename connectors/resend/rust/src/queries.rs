// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, failed, generated_definitions, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;

/// Cursor and limit for a single Resend collection page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct PageInput {
    /// Page size from 1 to 100. Zero uses the provider default.
    pub limit: i64,
    /// Exclusive cursor. A domain cursor requires a nonzero limit.
    pub after: String,
}
/// Select one email by its provider identifier.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetEmailInput {
    /// Provider-assigned resource ID.
    pub id: String,
}
/// Select a page of emails.
pub type ListEmailsInput = PageInput;
/// Select one contact by its provider identifier.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetContactInput {
    /// Contact ID or email address.
    pub id_or_email: String,
}
/// Select a page of contacts.
pub type ListContactsInput = PageInput;
/// Select one domain by its provider identifier.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetDomainInput {
    /// Provider-assigned resource ID.
    pub id: String,
}
/// Select a page of domains.
pub type ListDomainsInput = PageInput;
/// Select one segment by its provider identifier.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetSegmentInput {
    /// Provider-assigned resource ID.
    pub id: String,
}
/// Select a page of segments.
pub type ListSegmentsInput = PageInput;
/// Select one topic by its provider identifier.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetTopicInput {
    /// Provider-assigned resource ID.
    pub id: String,
}
/// Select a page of topics.
pub type ListTopicsInput = PageInput;
/// Select one broadcast by its provider identifier.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetBroadcastInput {
    /// Provider-assigned resource ID.
    pub id: String,
}
/// Select a page of broadcasts.
pub type ListBroadcastsInput = PageInput;
/// Selected public fields of a Resend email.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct Email {
    /// Stable sent email ID.
    pub id: String,
    /// Sender address.
    pub from: String,
    /// Recipient addresses.
    pub to: Vec<String>,
    /// Message subject.
    pub subject: String,
    /// Creation timestamp from Resend.
    pub created_at: String,
}
/// A page of email records in provider order.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct EmailPage {
    /// Records returned on this page.
    pub data: Vec<Email>,
    /// Whether more records are available.
    pub has_more: bool,
}
/// Selected public fields of a Resend contact.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct Contact {
    /// Stable contact ID.
    pub id: String,
    /// Contact email address.
    pub email: String,
    /// Given name, empty when absent.
    pub first_name: String,
    /// Family name, empty when absent.
    pub last_name: String,
    /// Whether the contact has unsubscribed.
    pub unsubscribed: bool,
}
/// A page of contact records in provider order.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct ContactPage {
    /// Records returned on this page.
    pub data: Vec<Contact>,
    /// Whether more records are available.
    pub has_more: bool,
}
/// Selected public fields of a Resend domain.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct Domain {
    /// Stable sending domain ID.
    pub id: String,
    /// DNS domain name.
    pub name: String,
    /// Provider verification status.
    pub status: String,
}
/// A page of domain records in provider order.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct DomainPage {
    /// Records returned on this page.
    pub data: Vec<Domain>,
    /// Whether more records are available.
    pub has_more: bool,
}
/// Selected public fields of a Resend segment.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct Segment {
    /// The stable provider segment ID.
    pub id: String,
    /// The segment name.
    pub name: String,
}
/// A page of segment records in provider order.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct SegmentPage {
    /// Records returned on this page.
    pub data: Vec<Segment>,
    /// Whether more records are available.
    pub has_more: bool,
}
/// Selected public fields of a Resend topic.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct Topic {
    /// The stable provider topic ID.
    pub id: String,
    /// The topic name.
    pub name: String,
    /// Is optional text.
    pub description: String,
    /// Is opt_in or opt_out.
    pub default_subscription: String,
    /// Is public or private.
    pub visibility: String,
}
/// A page of topic records in provider order.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct TopicPage {
    /// Records returned on this page.
    pub data: Vec<Topic>,
    /// Whether more records are available.
    pub has_more: bool,
}
/// Selected public fields of a Resend broadcast.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct Broadcast {
    /// The broadcast ID.
    pub id: String,
    /// The draft name.
    pub name: String,
    /// The target segment ID.
    pub segment_id: String,
    /// The verified sender.
    pub from: String,
    /// The email subject.
    pub subject: String,
    /// Is draft, scheduled, queued, sent, or canceled.
    pub status: String,
    /// The optional topic scope.
    pub topic_id: String,
    /// The creation timestamp.
    pub created_at: String,
    /// The optional scheduled delivery timestamp.
    pub scheduled_at: String,
    /// The optional send timestamp.
    pub sent_at: String,
}
/// A page of broadcast records in provider order.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct BroadcastPage {
    /// Records returned on this page.
    pub data: Vec<Broadcast>,
    /// Whether more records are available.
    pub has_more: bool,
}
/// A bound getEmail query.
pub struct GetEmailOperation(pub(crate) Arc<Client>);
impl Query for GetEmailOperation {
    type Input = GetEmailInput;
    type Output = Email;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetEmail::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.id.is_empty() {
            return failed(
                "getEmail",
                "defect",
                FailureKind::Validation,
                "email ID is required",
            );
        }
        let path = format!("/emails/{}", escape_component(&input.id, false));
        self.0
            .read(call, &self.definition(), &path, "found", |fields| {
                let row = decode_email(fields)?;
                (!row.id.is_empty()).then_some(row)
            })
    }
}
/// Bind the getEmail Step to a Resend connection and its branch targets.
pub fn new_get_email_step<Input>(
    config: QueryStepConfig<Input, GetEmailOperation>,
) -> Result<QueryStep<Input, GetEmailOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// A bound listEmails query.
pub struct ListEmailsOperation(pub(crate) Arc<Client>);
impl Query for ListEmailsOperation {
    type Input = ListEmailsInput;
    type Output = EmailPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListEmails::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(query) = page_query(input, false) else {
            return failed(
                "listEmails",
                "defect",
                FailureKind::Validation,
                "limit must be 1 through 100 when set and is required with a domain cursor",
            );
        };
        self.0.read(
            call,
            &self.definition(),
            &format!("/emails{query}"),
            "listed",
            |fields| {
                let (data, has_more) = decode_page(fields, decode_email)?;
                Some(EmailPage { data, has_more })
            },
        )
    }
}
/// Bind the listEmails Step to a Resend connection and its branch targets.
pub fn new_list_emails_step<Input>(
    config: QueryStepConfig<Input, ListEmailsOperation>,
) -> Result<QueryStep<Input, ListEmailsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// A bound getContact query.
pub struct GetContactOperation(pub(crate) Arc<Client>);
impl Query for GetContactOperation {
    type Input = GetContactInput;
    type Output = Contact;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetContact::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.id_or_email.trim().is_empty() {
            return failed(
                "getContact",
                "defect",
                FailureKind::Validation,
                "contact ID or email is required",
            );
        }
        let path = format!("/contacts/{}", escape_component(&input.id_or_email, false));
        self.0
            .read(call, &self.definition(), &path, "found", |fields| {
                let row = decode_contact(fields)?;
                (!row.id.is_empty() && !row.email.is_empty()).then_some(row)
            })
    }
}
/// Bind the getContact Step to a Resend connection and its branch targets.
pub fn new_get_contact_step<Input>(
    config: QueryStepConfig<Input, GetContactOperation>,
) -> Result<QueryStep<Input, GetContactOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// A bound listContacts query.
pub struct ListContactsOperation(pub(crate) Arc<Client>);
impl Query for ListContactsOperation {
    type Input = ListContactsInput;
    type Output = ContactPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListContacts::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(query) = page_query(input, false) else {
            return failed(
                "listContacts",
                "defect",
                FailureKind::Validation,
                "limit must be 1 through 100 when set and is required with a domain cursor",
            );
        };
        self.0.read(
            call,
            &self.definition(),
            &format!("/contacts{query}"),
            "listed",
            |fields| {
                let (data, has_more) = decode_page(fields, decode_contact)?;
                Some(ContactPage { data, has_more })
            },
        )
    }
}
/// Bind the listContacts Step to a Resend connection and its branch targets.
pub fn new_list_contacts_step<Input>(
    config: QueryStepConfig<Input, ListContactsOperation>,
) -> Result<QueryStep<Input, ListContactsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// A bound getDomain query.
pub struct GetDomainOperation(pub(crate) Arc<Client>);
impl Query for GetDomainOperation {
    type Input = GetDomainInput;
    type Output = Domain;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetDomain::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.id.trim().is_empty() {
            return failed(
                "getDomain",
                "defect",
                FailureKind::Validation,
                "domain ID is required",
            );
        }
        let path = format!("/domains/{}", escape_component(&input.id, false));
        self.0
            .read(call, &self.definition(), &path, "found", |fields| {
                let row = decode_domain(fields)?;
                (!row.id.is_empty() && !row.name.is_empty()).then_some(row)
            })
    }
}
/// Bind the getDomain Step to a Resend connection and its branch targets.
pub fn new_get_domain_step<Input>(
    config: QueryStepConfig<Input, GetDomainOperation>,
) -> Result<QueryStep<Input, GetDomainOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// A bound listDomains query.
pub struct ListDomainsOperation(pub(crate) Arc<Client>);
impl Query for ListDomainsOperation {
    type Input = ListDomainsInput;
    type Output = DomainPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListDomains::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(query) = page_query(input, true) else {
            return failed(
                "listDomains",
                "defect",
                FailureKind::Validation,
                "limit must be 1 through 100 when set and is required with a domain cursor",
            );
        };
        self.0.read(
            call,
            &self.definition(),
            &format!("/domains{query}"),
            "listed",
            |fields| {
                let (data, has_more) = decode_page(fields, decode_domain)?;
                Some(DomainPage { data, has_more })
            },
        )
    }
}
/// Bind the listDomains Step to a Resend connection and its branch targets.
pub fn new_list_domains_step<Input>(
    config: QueryStepConfig<Input, ListDomainsOperation>,
) -> Result<QueryStep<Input, ListDomainsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// A bound getSegment query.
pub struct GetSegmentOperation(pub(crate) Arc<Client>);
impl Query for GetSegmentOperation {
    type Input = GetSegmentInput;
    type Output = Segment;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetSegment::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.id.trim().is_empty() {
            return failed(
                "getSegment",
                "defect",
                FailureKind::Validation,
                "segment ID is required",
            );
        }
        let path = format!("/segments/{}", escape_component(&input.id, false));
        self.0
            .read(call, &self.definition(), &path, "found", |fields| {
                let row = decode_segment(fields)?;
                (!row.id.is_empty() && !row.name.is_empty()).then_some(row)
            })
    }
}
/// Bind the getSegment Step to a Resend connection and its branch targets.
pub fn new_get_segment_step<Input>(
    config: QueryStepConfig<Input, GetSegmentOperation>,
) -> Result<QueryStep<Input, GetSegmentOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// A bound listSegments query.
pub struct ListSegmentsOperation(pub(crate) Arc<Client>);
impl Query for ListSegmentsOperation {
    type Input = ListSegmentsInput;
    type Output = SegmentPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListSegments::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(query) = page_query(input, false) else {
            return failed(
                "listSegments",
                "defect",
                FailureKind::Validation,
                "limit must be 1 through 100 when set and is required with a domain cursor",
            );
        };
        self.0.read(
            call,
            &self.definition(),
            &format!("/segments{query}"),
            "listed",
            |fields| {
                let (data, has_more) = decode_page(fields, decode_segment)?;
                Some(SegmentPage { data, has_more })
            },
        )
    }
}
/// Bind the listSegments Step to a Resend connection and its branch targets.
pub fn new_list_segments_step<Input>(
    config: QueryStepConfig<Input, ListSegmentsOperation>,
) -> Result<QueryStep<Input, ListSegmentsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// A bound getTopic query.
pub struct GetTopicOperation(pub(crate) Arc<Client>);
impl Query for GetTopicOperation {
    type Input = GetTopicInput;
    type Output = Topic;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetTopic::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.id.trim().is_empty() {
            return failed(
                "getTopic",
                "defect",
                FailureKind::Validation,
                "topic ID is required",
            );
        }
        let path = format!("/topics/{}", escape_component(&input.id, false));
        self.0
            .read(call, &self.definition(), &path, "found", |fields| {
                let row = decode_topic(fields)?;
                (!row.id.is_empty() && !row.name.is_empty()).then_some(row)
            })
    }
}
/// Bind the getTopic Step to a Resend connection and its branch targets.
pub fn new_get_topic_step<Input>(
    config: QueryStepConfig<Input, GetTopicOperation>,
) -> Result<QueryStep<Input, GetTopicOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// A bound listTopics query.
pub struct ListTopicsOperation(pub(crate) Arc<Client>);
impl Query for ListTopicsOperation {
    type Input = ListTopicsInput;
    type Output = TopicPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListTopics::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(query) = page_query(input, false) else {
            return failed(
                "listTopics",
                "defect",
                FailureKind::Validation,
                "limit must be 1 through 100 when set and is required with a domain cursor",
            );
        };
        self.0.read(
            call,
            &self.definition(),
            &format!("/topics{query}"),
            "listed",
            |fields| {
                let (data, has_more) = decode_page(fields, decode_topic)?;
                Some(TopicPage { data, has_more })
            },
        )
    }
}
/// Bind the listTopics Step to a Resend connection and its branch targets.
pub fn new_list_topics_step<Input>(
    config: QueryStepConfig<Input, ListTopicsOperation>,
) -> Result<QueryStep<Input, ListTopicsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// A bound getBroadcast query.
pub struct GetBroadcastOperation(pub(crate) Arc<Client>);
impl Query for GetBroadcastOperation {
    type Input = GetBroadcastInput;
    type Output = Broadcast;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetBroadcast::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.id.trim().is_empty() {
            return failed(
                "getBroadcast",
                "defect",
                FailureKind::Validation,
                "broadcast ID is required",
            );
        }
        let path = format!("/broadcasts/{}", escape_component(&input.id, false));
        self.0
            .read(call, &self.definition(), &path, "found", |fields| {
                let row = decode_broadcast(fields)?;
                (!row.id.is_empty()).then_some(row)
            })
    }
}
/// Bind the getBroadcast Step to a Resend connection and its branch targets.
pub fn new_get_broadcast_step<Input>(
    config: QueryStepConfig<Input, GetBroadcastOperation>,
) -> Result<QueryStep<Input, GetBroadcastOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// A bound listBroadcasts query.
pub struct ListBroadcastsOperation(pub(crate) Arc<Client>);
impl Query for ListBroadcastsOperation {
    type Input = ListBroadcastsInput;
    type Output = BroadcastPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListBroadcasts::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(query) = page_query(input, false) else {
            return failed(
                "listBroadcasts",
                "defect",
                FailureKind::Validation,
                "limit must be 1 through 100 when set and is required with a domain cursor",
            );
        };
        self.0.read(
            call,
            &self.definition(),
            &format!("/broadcasts{query}"),
            "listed",
            |fields| {
                let (data, has_more) = decode_page(fields, decode_broadcast)?;
                Some(BroadcastPage { data, has_more })
            },
        )
    }
}
/// Bind the listBroadcasts Step to a Resend connection and its branch targets.
pub fn new_list_broadcasts_step<Input>(
    config: QueryStepConfig<Input, ListBroadcastsOperation>,
) -> Result<QueryStep<Input, ListBroadcastsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
fn decode_email(fields: &ProviderFields) -> Option<Email> {
    Some(Email {
        id: fields.optional::<String>("id").ok()?.unwrap_or_default(),
        from: fields.optional::<String>("from").ok()?.unwrap_or_default(),
        to: fields
            .optional::<Vec<Option<String>>>("to")
            .ok()?
            .unwrap_or_default()
            .into_iter()
            .map(Option::unwrap_or_default)
            .collect(),
        subject: fields
            .optional::<String>("subject")
            .ok()?
            .unwrap_or_default(),
        created_at: fields
            .optional::<String>("created_at")
            .ok()?
            .unwrap_or_default(),
    })
}
pub(super) fn decode_contact(fields: &ProviderFields) -> Option<Contact> {
    Some(Contact {
        id: fields.optional::<String>("id").ok()?.unwrap_or_default(),
        email: fields.optional::<String>("email").ok()?.unwrap_or_default(),
        first_name: fields
            .optional::<String>("first_name")
            .ok()?
            .unwrap_or_default(),
        last_name: fields
            .optional::<String>("last_name")
            .ok()?
            .unwrap_or_default(),
        unsubscribed: fields
            .optional::<bool>("unsubscribed")
            .ok()?
            .unwrap_or_default(),
    })
}
pub(super) fn decode_domain(fields: &ProviderFields) -> Option<Domain> {
    Some(Domain {
        id: fields.optional::<String>("id").ok()?.unwrap_or_default(),
        name: fields.optional::<String>("name").ok()?.unwrap_or_default(),
        status: fields
            .optional::<String>("status")
            .ok()?
            .unwrap_or_default(),
    })
}
pub(super) fn decode_segment(fields: &ProviderFields) -> Option<Segment> {
    Some(Segment {
        id: fields.optional::<String>("id").ok()?.unwrap_or_default(),
        name: fields.optional::<String>("name").ok()?.unwrap_or_default(),
    })
}
pub(super) fn decode_topic(fields: &ProviderFields) -> Option<Topic> {
    Some(Topic {
        id: fields.optional::<String>("id").ok()?.unwrap_or_default(),
        name: fields.optional::<String>("name").ok()?.unwrap_or_default(),
        description: fields
            .optional::<String>("description")
            .ok()?
            .unwrap_or_default(),
        default_subscription: fields
            .optional::<String>("default_subscription")
            .ok()?
            .unwrap_or_default(),
        visibility: fields
            .optional::<String>("visibility")
            .ok()?
            .unwrap_or_default(),
    })
}
pub(super) fn decode_broadcast(fields: &ProviderFields) -> Option<Broadcast> {
    Some(Broadcast {
        id: fields.optional::<String>("id").ok()?.unwrap_or_default(),
        name: fields.optional::<String>("name").ok()?.unwrap_or_default(),
        segment_id: fields
            .optional::<String>("segment_id")
            .ok()?
            .unwrap_or_default(),
        from: fields.optional::<String>("from").ok()?.unwrap_or_default(),
        subject: fields
            .optional::<String>("subject")
            .ok()?
            .unwrap_or_default(),
        status: fields
            .optional::<String>("status")
            .ok()?
            .unwrap_or_default(),
        topic_id: fields
            .optional::<String>("topic_id")
            .ok()?
            .unwrap_or_default(),
        created_at: fields
            .optional::<String>("created_at")
            .ok()?
            .unwrap_or_default(),
        scheduled_at: fields
            .optional::<String>("scheduled_at")
            .ok()?
            .unwrap_or_default(),
        sent_at: fields
            .optional::<String>("sent_at")
            .ok()?
            .unwrap_or_default(),
    })
}
pub(super) fn decode_page<Row>(
    fields: &ProviderFields,
    decode: impl Fn(&ProviderFields) -> Option<Row>,
) -> Option<(Vec<Row>, bool)> {
    let rows = fields
        .optional::<Vec<Option<ProviderFields>>>("data")
        .ok()??;
    let data = rows
        .into_iter()
        .map(|row| decode(&row.unwrap_or_default()))
        .collect::<Option<Vec<_>>>()?;
    Some((
        data,
        fields
            .optional::<bool>("has_more")
            .ok()?
            .unwrap_or_default(),
    ))
}

pub(super) fn page_query(input: &PageInput, cursor_requires_limit: bool) -> Option<String> {
    resource_page_query(input.limit, &input.after, cursor_requires_limit)
}

pub(super) fn resource_page_query(
    limit: i64,
    after: &str,
    cursor_requires_limit: bool,
) -> Option<String> {
    if !(0..=100).contains(&limit) || (cursor_requires_limit && limit == 0 && !after.is_empty()) {
        return None;
    }
    let mut query = Vec::new();
    if !after.is_empty() {
        query.push(format!("after={}", escape_component(after, true)));
    }
    if limit != 0 {
        query.push(format!("limit={}", limit));
    }
    Some(if query.is_empty() {
        String::new()
    } else {
        format!("?{}", query.join("&"))
    })
}

pub(super) fn escape_component(id: &str, query: bool) -> String {
    let mut path = String::new();
    for byte in id.bytes() {
        if byte.is_ascii_alphanumeric()
            || b"-._~".contains(&byte)
            || (!query && b"$&+:=@".contains(&byte))
        {
            path.push(byte as char);
        } else if query && byte == b' ' {
            path.push('+');
        } else {
            use std::fmt::Write;
            write!(&mut path, "%{byte:02X}").expect("write to string");
        }
    }
    path
}
