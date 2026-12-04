// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::provider_fields::ProfileFields;
use serde::{Deserialize, Serialize};
use std::{collections::BTreeMap, net::IpAddr};
use url::Url;

/// Identifies a single profile by its opaque Klaviyo ID.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetProfileInput {
    /// Provider profile ID.
    pub id: String,
}

/// One bounded profile page and optional exact email filter.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListProfilesInput {
    /// 1–100 profiles per page. Zero requests 20.
    pub page_size: i64,
    /// Opaque continuation cursor. Blank starts the first page.
    pub cursor: String,
    /// Match this email address exactly. Blank includes all visible profiles.
    pub email: String,
}

/// Klaviyo's profile identity and its optional email address.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct Profile {
    /// Provider-assigned ID.
    pub id: String,
    /// Email address when supplied by Klaviyo.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub email: String,
}

/// Profile identities and the cursor for the following page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct ProfilesPage {
    /// Profiles in provider order.
    pub profiles: Vec<Profile>,
    /// Opaque cursor, empty at the end of the directory.
    pub next_cursor: String,
}

/// Profile event sent with a stable provider deduplication key.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateEventInput {
    /// Profile email address.
    pub email: String,
    /// Klaviyo metric name.
    pub metric_name: String,
    /// Optional string properties attached to the event.
    pub properties: Option<BTreeMap<String, String>>,
}

/// Whether Klaviyo accepted asynchronous processing.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct EventAcceptance {
    /// True after an HTTP 202 response.
    pub accepted: bool,
}

pub(super) fn profile_path(id: &str) -> Option<String> {
    if id.trim().is_empty() || id.contains(['/', '?', '&', '#']) {
        return None;
    }
    let mut path = String::from("/profiles/");
    for byte in id.bytes() {
        if byte.is_ascii_alphanumeric() || b"-._~$&+=:@".contains(&byte) {
            path.push(byte as char);
        } else {
            use std::fmt::Write;
            write!(path, "%{byte:02X}").expect("formatting a String");
        }
    }
    Some(path)
}

pub(super) fn valid_email(value: &str) -> bool {
    let Some((local, domain)) = value.split_once('@') else {
        return false;
    };
    fn dot_atom(text: &str) -> bool {
        text.split('.').all(|part| {
            !part.is_empty()
                && part.chars().all(|ch| {
                    !ch.is_ascii()
                        || ch.is_ascii_alphanumeric()
                        || "!#$%&'*+/=?^_`{|}~-".contains(ch)
                })
        })
    }
    dot_atom(local)
        && (dot_atom(domain)
            || domain
                .strip_prefix('[')
                .and_then(|s| s.strip_suffix(']'))
                .is_some_and(|literal| literal.parse::<IpAddr>().is_ok()))
}

pub(super) fn list_path(input: &ListProfilesInput) -> Option<String> {
    if !(0..=100).contains(&input.page_size)
        || input.cursor.len() > 2048
        || input.cursor.contains(['\r', '\n', '\0'])
        || (!input.email.is_empty() && (input.email.len() > 320 || !valid_email(&input.email)))
    {
        return None;
    }
    let mut query = form_urlencoded::Serializer::new(String::new());
    query.append_pair("fields[profile]", "email");
    if !input.email.is_empty() {
        query.append_pair(
            "filter",
            &format!("equals(email,\"{}\")", quote_email(&input.email)),
        );
    }
    if !input.cursor.is_empty() {
        query.append_pair("page[cursor]", &input.cursor);
    }
    query.append_pair(
        "page[size]",
        &if input.page_size == 0 {
            20
        } else {
            input.page_size
        }
        .to_string(),
    );
    Some(format!("/profiles?{}", query.finish()))
}

fn quote_email(email: &str) -> String {
    use std::fmt::Write;
    use unicode_general_category::{GeneralCategory::*, get_general_category};
    let mut quoted = String::new();
    for ch in email.chars() {
        if matches!(
            get_general_category(ch),
            Control
                | Format
                | Unassigned
                | PrivateUse
                | SpaceSeparator
                | LineSeparator
                | ParagraphSeparator
        ) {
            if u32::from(ch) <= 0xffff {
                write!(quoted, "\\u{:04x}", u32::from(ch))
            } else {
                write!(quoted, "\\U{:08x}", u32::from(ch))
            }
            .expect("formatting a String");
        } else {
            quoted.push(ch);
        }
    }
    quoted
}

pub(super) fn decode_profile(body: &[u8]) -> Option<Profile> {
    let page: ProfileFields = serde_json::from_slice(body).ok()?;
    profile(page.optional::<ProfileFields>("data").ok()??)
}

fn profile(wire: ProfileFields) -> Option<Profile> {
    if wire.optional::<String>("type").ok()?? != "profile" {
        return None;
    }
    let id = wire.optional::<String>("id").ok()??;
    if id.is_empty() {
        return None;
    }
    let email = wire
        .optional::<ProfileFields>("attributes")
        .ok()?
        .unwrap_or_default()
        .optional::<String>("email")
        .ok()?
        .unwrap_or_default();
    Some(Profile { id, email })
}

pub(super) fn decode_page(body: &[u8]) -> Option<ProfilesPage> {
    let page: ProfileFields = serde_json::from_slice(body).ok()?;
    let rows = page.optional::<Vec<ProfileFields>>("data").ok()??;
    let profiles = rows.into_iter().map(profile).collect::<Option<_>>()?;
    let next = page
        .optional::<ProfileFields>("links")
        .ok()?
        .unwrap_or_default()
        .optional::<String>("next")
        .ok()?
        .unwrap_or_default();
    let next_cursor = if next.is_empty() {
        String::new()
    } else {
        page_cursor(&next)?
    };
    Some(ProfilesPage {
        profiles,
        next_cursor,
    })
}

fn valid_escapes(text: &str) -> bool {
    text.bytes().enumerate().all(|(index, byte)| {
        byte != b'%'
            || text
                .as_bytes()
                .get(index + 1..index + 3)
                .is_some_and(|bytes| bytes.iter().all(u8::is_ascii_hexdigit))
    })
}

fn page_cursor(link: &str) -> Option<String> {
    if link.bytes().any(|b| b.is_ascii_control()) {
        return None;
    }
    let (scheme, authority_path) = link.split_once("://")?;
    if !["http", "https"]
        .iter()
        .any(|s| scheme.eq_ignore_ascii_case(s))
        || authority_path.starts_with(['/', '?', '#'])
    {
        return None;
    }
    let url = Url::parse(link).ok()?;
    url.host_str()?;
    if !valid_escapes(url.path()) {
        return None;
    }
    let cursor = url
        .query()?
        .split('&')
        .filter(|part| !part.contains(';') && valid_escapes(part))
        .flat_map(|part| form_urlencoded::parse(part.as_bytes()))
        .find(|(k, _)| k == "page[cursor]")?
        .1
        .into_owned();
    (!cursor.is_empty() && cursor.len() <= 2048).then_some(cursor)
}
