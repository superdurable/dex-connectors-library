// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::Deserialize;
use serde::de::{MapAccess, Visitor};
use serde_json::value::RawValue;
use std::collections::BTreeMap;

/// Field lookup follows the provider's Go JSON contract.
#[derive(Default)]
pub(super) struct ProviderFields(BTreeMap<String, Box<RawValue>>);
impl<'de> Deserialize<'de> for ProviderFields {
    fn deserialize<D: serde::Deserializer<'de>>(decoder: D) -> Result<Self, D::Error> {
        struct FieldsVisitor;
        impl<'de> Visitor<'de> for FieldsVisitor {
            type Value = ProviderFields;
            fn expecting(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
                f.write_str("a provider response object")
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
    pub(super) fn value_or_default<T: serde::de::DeserializeOwned + Default>(
        &self,
        name: &str,
    ) -> Option<T> {
        Some(self.optional(name).ok()?.unwrap_or_default())
    }
    pub(super) fn records<T>(
        &self,
        name: &str,
        required: bool,
        decode: impl Fn(&Self) -> Option<T>,
    ) -> Option<Vec<T>> {
        let rows = self.optional::<Vec<Option<Self>>>(name).ok()?;
        let rows = if required {
            rows?
        } else {
            rows.unwrap_or_default()
        };
        rows.into_iter()
            .map(|row| decode(&row.unwrap_or_default()))
            .collect()
    }
    pub(super) fn integer(&self, name: &str) -> Option<i64> {
        match self.0.get(name).map(|raw| raw.get()) {
            None | Some("null") => Some(0),
            Some(raw) => raw.parse().ok(),
        }
    }

    pub(super) fn optional<T: serde::de::DeserializeOwned>(
        &self,
        name: &str,
    ) -> Result<Option<T>, serde_json::Error> {
        match self.0.get(name) {
            Some(raw) => serde_json::from_str(raw.get()),
            None => Ok(None),
        }
    }
}
