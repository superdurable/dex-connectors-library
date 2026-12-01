// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::ValidationError;
use serde::{Deserialize, Serialize};

/// A plain text or Markdown message sent by a self-built WeCom application.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SendApplicationMessageInput {
    /// Select all members in the application's visible range, excluding explicit recipients.
    pub to_all_members: bool,
    /// Up to 1000 member account IDs.
    #[serde(
        deserialize_with = "recipient_list",
        skip_serializing_if = "Vec::is_empty"
    )]
    pub to_user_ids: Vec<String>,
    /// Up to 100 decimal department IDs.
    #[serde(
        deserialize_with = "recipient_list",
        skip_serializing_if = "Vec::is_empty"
    )]
    pub to_department_ids: Vec<String>,
    /// Up to 100 decimal tag IDs.
    #[serde(
        deserialize_with = "recipient_list",
        skip_serializing_if = "Vec::is_empty"
    )]
    pub to_tag_ids: Vec<String>,
    /// Either text or markdown.
    pub message_type: String,
    /// Nonempty message content of at most 2048 UTF-8 bytes.
    pub content: String,
    /// Apply WeCom forwarding restrictions and a watermark to a text message.
    pub is_confidential: bool,
}

fn recipient_list<'de, D: serde::Deserializer<'de>>(source: D) -> Result<Vec<String>, D::Error> {
    Ok(Option::<Vec<String>>::deserialize(source)?.unwrap_or_default())
}

#[derive(Serialize)]
struct MessageContent<'a> {
    content: &'a str,
}

// Field order follows the Go sender so resends preserve WeCom's duplicate-check input.
#[derive(Serialize)]
struct ApplicationRequest<'a> {
    #[serde(skip_serializing_if = "String::is_empty")]
    touser: String,
    #[serde(skip_serializing_if = "String::is_empty")]
    toparty: String,
    #[serde(skip_serializing_if = "String::is_empty")]
    totag: String,
    msgtype: &'a str,
    agentid: u64,
    #[serde(skip_serializing_if = "Option::is_none")]
    text: Option<MessageContent<'a>>,
    #[serde(skip_serializing_if = "Option::is_none")]
    markdown: Option<MessageContent<'a>>,
    #[serde(skip_serializing_if = "Option::is_none")]
    safe: Option<u8>,
    enable_duplicate_check: u8,
    duplicate_check_interval: u32,
}

impl SendApplicationMessageInput {
    pub(super) fn validate(&self) -> Result<(), ValidationError> {
        if self.content.is_empty() || self.content.len() > 2048 {
            return Err(ValidationError::new(
                "WeCom content must contain 1 to 2048 UTF-8 bytes",
            ));
        }
        match self.message_type.as_str() {
            "text" => {}
            "markdown" if !self.is_confidential => {}
            _ => {
                return Err(ValidationError::new(
                    "Choose text or markdown; only text can be confidential",
                ));
            }
        };
        let has_recipients = !(self.to_user_ids.is_empty()
            && self.to_department_ids.is_empty()
            && self.to_tag_ids.is_empty());
        if self.to_all_members == has_recipients {
            return Err(ValidationError::new(
                "Choose all members or explicit recipients",
            ));
        }
        if self.to_user_ids.len() > 1000
            || self.to_department_ids.len() > 100
            || self.to_tag_ids.len() > 100
        {
            return Err(ValidationError::new(
                "WeCom recipient count exceeds its limit",
            ));
        }
        if !self.to_user_ids.iter().all(|id| {
            (1..=64).contains(&id.len())
                && id != "@all"
                && id.bytes().all(|b| b.is_ascii_graphic() && b != b'|')
        }) {
            return Err(ValidationError::new("Invalid WeCom member ID"));
        }
        if !self
            .to_department_ids
            .iter()
            .chain(&self.to_tag_ids)
            .all(|id| {
                (1..=10).contains(&id.len())
                    && !id.starts_with('0')
                    && id.bytes().all(|b| b.is_ascii_digit())
            })
        {
            return Err(ValidationError::new("Invalid WeCom department or tag ID"));
        }
        Ok(())
    }
    /// Validate the recipients and render the repeatable provider request for the given agent ID.
    pub fn request_body(&self, agent_id: u64) -> Result<Vec<u8>, ValidationError> {
        self.validate()?;
        let is_text = self.message_type == "text";
        if !(1..=9_999_999_999).contains(&agent_id) {
            return Err(ValidationError::new("Invalid WeCom agent ID"));
        }
        let message = || MessageContent {
            content: &self.content,
        };
        let request = ApplicationRequest {
            touser: if self.to_all_members {
                "@all".into()
            } else {
                self.to_user_ids.join("|")
            },
            toparty: self.to_department_ids.join("|"),
            totag: self.to_tag_ids.join("|"),
            msgtype: &self.message_type,
            agentid: agent_id,
            text: is_text.then(message),
            markdown: (!is_text).then(message),
            safe: self.is_confidential.then_some(1),
            enable_duplicate_check: 1,
            duplicate_check_interval: 14400,
        };
        let json = serde_json::to_string(&request)
            .map_err(|_| ValidationError::new("Invalid WeCom application message"))?;
        // Match Go encoding/json's HTML and line-separator escaping.
        Ok(json
            .replace('&', r"\u0026")
            .replace('<', r"\u003c")
            .replace('>', r"\u003e")
            .replace('\u{2028}', r"\u2028")
            .replace('\u{2029}', r"\u2029")
            .into_bytes())
    }
}
