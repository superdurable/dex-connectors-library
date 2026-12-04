// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::models::*;
use serde::{
    Deserialize, Deserializer,
    de::{MapAccess, Visitor},
};
use serde_json::value::RawValue;
use std::fmt;

type Result<T> = std::result::Result<T, ()>;
// Repeated JSON members overlay Go structs and slices in provider order.
#[derive(Default)]
pub(crate) struct Members(Vec<(String, Box<RawValue>)>);

impl<'de> Deserialize<'de> for Members {
    fn deserialize<D: Deserializer<'de>>(deserializer: D) -> std::result::Result<Self, D::Error> {
        struct ObjectVisitor;
        impl<'de> Visitor<'de> for ObjectVisitor {
            type Value = Members;
            fn expecting(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
                f.write_str("an object")
            }
            fn visit_map<M: MapAccess<'de>>(
                self,
                mut map: M,
            ) -> std::result::Result<Members, M::Error> {
                let mut members = Vec::new();
                while let Some(member) = map.next_entry()? {
                    members.push(member);
                }
                Ok(Members(members))
            }
        }
        deserializer.deserialize_map(ObjectVisitor)
    }
}

impl Members {
    pub(crate) fn parse(text: &str) -> Result<Self> {
        serde_json::from_str::<Option<Self>>(text)
            .map(Option::unwrap_or_default)
            .map_err(|_| ())
    }
    fn matching<'a>(&'a self, name: &'a str) -> impl Iterator<Item = &'a RawValue> {
        self.0
            .iter()
            .filter(move |(key, _)| {
                key.eq_ignore_ascii_case(name)
                    || (!key.is_ascii()
                        && key
                            .replace('ſ', "s")
                            .replace('K', "K")
                            .eq_ignore_ascii_case(name))
            })
            .map(|(_, v)| v.as_ref())
    }

    fn result_code(&self) -> Result<i64> {
        let mut code: Option<i64> = None;
        for value in self.matching("result") {
            code = serde_json::from_str(value.get()).map_err(|_| ())?;
        }
        code.ok_or(())
    }
    fn text(&self, key: &str, field: &mut String) -> Result<()> {
        for value in self.matching(key) {
            if let Some(s) = serde_json::from_str::<Option<String>>(value.get()).map_err(|_| ())? {
                *field = s;
            }
        }
        Ok(())
    }

    fn number(&self, key: &str, field: &mut i64) -> Result<()> {
        for value in self.matching(key) {
            if let Some(n) = serde_json::from_str::<Option<i64>>(value.get()).map_err(|_| ())? {
                *field = n;
            }
        }
        Ok(())
    }
}
#[derive(Default)]
struct PageItems {
    backing: Vec<UserVideo>,
    length: Option<usize>,
}
impl PageItems {
    fn overlay(&mut self, document: &Members, key: &str) -> Result<()> {
        for list in document.matching(key) {
            let rows =
                serde_json::from_str::<Option<Vec<Box<RawValue>>>>(list.get()).map_err(|_| ())?;
            self.length = rows.as_ref().map(Vec::len);
            let rows = rows.unwrap_or_default();
            if rows.is_empty() {
                self.backing.clear();
            }
            for (index, row) in rows.into_iter().enumerate() {
                if index == self.backing.len() {
                    self.backing.push(UserVideo::default());
                }
                let item = &mut self.backing[index];
                let fields = Members::parse(row.get())?;
                fields.text("photo_id", &mut item.photo_id)?;
                fields.text("caption", &mut item.caption)?;
                fields.number("create_time", &mut item.created_at_milliseconds)?;
                fields.number("like_count", &mut item.like_count)?;
                fields.number("comment_count", &mut item.comment_count)?;
                fields.number("view_count", &mut item.view_count)?;
                for value in fields.matching("pending") {
                    if let Some(pending) =
                        serde_json::from_str::<Option<bool>>(value.get()).map_err(|_| ())?
                    {
                        item.pending = pending;
                    }
                }
            }
        }
        Ok(())
    }
}
pub(super) fn decode_video_page(body: &[u8], limit: usize) -> Result<Option<UserVideosPage>> {
    let source = std::str::from_utf8(body).map_err(|_| ())?;
    let document = Members::parse(&replace_unpaired_surrogates(source))?;
    let code = document.result_code()?;
    let mut rows = PageItems::default();
    rows.overlay(&document, "video_list")?;
    if code != 1 {
        return Ok(None);
    }
    rows.backing.truncate(rows.length.ok_or(())?);
    if rows.backing.len() > limit
        || rows.backing.iter().any(|item| {
            !crate::operations::opaque(&item.photo_id, 128)
                || item.created_at_milliseconds < 0
                || item.like_count < 0
                || item.comment_count < 0
                || item.view_count < 0
        })
    {
        return Err(());
    }
    let next_cursor = rows
        .backing
        .last()
        .map(|v| v.photo_id.clone())
        .unwrap_or_default();
    Ok(Some(UserVideosPage {
        videos: rows.backing,
        next_cursor,
    }))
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
