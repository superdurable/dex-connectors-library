// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, failed, generated_definitions, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;
/// Filters recipients by event.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ListBroadcastRecipientsInput {
    /// ID is the broadcast ID.
    pub id: String,
    /// Type is sent, delivered, opened, clicked, bounced, complained, unsubscribed, or suppressed.
    pub r#type: String,
    /// Email optionally filters by an address substring.
    pub email: String,
    /// BounceType optionally filters bounced events by permanent, transient, or undetermined.
    #[serde(rename = "bounceType")]
    pub bounce_type: String,
    /// Limit is the page size, from 1 through 100; zero uses Resend's default.
    pub limit: i64,
    /// After is the exclusive opaque recipient cursor.
    pub after: String,
}
/// Contains a recipient event summary.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct BroadcastRecipient {
    /// ID is an opaque pagination cursor.
    pub id: String,
    /// ContactID is the associated contact ID when available.
    pub contact_id: String,
    /// Email is the recipient address.
    pub email: String,
    /// Count is the number of matching events.
    pub count: i64,
    /// BounceType classifies a bounced recipient.
    pub bounce_type: String,
}
fn decode_broadcast_recipient(fields: &ProviderFields) -> Option<BroadcastRecipient> {
    Some(BroadcastRecipient {
        id: fields.value_or_default("id")?,
        contact_id: fields.value_or_default("contact_id")?,
        email: fields.value_or_default("email")?,
        count: fields.integer("count")?,
        bounce_type: fields.value_or_default("bounce_type")?,
    })
}
/// Contains one recipient page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct BroadcastRecipientPage {
    /// Data contains recipient event summaries.
    pub data: Vec<BroadcastRecipient>,
    /// HasMore reports whether another page exists.
    pub has_more: bool,
}
fn decode_broadcast_recipient_page(fields: &ProviderFields) -> Option<BroadcastRecipientPage> {
    Some(BroadcastRecipientPage {
        data: fields
            .optional::<Vec<Option<ProviderFields>>>("data")
            .ok()??
            .into_iter()
            .map(|row| decode_broadcast_recipient(&row.unwrap_or_default()))
            .collect::<Option<_>>()?,
        has_more: fields.value_or_default("has_more")?,
    })
}
/// The listBroadcastRecipients query bound to a Resend connection.
pub struct ListBroadcastRecipientsOperation(pub(crate) Arc<Client>);
impl Query for ListBroadcastRecipientsOperation {
    type Input = ListBroadcastRecipientsInput;
    type Output = BroadcastRecipientPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListBroadcastRecipients::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return failed(
                "listBroadcastRecipients",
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
            decode_broadcast_recipient_page,
        )
    }
}
/// Bind listBroadcastRecipients to a named Resend connection and branch targets.
pub fn new_list_broadcast_recipients_step<I>(
    config: QueryStepConfig<I, ListBroadcastRecipientsOperation>,
) -> Result<QueryStep<I, ListBroadcastRecipientsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

impl ListBroadcastRecipientsInput {
    fn route(&self) -> Option<String> {
        use crate::resource_query_parameters::{append, cursors, segment};
        if !matches!(
            self.r#type.as_str(),
            "sent"
                | "delivered"
                | "opened"
                | "clicked"
                | "bounced"
                | "complained"
                | "unsubscribed"
                | "suppressed"
        ) || (!self.bounce_type.is_empty()
            && (self.r#type != "bounced"
                || !matches!(
                    self.bounce_type.as_str(),
                    "permanent" | "transient" | "undetermined"
                )))
        {
            return None;
        }
        let mut query = cursors(self.limit, &self.after, "")?;
        query.insert("type", self.r#type.clone());
        query.insert("email", self.email.clone());
        query.insert("bounce_type", self.bounce_type.clone());
        Some(append(
            format!("/broadcasts/{}/recipients", segment(&self.id)?),
            query,
        ))
    }
}
