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
                f.write_str("an signing status object")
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
    pub(super) code: Option<i64>,
    pub(super) sign_flow_status: Option<i64>,
}
impl StatusResponse {
    pub(super) fn decode(body: &[u8]) -> Option<Self> {
        let fields: Fields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
        let mut status = Self::default();
        for (name, value) in fields.0 {
            if name.eq_ignore_ascii_case("code") {
                status.code = integer(&value)?;
            } else if name.eq_ignore_ascii_case("data") {
                let data: Option<Fields> = serde_json::from_str(value.get()).ok()?;
                match data {
                    None => status.sign_flow_status = None,
                    Some(fields) => {
                        for (name, value) in fields.0 {
                            if name.to_lowercase().replace('ſ', "s") == "signflowstatus" {
                                status.sign_flow_status = integer(&value)?;
                            }
                        }
                    }
                }
            }
        }
        Some(status)
    }
}
fn integer(raw: &RawValue) -> Option<Option<i64>> {
    if raw.get() == "null" {
        Some(None)
    } else {
        raw.get().parse::<i64>().ok().map(Some)
    }
}
