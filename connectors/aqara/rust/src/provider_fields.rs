// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::Deserialize;
use serde::de::{MapAccess, Visitor};
use serde_json::value::RawValue;

#[derive(Default)]
struct Members<'a>(Vec<(String, &'a RawValue)>);

impl<'de> Deserialize<'de> for Members<'de> {
    fn deserialize<D: serde::Deserializer<'de>>(decoder: D) -> Result<Self, D::Error> {
        struct MembersVisitor;
        impl<'de> Visitor<'de> for MembersVisitor {
            type Value = Members<'de>;
            fn expecting(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
                f.write_str("a Aqara JSON object")
            }
            fn visit_map<A: MapAccess<'de>>(self, mut object: A) -> Result<Self::Value, A::Error> {
                let mut members = Vec::new();
                while let Some((name, value)) = object.next_entry::<String, &RawValue>()? {
                    let name = name
                        .chars()
                        .map(|c| match c {
                            'ſ' => 's',
                            'K' => 'k',
                            _ => c.to_ascii_lowercase(),
                        })
                        .collect();
                    members.push((name, value));
                }
                Ok(Members(members))
            }
        }
        decoder.deserialize_map(MembersVisitor)
    }
}

pub(super) trait ProviderField: Default {
    fn merge(&mut self, raw: &RawValue) -> Option<()>;
}

macro_rules! scalar {
    ($($ty:ty),+) => {$(
        impl ProviderField for $ty {
            fn merge(&mut self,raw:&RawValue)->Option<()> {
                if raw.get()!="null" { *self=serde_json::from_str(raw.get()).ok()?; }
                Some(())
            }
        }
    )+};
}
scalar!(String, i64);

impl<T: ProviderField> ProviderField for Option<T> {
    fn merge(&mut self, raw: &RawValue) -> Option<()> {
        if raw.get() == "null" {
            *self = None;
            return Some(());
        }
        self.get_or_insert_with(T::default).merge(raw)
    }
}

impl<T: ProviderField> ProviderField for Vec<T> {
    fn merge(&mut self, raw: &RawValue) -> Option<()> {
        if raw.get() == "null" {
            self.clear();
            return Some(());
        }
        let elements: Vec<&RawValue> = serde_json::from_str(raw.get()).ok()?;
        self.resize_with(elements.len(), T::default);
        for (previous, element) in self.iter_mut().zip(elements) {
            previous.merge(element)?;
        }
        Some(())
    }
}

// Go merges duplicate object fields in input order, including existing elements of repeated arrays.
macro_rules! object {
    ($name:ident {$($field:ident: $ty:ty),* $(,)?}) => {
        #[derive(Default)]
        pub(super) struct $name {$(pub(super) $field:$ty),*}
        impl ProviderField for $name {
            fn merge(&mut self,raw:&RawValue)->Option<()> {
                if raw.get()=="null" {return Some(());}
                let Members(fields)=serde_json::from_str(raw.get()).ok()?;
                for (key,value) in fields {match key.as_str(){
                    $(name if name == stringify!($field).trim_start_matches("r#") => self.$field.merge(value)?,)*
                    _=>{}
                }}
                Some(())
            }
        }
    }
}
object!(DeviceFields{did:String,parentdid:String,positionid:String,model:String,modeltype:i64,state:Option<i64>,firmwareversion:String,devicename:String,timezone:String});
object!(DeviceResult{data:Option<Vec<DeviceFields>>,totalcount:i64});
object!(Envelope{code:Option<i64>,result:DeviceResult});

pub(super) fn decode(bytes: &[u8]) -> Option<Envelope> {
    let source = String::from_utf8_lossy(bytes);
    let source = replace_unpaired_surrogates(&source);
    let raw: &RawValue = serde_json::from_str(&source).ok()?;
    let mut result = Envelope::default();
    result.merge(raw)?;
    Some(result)
}

fn replace_unpaired_surrogates(source: &str) -> std::borrow::Cow<'_, str> {
    if !source.contains("\\u") {
        return source.into();
    }
    let mut output = String::with_capacity(source.len());
    let mut remaining = source;
    while let Some((before, after)) = remaining.split_once('\\') {
        output.push_str(before);
        let Some(escaped) = after.chars().next() else {
            output.push('\\');
            remaining = "";
            break;
        };
        let unit = |s: &str| {
            s.strip_prefix('u')?
                .get(..4)
                .and_then(|v| u16::from_str_radix(v, 16).ok())
        };
        if let Some(first) = unit(after).filter(|n| (0xd800..=0xdfff).contains(n)) {
            if first <= 0xdbff
                && after[5..]
                    .strip_prefix('\\')
                    .and_then(unit)
                    .is_some_and(|n| (0xdc00..=0xdfff).contains(&n))
            {
                output.push('\\');
                output.push_str(&after[..11]);
                remaining = &after[11..];
            } else {
                output.push('\u{fffd}');
                remaining = &after[5..];
            }
        } else {
            output.push('\\');
            output.push(escaped);
            remaining = &after[escaped.len_utf8()..];
        }
    }
    output.push_str(remaining);
    output.into()
}
