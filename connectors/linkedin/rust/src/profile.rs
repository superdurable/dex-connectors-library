// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::net::IpAddr;

/// The connected member's bounded identity claims, including unverified email.
#[derive(Clone, Debug, Default, PartialEq, Eq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ProfileClaims {
    /// Stable member identifier scoped to the LinkedIn application.
    pub subject: String,
    /// Member's display name.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub name: String,
    /// Member's given name.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub given_name: String,
    /// Member's family name.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub family_name: String,
    /// Canonical primary email address, including an unverified address.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub email: String,
    /// Whether the provider verified the email address.
    pub email_verified: bool,
    /// Current HTTPS picture URL, including the current signature.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub picture_url: String,
    /// Member locale.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub locale: String,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum InvalidProfile {
    Malformed,
    MissingSubject,
}

pub(crate) fn decode(body: &[u8]) -> Result<ProfileClaims, InvalidProfile> {
    use serde::de::{MapAccess, Visitor};
    struct UserInfo;
    impl<'de> Visitor<'de> for UserInfo {
        type Value = ProfileClaims;
        fn expecting(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
            f.write_str("a LinkedIn UserInfo object")
        }
        fn visit_unit<E: serde::de::Error>(self) -> Result<Self::Value, E> {
            Ok(ProfileClaims::default())
        }
        fn visit_map<M: MapAccess<'de>>(self, mut map: M) -> Result<Self::Value, M::Error> {
            let mut claims = ProfileClaims::default();
            while let Some(key) = map.next_key::<String>()? {
                let key = fold(&key);
                if key == "locale" {
                    let raw = map.next_value::<Value>()?;
                    claims.locale = locale(&raw);
                    continue;
                }
                if key == "email_verified" {
                    if let Some(v) = map.next_value::<Option<bool>>()? {
                        claims.email_verified = v;
                    }
                    continue;
                }
                match key.as_str() {
                    "sub" | "name" | "given_name" | "family_name" | "email" | "picture" => {
                        let Some(s) = map.next_value::<Option<String>>()? else {
                            continue;
                        };
                        match key.as_str() {
                            "sub" => claims.subject = s.trim().into(),
                            "name" => claims.name = bounded(&s, 256).into(),
                            "given_name" => claims.given_name = bounded(&s, 128).into(),
                            "family_name" => claims.family_name = bounded(&s, 128).into(),
                            "email" => claims.email = canonical_email(&s),
                            _ => claims.picture_url = crate::picture::safe(bounded(&s, 2048)),
                        }
                    }
                    _ => {
                        map.next_value::<serde::de::IgnoredAny>()?;
                    }
                }
            }
            Ok(claims)
        }
    }
    use serde::Deserializer;
    let source = go_json_text(body);
    let mut decoder = serde_json::Deserializer::from_str(&source);
    let claims = decoder
        .deserialize_any(UserInfo)
        .map_err(|_| InvalidProfile::Malformed)?;
    decoder.end().map_err(|_| InvalidProfile::Malformed)?;
    if claims.subject.is_empty() || claims.subject.len() > 255 {
        return Err(InvalidProfile::MissingSubject);
    }
    Ok(claims)
}

fn go_json_text(bytes: &[u8]) -> String {
    let mut source = String::with_capacity(bytes.len());
    let mut rest = bytes;
    while !rest.is_empty() {
        match std::str::from_utf8(rest) {
            Ok(valid) => {
                source.push_str(valid);
                break;
            }
            Err(err) => {
                let (valid, bad) = rest.split_at(err.valid_up_to());
                source.push_str(std::str::from_utf8(valid).expect("validated prefix"));
                let n = err.error_len().unwrap_or(bad.len());
                for _ in 0..n {
                    source.push(char::REPLACEMENT_CHARACTER);
                }
                rest = &bad[n..];
            }
        }
    }
    // Go accepts isolated JSON surrogate escapes and decodes each as U+FFFD.
    let mut output = Vec::with_capacity(source.len());
    let data = source.as_bytes();
    let mut index = 0;
    while index < data.len() {
        if data[index] != b'\\' || index + 1 >= data.len() {
            output.push(data[index]);
            index += 1;
            continue;
        }
        let unicode = |at: usize| -> Option<u16> {
            if data.get(at..at + 2) != Some(b"\\u") {
                return None;
            }
            let digits = data.get(at + 2..at + 6)?;
            if !digits.iter().all(u8::is_ascii_hexdigit) {
                return None;
            }
            u16::from_str_radix(std::str::from_utf8(digits).ok()?, 16).ok()
        };
        if let Some(unit) = unicode(index)
            && (0xd800..=0xdfff).contains(&unit)
        {
            if unit < 0xdc00
                && unicode(index + 6).is_some_and(|low| (0xdc00..=0xdfff).contains(&low))
            {
                output.extend_from_slice(&data[index..index + 12]);
                index += 12;
            } else {
                output.extend_from_slice(b"\\ufffd");
                index += 6;
            }
            continue;
        }
        output.extend_from_slice(&data[index..index + 2]);
        index += 2;
    }
    String::from_utf8(output).expect("whole UTF-8 sequences preserved")
}

pub(super) fn fold(key: &str) -> String {
    key.chars()
        .map(|c| match c {
            'ſ' => 's',
            'K' => 'k',
            _ => c.to_ascii_lowercase(),
        })
        .collect()
}
fn bounded(value: &str, max: usize) -> &str {
    let s = value.trim();
    &s[..s.floor_char_boundary(max.min(s.len()))]
}
fn canonical_email(value: &str) -> String {
    let email: String = value
        .trim()
        .chars()
        .map(|c| c.to_lowercase().next().unwrap_or(c))
        .collect();
    let Some((local, domain)) = email.rsplit_once('@') else {
        return String::new();
    };
    fn atom(s: &str) -> bool {
        s.split('.').all(|x| {
            !x.is_empty()
                && x.chars().all(|c| {
                    !c.is_ascii() || c.is_ascii_alphanumeric() || "!#$%&'*+-/=?^_`{|}~".contains(c)
                })
        })
    }
    let literal = domain
        .strip_prefix('[')
        .and_then(|s| s.strip_suffix(']'))
        .and_then(|s| s.parse::<IpAddr>().ok());
    if email.len() <= 320 && atom(local) && (atom(domain) || literal.is_some()) {
        email
    } else {
        String::new()
    }
}
fn locale(value: &Value) -> String {
    if let Some(s) = value.as_str() {
        return bounded(s, 64).into();
    }
    let (mut lang, mut country) = ("", "");
    if let Some(obj) = value.as_object() {
        for (k, v) in obj {
            if v.is_null() {
                continue;
            }
            match fold(k).as_str() {
                "language" => {
                    let Some(s) = v.as_str() else {
                        return String::new();
                    };
                    lang = bounded(s, 16);
                }
                "country" => {
                    let Some(s) = v.as_str() else {
                        return String::new();
                    };
                    country = bounded(s, 16);
                }
                _ => {}
            }
        }
    }
    match (lang, country) {
        ("", c) => c.into(),
        (l, "") => l.into(),
        (l, c) => format!("{l}-{c}"),
    }
}
