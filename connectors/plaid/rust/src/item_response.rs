// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{AccountSummary, AccountsSnapshot, ItemSummary};
use serde_json::Value;

pub(crate) fn field<'a>(object: &'a Value, name: &str) -> Option<&'a Value> {
    object
        .as_object()?
        .iter()
        .find(|(key, _)| key.eq_ignore_ascii_case(name))
        .map(|(_, value)| value)
}

fn optional_string(object: &Value, name: &str) -> Option<String> {
    match field(object, name) {
        None | Some(Value::Null) => Some(String::new()),
        Some(value) => value.as_str().map(str::to_owned),
    }
}

pub(crate) fn valid_item_id(item_id: &str) -> bool {
    (1..=128).contains(&item_id.len())
        && item_id
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b == b'-' || b == b'_')
}

#[derive(Default)]
pub(crate) struct ItemOutcome {
    error_type: String,
    error_code: String,
    valid_errors: bool,
    pub(crate) removed: bool,
}

impl ItemOutcome {
    pub(crate) fn decode(body: &[u8]) -> Self {
        serde_json::from_str(&String::from_utf8_lossy(body)).unwrap_or_default()
    }
    pub(crate) fn absent(&self) -> bool {
        self.valid_errors && self.error_type == "ITEM_ERROR" && self.error_code == "ITEM_NOT_FOUND"
    }
    pub(crate) fn rejected(&self) -> bool {
        self.valid_errors && !self.error_type.is_empty() && !self.error_code.is_empty()
    }
}

impl<'de> serde::Deserialize<'de> for ItemOutcome {
    fn deserialize<D: serde::Deserializer<'de>>(input: D) -> Result<Self, D::Error> {
        struct OutcomeVisitor;
        impl<'de> serde::de::Visitor<'de> for OutcomeVisitor {
            type Value = ItemOutcome;
            fn expecting(&self, formatter: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
                formatter.write_str("Plaid response object")
            }
            fn visit_map<A: serde::de::MapAccess<'de>>(
                self,
                mut members: A,
            ) -> Result<Self::Value, A::Error> {
                let mut outcome = ItemOutcome {
                    valid_errors: true,
                    ..Default::default()
                };
                let mut valid_confirmation = true;
                while let Some(name) = members.next_key::<String>()? {
                    if name.eq_ignore_ascii_case("removed") {
                        match members.next_value::<Value>()? {
                            Value::Bool(value) => outcome.removed = value,
                            Value::Null => outcome.removed = false,
                            _ => valid_confirmation = false,
                        }
                    } else if name.eq_ignore_ascii_case("error_type")
                        || name.eq_ignore_ascii_case("error_code")
                    {
                        match members.next_value::<Value>()? {
                            Value::String(value) => {
                                if name.eq_ignore_ascii_case("error_type") {
                                    outcome.error_type = value;
                                } else {
                                    outcome.error_code = value;
                                }
                            }
                            Value::Null => {}
                            _ => outcome.valid_errors = false,
                        }
                    } else {
                        members.next_value::<serde::de::IgnoredAny>()?;
                    }
                }
                outcome.removed &= valid_confirmation;
                Ok(outcome)
            }
        }
        input.deserialize_map(OutcomeVisitor)
    }
}

pub(crate) fn decode_item(document: &Value) -> Option<ItemSummary> {
    let item = field(document, "item")?;
    let item_id = field(item, "item_id")?
        .as_str()
        .filter(|s| valid_item_id(s))?;
    let products = field(item, "products")?
        .as_array()?
        .iter()
        .map(|p| p.as_str().filter(|s| !s.is_empty()).map(str::to_owned))
        .collect::<Option<_>>()?;
    Some(ItemSummary {
        item_id: item_id.into(),
        institution_id: optional_string(item, "institution_id")?,
        products,
    })
}

pub(crate) fn decode_accounts(document: &Value, requested: &str) -> Option<AccountsSnapshot> {
    let item_id = field(field(document, "item")?, "item_id")?
        .as_str()
        .filter(|s| *s == requested)?;
    let accounts = field(document, "accounts")?
        .as_array()?
        .iter()
        .map(|entry| {
            Some(AccountSummary {
                id: field(entry, "account_id")?
                    .as_str()
                    .filter(|v| !v.trim().is_empty())?
                    .into(),
                r#type: field(entry, "type")?
                    .as_str()
                    .filter(|v| !v.trim().is_empty())?
                    .into(),
                subtype: optional_string(entry, "subtype")?,
            })
        })
        .collect::<Option<_>>()?;
    Some(AccountsSnapshot {
        item_id: item_id.into(),
        accounts,
    })
}
