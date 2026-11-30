// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::Deserialize;
use serde::de::{MapAccess, Visitor};
use serde_json::value::RawValue;
use std::collections::BTreeMap;

/// Field lookup follows the provider's Go JSON contract.
#[derive(Default)]
pub(super) struct ProviderFields(pub(super) BTreeMap<String, Box<RawValue>>);
impl<'de> Deserialize<'de> for ProviderFields {
    fn deserialize<D: serde::Deserializer<'de>>(decoder: D) -> Result<Self, D::Error> {
        struct FieldsVisitor;
        impl<'de> Visitor<'de> for FieldsVisitor {
            type Value = ProviderFields;
            fn expecting(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
                f.write_str("a Deel response object")
            }
            fn visit_map<A: MapAccess<'de>>(self, mut map: A) -> Result<Self::Value, A::Error> {
                let mut fields = BTreeMap::new();
                while let Some((name, value)) = map.next_entry::<String, Box<RawValue>>()? {
                    fields.insert(name.to_ascii_lowercase(), value);
                }
                Ok(ProviderFields(fields))
            }
        }
        decoder.deserialize_map(FieldsVisitor)
    }
}

impl ProviderFields {
    pub(super) fn value<T: serde::de::DeserializeOwned>(&self, key: &str) -> Option<T> {
        serde_json::from_str(self.0.get(key)?.get()).ok()
    }
    pub(super) fn optional<T: serde::de::DeserializeOwned>(&self, key: &str) -> Option<Option<T>> {
        match self.0.get(key) {
            None => Some(None),
            Some(raw) => serde_json::from_str(raw.get()).ok(),
        }
    }
    pub(super) fn text(&self, key: &str) -> Option<String> {
        Some(self.optional(key)?.unwrap_or_default())
    }
    pub(super) fn required(&self, key: &str) -> Option<String> {
        let text: String = self.value(key)?;
        (!text.trim().is_empty()).then_some(text)
    }
    pub(super) fn rows<T>(
        &self,
        key: &str,
        limit: usize,
        project: impl Fn(&Self) -> Option<T>,
    ) -> Option<Vec<T>> {
        let rows: Vec<Self> = self.value(key)?;
        if rows.len() > limit {
            return None;
        }
        rows.iter().map(project).collect()
    }
}
