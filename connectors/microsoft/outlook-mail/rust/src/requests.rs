// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::SearchMessagesInput;
use chrono::{DateTime, FixedOffset, Utc};
use dex_connectors_sdk::ValidationError;
use percent_encoding::percent_decode_str;
use std::net::IpAddr;
use url::Url;

pub(crate) const GRAPH_ORIGIN: &str = "https://graph.microsoft.com";
pub(crate) const GRAPH_ROOT: &str = "https://graph.microsoft.com/v1.0";
const SUMMARY: &str = concat!(
    "id,conversationId,internetMessageId,parentFolderId,subject,from,sender,replyTo,",
    "toRecipients,ccRecipients,receivedDateTime,sentDateTime,isRead,isDraft,flag,",
    "categories,importance,hasAttachments,bodyPreview"
);

pub(crate) struct SearchRequest {
    pub(crate) folder: String,
    pub(crate) path_and_query: String,
    pub(crate) has_cursor: bool,
}

pub(crate) fn search(input: &SearchMessagesInput) -> Result<SearchRequest, ValidationError> {
    let folder = folder_name(&input.folder, "inbox")?;
    if !input.page_cursor.is_empty() {
        let path = cursor_path(&input.page_cursor).ok_or_else(|| {
            invalid("Outlook Mail cursor must be a Graph v1.0 messages collection")
        })?;
        return Ok(SearchRequest {
            folder,
            path_and_query: path.into(),
            has_cursor: true,
        });
    }
    let page_size = if input.limit == 0 { 10 } else { input.limit };
    if !(1..=50).contains(&page_size) {
        return Err(invalid("Outlook Mail page size must be 1 to 50"));
    }
    let filter = message_filter(input)?;
    let path = format!("/mailFolders/{folder}/messages");
    let path_and_query = with_query(
        &path,
        &[
            ("$filter", &filter),
            ("$orderby", "receivedDateTime desc"),
            ("$top", &page_size.to_string()),
            ("$select", SUMMARY),
        ],
    );
    Ok(SearchRequest {
        folder,
        path_and_query,
        has_cursor: false,
    })
}

pub(crate) fn message_path(message_id: &str) -> String {
    format!("/messages/{message_id}")
}

pub(crate) fn message_query(path: &str) -> String {
    with_query(
        path,
        &[("$select", &format!("{SUMMARY},bccRecipients,body,webLink"))],
    )
}

pub(crate) fn attachment_query(path: &str) -> String {
    with_query(
        &format!("{path}/attachments"),
        &[("$select", "id,name,contentType,size,isInline")],
    )
}

pub(crate) fn with_query(path: &str, query: &[(&str, &str)]) -> String {
    let data = form_urlencoded::Serializer::new(String::new())
        .extend_pairs(query.iter().copied())
        .finish();
    format!("{path}?{}", data.replace('+', "%20"))
}

pub(crate) fn cursor_path(cursor: &str) -> Option<&str> {
    if cursor.len() > 4096 || cursor.contains(['#', '\\']) || cursor.chars().any(char::is_control) {
        return None;
    }
    let path_and_query = cursor.strip_prefix(GRAPH_ORIGIN)?;
    let raw_path = path_and_query.split('?').next()?;
    let path = percent_decode_str(raw_path).decode_utf8().ok()?;
    if !path.starts_with("/v1.0/")
        || !path.to_ascii_lowercase().ends_with("/messages")
        || path.contains("..")
    {
        return None;
    }
    let url = Url::parse(cursor).ok()?;
    (url.host_str() == Some("graph.microsoft.com") && url.port().is_none())
        .then_some(path_and_query)
}

pub(crate) fn is_id(value: &str) -> bool {
    !value.is_empty()
        && value.len() <= 1024
        && value
            .bytes()
            .all(|byte| byte.is_ascii_alphanumeric() || matches!(byte, b'=' | b'+' | b'_' | b'-'))
}

pub(crate) fn folder_name(input: &str, fallback: &str) -> Result<String, ValidationError> {
    let input = input.trim();
    let folder = if input.is_empty() { fallback } else { input };
    if !is_id(folder) {
        return Err(invalid("Outlook Mail folder ID or name is invalid"));
    }
    let lower = folder.to_ascii_lowercase();
    Ok(match lower.as_str() {
        "archive"
        | "clutter"
        | "conflicts"
        | "conversationhistory"
        | "deleteditems"
        | "drafts"
        | "inbox"
        | "junkemail"
        | "localfailures"
        | "msgfolderroot"
        | "outbox"
        | "recoverableitemsdeletions"
        | "scheduled"
        | "searchfolders"
        | "sentitems"
        | "serverfailures"
        | "syncissues" => lower,
        _ => folder.into(),
    })
}

pub(crate) fn is_bare_address(value: &str) -> bool {
    let Some((local, domain)) = value.split_once('@') else {
        return false;
    };
    if !is_dot_atom(local) {
        return false;
    }
    if let Some(ip) = domain
        .strip_prefix('[')
        .and_then(|value| value.strip_suffix(']'))
    {
        return ip.parse::<IpAddr>().is_ok();
    }
    is_dot_atom(domain)
}

fn is_dot_atom(value: &str) -> bool {
    value.split('.').all(|atom| {
        !atom.is_empty()
            && atom.chars().all(|character| {
                character.is_ascii_alphanumeric()
                    || "!#$%&'*+-/=?^_`{|}~".contains(character)
                    || !character.is_ascii()
            })
    })
}

fn message_filter(input: &SearchMessagesInput) -> Result<String, ValidationError> {
    let after = filter_time(
        input
            .received_after
            .as_deref()
            .unwrap_or("1900-01-01T00:00:00Z"),
    )?;
    let mut clauses = vec![format!(
        "receivedDateTime ge {}",
        after.format("%Y-%m-%dT%H:%M:%SZ")
    )];
    if let Some(before) = &input.received_before {
        let before = filter_time(before)?;
        if before.timestamp() <= after.timestamp() {
            return Err(invalid("receivedBefore must be later than receivedAfter"));
        }
        clauses.push(format!(
            "receivedDateTime lt {}",
            before.format("%Y-%m-%dT%H:%M:%SZ")
        ));
    }
    let sender = input.from.trim();
    if !sender.is_empty() {
        if !is_bare_address(sender) {
            return Err(invalid("Outlook Mail sender must be a bare email address"));
        }
        clauses.push(format!("from/emailAddress/address eq {}", quote(sender)));
    }
    if input.is_unread {
        clauses.push("isRead eq false".into());
    }
    let subject = input.subject_contains.trim();
    if !subject.is_empty() {
        if subject.chars().count() > 255
            || subject
                .chars()
                .any(|character| character < ' ' || character == '\u{7f}')
        {
            return Err(invalid(
                "Outlook Mail subject filter must be one line of at most 255 characters",
            ));
        }
        clauses.push(format!("contains(subject,{})", quote(subject)));
    }
    Ok(clauses.join(" and "))
}

pub(crate) fn parse_time(text: &str) -> Option<DateTime<FixedOffset>> {
    let bytes = text.as_bytes();
    if bytes.get(10) != Some(&b'T')
        || !matches!(bytes.get(17), Some(b'0'..=b'5'))
        || text.ends_with('z')
    {
        return None;
    }
    DateTime::parse_from_rfc3339(&text.replace(',', ".")).ok()
}

fn filter_time(text: &str) -> Result<DateTime<Utc>, ValidationError> {
    parse_time(text)
        .map(|time| time.to_utc())
        .ok_or_else(|| invalid("Outlook Mail time filters must use RFC 3339"))
}

fn quote(value: &str) -> String {
    format!("'{}'", value.replace('\'', "''"))
}

fn invalid(message: &str) -> ValidationError {
    ValidationError::new(message)
}
