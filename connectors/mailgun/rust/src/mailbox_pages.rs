// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::models::*;
use serde::{
    Deserialize, Deserializer,
    de::{MapAccess, Visitor},
};
use serde_json::value::RawValue;

pub(crate) fn valid_domain(domain: &str) -> bool {
    let bytes = domain.as_bytes();
    (1..=253).contains(&bytes.len())
        && bytes[0].is_ascii_alphanumeric()
        && bytes[bytes.len() - 1].is_ascii_alphanumeric()
        && bytes
            .iter()
            .all(|b| b.is_ascii_alphanumeric() || matches!(b, b'.' | b'-'))
}
pub(crate) fn events_path(input: &GetEventsInput) -> Option<String> {
    if !valid_domain(&input.domain) || !(0..=300).contains(&input.limit) {
        return None;
    }
    let mut path = format!("/v3/{}/events", input.domain);
    if input.limit != 0 {
        path.push_str(&format!("?limit={}", input.limit));
    }
    Some(path)
}
pub(crate) fn domains_path(input: &ListDomainsInput) -> Option<String> {
    if input.skip < 0 || !(0..=1000).contains(&input.limit) {
        return None;
    }
    let mut params = vec![];
    if input.limit != 0 {
        params.push(format!("limit={}", input.limit));
    }
    if input.skip != 0 {
        params.push(format!("skip={}", input.skip));
    }
    Some(if params.is_empty() {
        "/v4/domains".into()
    } else {
        format!("/v4/domains?{}", params.join("&"))
    })
}

// Preserve duplicate fields so an earlier malformed value still invalidates the response.
pub(crate) struct Fields(pub(crate) Vec<(String, Box<RawValue>)>);
impl<'de> Deserialize<'de> for Fields {
    fn deserialize<D: Deserializer<'de>>(decoder: D) -> Result<Self, D::Error> {
        struct Members;
        impl<'de> Visitor<'de> for Members {
            type Value = Fields;
            fn expecting(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
                f.write_str("a Mailgun response object")
            }
            fn visit_map<A: MapAccess<'de>>(self, mut map: A) -> Result<Fields, A::Error> {
                let mut pairs = Vec::new();
                while let Some(member) = map.next_entry()? {
                    pairs.push(member);
                }
                Ok(Fields(pairs))
            }
        }
        decoder.deserialize_map(Members)
    }
}
fn page<T: Default>(
    bytes: &[u8],
    counted: bool,
    decode: fn(Fields) -> Option<T>,
) -> Option<(Vec<T>, Option<i64>)> {
    let fields: Fields = serde_json::from_str(&String::from_utf8_lossy(bytes)).ok()?;
    let mut items = None;
    let mut count = None;
    for (name, member) in fields.0 {
        let name = field_name(&name);
        if name == "items" {
            let parsed = serde_json::from_str::<Option<Vec<Option<Fields>>>>(member.get()).ok()?;
            items = match parsed {
                None => None,
                Some(values) => Some(
                    values
                        .into_iter()
                        .map(|entry| entry.map_or_else(|| Some(T::default()), decode))
                        .collect::<Option<Vec<_>>>()?,
                ),
            };
        } else if counted && name == "total_count" {
            count = serde_json::from_str(member.get()).ok()?;
        }
    }
    Some((items?, count))
}
pub(crate) fn events(bytes: &[u8]) -> Option<EventsOutput> {
    let (events, _) = page(bytes, false, |fields| {
        let mut item = Event::default();
        for (name, raw) in fields.0 {
            let name = field_name(&name);
            if raw.get() == "null" {
                continue;
            }
            if name == "id" {
                item.id = serde_json::from_str(raw.get()).ok()?;
            } else if name == "event" {
                item.event = serde_json::from_str(raw.get()).ok()?;
            } else if name == "timestamp" {
                item.timestamp = serde_json::from_str(raw.get()).ok()?;
                if !item.timestamp.is_finite() {
                    return None;
                }
            }
        }
        Some(item)
    })?;
    Some(EventsOutput { events })
}
pub(crate) fn domains(bytes: &[u8]) -> Option<DomainsOutput> {
    let (domains, count) = page(bytes, true, |fields| {
        let mut item = Domain::default();
        for (name, raw) in fields.0 {
            let name = field_name(&name);
            if raw.get() == "null" {
                continue;
            }
            if name == "name" {
                item.name = serde_json::from_str(raw.get()).ok()?;
            } else if name == "state" {
                item.state = serde_json::from_str(raw.get()).ok()?;
            }
        }
        Some(item)
    })?;
    Some(DomainsOutput {
        domains,
        total_count: count?,
    })
}

pub(crate) fn field_name(name: &str) -> String {
    name.chars()
        .map(|ch| match ch {
            'ſ' => 's',
            'K' => 'k',
            other => other.to_ascii_lowercase(),
        })
        .collect()
}
