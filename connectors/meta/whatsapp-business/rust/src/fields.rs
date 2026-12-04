// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{
    Deserialize, Deserializer,
    de::{MapAccess, Visitor},
};
use serde_json::value::RawValue;

// Preserve duplicate fields so an earlier malformed value still invalidates the response.
pub(crate) struct Fields(pub(crate) Vec<(String, Box<RawValue>)>);
impl<'de> Deserialize<'de> for Fields {
    fn deserialize<D: Deserializer<'de>>(decoder: D) -> Result<Self, D::Error> {
        struct Members;
        impl<'de> Visitor<'de> for Members {
            type Value = Fields;
            fn expecting(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
                f.write_str("a Meta Graph response object")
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
