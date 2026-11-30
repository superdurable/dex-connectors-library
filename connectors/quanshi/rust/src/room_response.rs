// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{
    Deserialize, Deserializer,
    de::{MapAccess, Visitor},
};
use serde_json::value::RawValue;
use std::{borrow::Cow, fmt};

pub(super) trait ReadField: Default {
    fn read(&mut self, raw: &RawValue) -> Option<()>;
}
macro_rules! scalar {
    ($($t:ty),+) => {$(impl ReadField for $t {
        fn read(&mut self,raw:&RawValue)->Option<()> {
            if raw.get()!="null"{*self=serde_json::from_str(raw.get()).ok()?;}
            Some(())
        }
    })+};
}
scalar!(String, i64);
impl<T: ReadField> ReadField for Option<T> {
    fn read(&mut self, raw: &RawValue) -> Option<()> {
        if raw.get() == "null" {
            *self = None;
            Some(())
        } else {
            self.get_or_insert_with(T::default).read(raw)
        }
    }
}
impl<T: ReadField> ReadField for Vec<T> {
    fn read(&mut self, raw: &RawValue) -> Option<()> {
        if raw.get() == "null" {
            self.clear();
            return Some(());
        }
        let rows: Vec<&RawValue> = serde_json::from_str(raw.get()).ok()?;
        self.resize_with(rows.len(), T::default);
        for (output, row) in self.iter_mut().zip(rows) {
            output.read(row)?;
        }
        Some(())
    }
}
struct Members<'a>(Vec<(String, &'a RawValue)>);
impl<'de> Deserialize<'de> for Members<'de> {
    fn deserialize<D: Deserializer<'de>>(decoder: D) -> Result<Self, D::Error> {
        struct Object;
        impl<'de> Visitor<'de> for Object {
            type Value = Members<'de>;
            fn expecting(&self, f: &mut fmt::Formatter) -> fmt::Result {
                f.write_str("a Quanshi response object")
            }
            fn visit_map<A: MapAccess<'de>>(self, mut map: A) -> Result<Self::Value, A::Error> {
                let mut fields = Vec::new();
                while let Some(entry) = map.next_entry()? {
                    fields.push(entry);
                }
                Ok(Members(fields))
            }
        }
        decoder.deserialize_map(Object)
    }
}
macro_rules! record {
    ($type:ident { $($field:ident : $wire:literal => $value:ty),* $(,)? }) => {
        #[derive(Default)]
        pub(super) struct $type { $(pub(super) $field:$value,)* }
        impl ReadField for $type{
            fn read(&mut self,raw:&RawValue)->Option<()> {
                if raw.get()=="null"{return Some(());}
                for (name,value) in serde_json::from_str::<Members>(raw.get()).ok()?.0{
                    let folded=name.replace('ſ',"s").replace('K',"k").to_ascii_lowercase();
                    match folded.as_str(){$($wire=>self.$field.read(value)?,)* _=>{}}
                }
                Some(())
            }
        }
    };
}

record! { TokenEnvelope{code:"code"=>Option<i64>,data:"data"=>Option<Token>}}
record! { Token{ token:"token"=>String,user_id:"userid"=>i64}}
record! { RoomEnvelope {status:"status"=>Option<i64>,result:"result"=>Option<RoomList>}}
record! { RoomList{ rooms:"room"=>Option<Vec<Room>>}}
record! { Room{id:"roomid"=>i64,name:"roomname"=>String,capacity:"roomcapacity"=>i64,status:"roomstatus"=>Option<i64>}}
fn provider_json(body: &[u8]) -> Cow<'_, str> {
    let text = String::from_utf8_lossy(body);
    let bytes = text.as_bytes();
    let mut result = String::new();
    let (mut cursor, mut previous) = (0, 0);
    while let Some(distance) = bytes[cursor..].iter().position(|byte| *byte == b'\\') {
        cursor += distance;
        if let Some(unit) = escape_unit(bytes, cursor) {
            if (0xD800..=0xDBFF).contains(&unit)
                && escape_unit(bytes, cursor + 6)
                    .is_some_and(|next| (0xDC00..=0xDFFF).contains(&next))
            {
                cursor += 12;
                continue;
            }
            if (0xD800..=0xDFFF).contains(&unit) {
                result.push_str(&text[previous..cursor]);
                result.push('\u{FFFD}');
                previous = cursor + 6;
            }
            cursor += 6;
        } else {
            cursor = (cursor + 2).min(bytes.len());
        }
    }
    if previous == 0 {
        text
    } else {
        result.push_str(&text[previous..]);
        Cow::Owned(result)
    }
}
fn escape_unit(bytes: &[u8], offset: usize) -> Option<u16> {
    let escape = bytes.get(offset..offset + 6)?;
    if !escape.starts_with(b"\\u") || !escape[2..].iter().all(u8::is_ascii_hexdigit) {
        return None;
    }
    u16::from_str_radix(std::str::from_utf8(&escape[2..]).ok()?, 16).ok()
}

pub(super) fn decode<T: ReadField>(body: &[u8]) -> Option<T> {
    let wire = provider_json(body);
    let raw = serde_json::from_str(&wire).ok()?;
    let mut value = T::default();
    value.read(raw)?;
    Some(value)
}
