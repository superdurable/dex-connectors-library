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

    fn total(&self, key: &str) -> Result<i64> {
        let mut total: Option<i64> = None;
        for value in self.matching(key) {
            total = serde_json::from_str(value.get()).map_err(|_| ())?;
        }
        total.filter(|n| *n >= 0).ok_or(())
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
    backing: Vec<ProjectInfo>,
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
                    self.backing.push(ProjectInfo::default());
                }
                let item = &mut self.backing[index];
                let fields = Members::parse(row.get())?;
                fields.text("id", &mut item.id)?;
                fields.text("org_id", &mut item.org_id)?;
                fields.text("name", &mut item.name)?;
                fields.number("cluster_count", &mut item.cluster_count)?;
                fields.number("user_count", &mut item.user_count)?;
                fields.text("create_timestamp", &mut item.create_timestamp)?;
                fields.text("type", &mut item.project_type)?;
            }
        }
        Ok(())
    }
}
pub(crate) fn decode(document: &Members, page: i64, page_size: i64) -> Result<ListProjectsOutput> {
    let total = document.total("total")?;
    let mut rows = PageItems::default();
    rows.overlay(document, "items")?;
    rows.backing.truncate(rows.length.ok_or(())?);
    if rows.backing.len() > page_size as usize {
        return Err(());
    }
    if rows.backing.iter().any(|i| {
        i.id.is_empty()
            || i.org_id.is_empty()
            || i.name.is_empty()
            || i.cluster_count < 0
            || i.user_count < 0
    }) {
        return Err(());
    }
    Ok(ListProjectsOutput {
        items: rows.backing,
        total,
        page,
        page_size,
    })
}
