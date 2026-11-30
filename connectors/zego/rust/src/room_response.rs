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
                f.write_str("a room member count object")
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
pub(super) struct RoomResponse {
    pub(super) code: Option<i64>,
    pub(super) count: Option<i64>,
}
impl RoomResponse {
    pub(super) fn decode(body: &[u8]) -> Option<Self> {
        let fields: Fields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
        let mut response = Self::default();
        for (name, value) in fields.0 {
            if name.eq_ignore_ascii_case("code") {
                response.code = integer(&value)?;
            } else if name.eq_ignore_ascii_case("count") {
                response.count = integer(&value)?;
            }
        }
        Some(response)
    }
}
fn integer(raw: &RawValue) -> Option<Option<i64>> {
    if raw.get() == "null" {
        Some(None)
    } else {
        raw.get().parse::<i64>().ok().map(Some)
    }
}
