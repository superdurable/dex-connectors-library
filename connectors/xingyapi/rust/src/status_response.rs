// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::Deserialize;
use serde::de::{MapAccess, Visitor};
use serde_json::value::RawValue;

struct Fields(Vec<(String, Box<RawValue>)>);

impl<'de> Deserialize<'de> for Fields {
    fn deserialize<D: serde::Deserializer<'de>>(decoder: D) -> Result<Self, D::Error> {
        struct ObjectVisitor;
        impl<'de> Visitor<'de> for ObjectVisitor {
            type Value = Fields;
            fn expecting(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
                f.write_str("an instance status object")
            }
            fn visit_map<A: MapAccess<'de>>(self, mut map: A) -> Result<Fields, A::Error> {
                let mut fields = Vec::new();
                while let Some(field) = map.next_entry()? {
                    fields.push(field);
                }
                Ok(Fields(fields))
            }
        }
        decoder.deserialize_map(ObjectVisitor)
    }
}

#[derive(Default)]
pub(super) struct StatusResponse {
    pub(super) ok: Option<bool>,
    pub(super) code: Option<i64>,
    pub(super) message: String,
    pub(super) account_id: Option<String>,
}
impl StatusResponse {
    pub(super) fn decode(body: &[u8]) -> Option<Self> {
        let fields: Fields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
        let mut status = Self::default();
        for (name, value) in fields.0 {
            match name.to_lowercase().replace('ſ', "s").as_str() {
                "ok" => status.ok = serde_json::from_str(value.get()).ok()?,
                "code" => {
                    status.code = if value.get() == "null" {
                        None
                    } else {
                        Some(value.get().parse::<i64>().ok()?)
                    }
                }
                "message" if value.get() != "null" => {
                    status.message = serde_json::from_str(value.get()).ok()?
                }
                "data" => {
                    let account: Option<Fields> = serde_json::from_str(value.get()).ok()?;
                    match account {
                        None => status.account_id = None,
                        Some(account) => {
                            for (name, raw) in account.0 {
                                if name.eq_ignore_ascii_case("uin") {
                                    // A JSON number must retain its decimal spelling, including a leading minus or exponent.
                                    status.account_id = if raw.get().starts_with('"') {
                                        serde_json::from_str(raw.get()).ok()
                                    } else {
                                        Some(raw.get().to_owned())
                                    };
                                }
                            }
                        }
                    }
                }
                _ => {}
            }
        }
        Some(status)
    }
}
