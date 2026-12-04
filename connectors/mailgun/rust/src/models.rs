// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};
fn null_default<'de, D: serde::Deserializer<'de>, T: Deserialize<'de> + Default>(
    d: D,
) -> Result<T, D::Error> {
    Ok(Option::<T>::deserialize(d)?.unwrap_or_default())
}

/// Select a sending domain and a bounded events page.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetEventsInput {
    /// Sending domain name.
    #[serde(deserialize_with = "null_default")]
    pub domain: String,
    /// Page size up to 300. Zero uses Mailgun’s default.
    #[serde(deserialize_with = "null_default")]
    pub limit: i64,
}
/// Select one page of sending domains.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListDomainsInput {
    /// Zero-based page offset.
    #[serde(deserialize_with = "null_default")]
    pub skip: i64,
    /// Page size up to 1000. Zero uses Mailgun’s default.
    #[serde(deserialize_with = "null_default")]
    pub limit: i64,
}
/// One delivery event.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Event {
    /// Provider event identity.
    #[serde(deserialize_with = "null_default")]
    pub id: String,
    /// Provider event type.
    #[serde(deserialize_with = "null_default")]
    pub event: String,
    /// Epoch seconds including fractional seconds.
    #[serde(deserialize_with = "null_default")]
    pub timestamp: f64,
}
/// One sending domain.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Domain {
    /// DNS domain name.
    #[serde(deserialize_with = "null_default")]
    pub name: String,
    /// Provider verification state.
    #[serde(deserialize_with = "null_default")]
    pub state: String,
}
/// A page of Mailgun delivery events.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct EventsOutput {
    /// Returned events in provider order.
    #[serde(deserialize_with = "null_default")]
    pub events: Vec<Event>,
}
/// A page of account sending domains.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DomainsOutput {
    /// Returned domains in provider order.
    #[serde(deserialize_with = "null_default")]
    pub domains: Vec<Domain>,
    /// Provider-reported count across pages.
    #[serde(deserialize_with = "null_default")]
    pub total_count: i64,
}
/// One custom email header.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct MessageHeader {
    /// Header name without the Mailgun prefix.
    #[serde(deserialize_with = "null_default")]
    pub name: String,
    /// Header value without line breaks.
    #[serde(deserialize_with = "null_default")]
    pub value: String,
}
/// A confirmed queued message.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SentMessage {
    /// Mailgun message ID including angle brackets.
    #[serde(deserialize_with = "null_default")]
    pub id: String,
}
/// Queue one message through a verified sending domain.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SendMessageInput {
    /// Verified sending domain.
    #[serde(deserialize_with = "null_default")]
    pub domain_name: String,
    /// Authorized sender address.
    #[serde(deserialize_with = "null_default")]
    pub from: String,
    /// One to 1000 primary recipients.
    #[serde(deserialize_with = "null_default")]
    pub to: Vec<String>,
    /// Optional visible copy recipients.
    #[serde(deserialize_with = "null_default")]
    pub cc: Vec<String>,
    /// Optional blind copy recipients.
    #[serde(deserialize_with = "null_default")]
    pub bcc: Vec<String>,
    /// Optional reply address.
    #[serde(deserialize_with = "null_default")]
    pub reply_to: String,
    /// Message subject up to 998 UTF-8 bytes.
    #[serde(deserialize_with = "null_default")]
    pub subject: String,
    /// Plain text body. Supply text or HTML.
    #[serde(deserialize_with = "null_default")]
    pub text: String,
    /// HTML body.
    #[serde(deserialize_with = "null_default")]
    pub html: String,
    /// Optional analytics tags.
    #[serde(deserialize_with = "null_default")]
    pub tags: Vec<String>,
    /// Optional additional email headers.
    #[serde(deserialize_with = "null_default")]
    pub custom_headers: Vec<MessageHeader>,
}
