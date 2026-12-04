// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::Rfc3339NanoTimestamp;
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
                f.write_str("a Spotify JSON object")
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
scalar!(String, i64, bool, Rfc3339NanoTimestamp);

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
object!(Links { spotify: String });
object!(Owner { id: String });
object!(Artist{id:String,uri:String,name:String,external_urls:Links,genres:Vec<String>});
object!(Album{id:String,uri:String,name:String,external_urls:Links,artists:Option<Vec<Artist>>,release_date:String,release_date_precision:String,total_tracks:i64});
object!(Track{id:String,uri:String,name:String,external_urls:Links,artists:Option<Vec<Artist>>,album:Option<Album>,r#type:String,duration_ms:i64,explicit:bool,is_playable:Option<bool>,is_local:bool,disc_number:i64,track_number:i64});
object!(Playlist{id:String,name:String,description:String,owner:Owner,external_urls:Links,snapshot_id:String,public:Option<bool>});
object!(PlaylistItem{added_at:Option<Rfc3339NanoTimestamp>,added_by:Option<Owner>,is_local:bool,item:Option<Track>});
object!(PlaylistItems{limit:i64,offset:i64,total:i64,next:Option<String>,items:Option<Vec<PlaylistItem>>});
object!(ArtistPage{limit:i64,offset:i64,total:i64,items:Vec<Artist>});
object!(AlbumPage{limit:i64,offset:i64,total:i64,items:Vec<Album>});
object!(TrackPage{limit:i64,offset:i64,total:i64,items:Vec<Track>});
object!(PlaylistPage{limit:i64,offset:i64,total:i64,items:Vec<Playlist>});

pub(super) fn decode<T: ProviderField>(bytes: &[u8], wrapper: Option<&str>) -> Option<T> {
    let source = String::from_utf8_lossy(bytes);
    let source = replace_unpaired_surrogates(&source);
    let raw: &RawValue = serde_json::from_str(&source).ok()?;
    let raw = match wrapper {
        Some(name) => {
            serde_json::from_str::<Members>(raw.get())
                .ok()?
                .0
                .into_iter()
                .rev()
                .find(|(key, _)| key == name)?
                .1
        }
        None => raw,
    };
    let mut result = T::default();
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
