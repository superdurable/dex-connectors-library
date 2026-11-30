// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{KnowledgeEntry, ListKnowledgeEntriesOutput};
use serde::{
    Deserialize, Deserializer,
    de::{IgnoredAny, MapAccess, Visitor},
};
use std::fmt;

pub(super) fn decode_knowledge_page(
    body: &[u8],
    requested_limit: usize,
) -> Result<Option<ListKnowledgeEntriesOutput>, ()> {
    let wire: PageFields = serde_json::from_str(&String::from_utf8_lossy(body)).map_err(|_| ())?;
    if !wire.ok.ok_or(())? {
        return Ok(None);
    }
    let total = wire.total.filter(|n| *n >= 0).ok_or(())?;
    let page = wire.page.filter(|n| *n > 0).ok_or(())?;
    let limit = wire.limit.filter(|n| *n > 0).ok_or(())?;
    let items = wire
        .items
        .filter(|items| items.len() <= requested_limit)
        .ok_or(())?;
    let mut entries = Vec::with_capacity(items.len());
    for item in items {
        let item = item.ok_or(())?;
        if item.category.len() > 256 {
            return Err(());
        }
        entries.push(KnowledgeEntry {
            id: item.id.filter(|n| *n > 0).ok_or(())?,
            category: item.category,
            active: item.active.ok_or(())?,
            hit_count: item.hit_count.filter(|n| *n >= 0).ok_or(())?,
        });
    }
    Ok(Some(ListKnowledgeEntriesOutput {
        entries,
        total,
        page,
        limit,
    }))
}

#[derive(Default)]
struct PageFields {
    ok: Option<bool>,
    total: Option<i64>,
    page: Option<i64>,
    limit: Option<i64>,
    items: Option<Vec<Option<EntryFields>>>,
}
impl<'de> Deserialize<'de> for PageFields {
    fn deserialize<D: Deserializer<'de>>(decoder: D) -> Result<Self, D::Error> {
        struct FieldsVisitor;
        impl<'de> Visitor<'de> for FieldsVisitor {
            type Value = PageFields;
            fn expecting(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
                f.write_str("a knowledge page object")
            }
            fn visit_map<A: MapAccess<'de>>(self, mut map: A) -> Result<Self::Value, A::Error> {
                let mut fields = PageFields::default();
                while let Some(name) = map.next_key::<String>()? {
                    match name.to_ascii_lowercase().as_str() {
                        "ok" => fields.ok = map.next_value()?,
                        "total" => fields.total = map.next_value()?,
                        "page" => fields.page = map.next_value()?,
                        "limit" => fields.limit = map.next_value()?,
                        "items" => fields.items = map.next_value()?,
                        _ => {
                            map.next_value::<IgnoredAny>()?;
                        }
                    }
                }
                Ok(fields)
            }
        }
        decoder.deserialize_map(FieldsVisitor)
    }
}
#[derive(Default)]
struct EntryFields {
    id: Option<i64>,
    category: String,
    active: Option<bool>,
    hit_count: Option<i64>,
}
impl<'de> Deserialize<'de> for EntryFields {
    fn deserialize<D: Deserializer<'de>>(decoder: D) -> Result<Self, D::Error> {
        struct FieldsVisitor;
        impl<'de> Visitor<'de> for FieldsVisitor {
            type Value = EntryFields;
            fn expecting(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
                f.write_str("a knowledge entry object")
            }
            fn visit_map<A: MapAccess<'de>>(self, mut map: A) -> Result<Self::Value, A::Error> {
                let mut fields = EntryFields::default();
                while let Some(name) = map.next_key::<String>()? {
                    match name.to_ascii_lowercase().as_str() {
                        "id" => fields.id = map.next_value()?,
                        "category" => {
                            if let Some(text) = map.next_value::<Option<String>>()? {
                                fields.category = text;
                            }
                        }
                        "active" => fields.active = map.next_value()?,
                        "hit_count" => fields.hit_count = map.next_value()?,
                        _ => {
                            map.next_value::<IgnoredAny>()?;
                        }
                    }
                }
                Ok(fields)
            }
        }
        decoder.deserialize_map(FieldsVisitor)
    }
}
