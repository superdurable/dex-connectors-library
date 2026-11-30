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

    pub(crate) fn success(&self) -> Result<bool> {
        let mut flag = None;
        for value in self.matching("success") {
            flag = serde_json::from_str(value.get()).map_err(|_| ())?;
        }
        flag.ok_or(())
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
}
#[derive(Default)]
struct PageItems {
    backing: Vec<InstanceInfo>,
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
                    self.backing.push(InstanceInfo::default());
                }
                let item = &mut self.backing[index];
                let fields = Members::parse(row.get())?;
                fields.text("instanceId", &mut item.id)?;
                fields.text("instanceName", &mut item.name)?;
                fields.text("state", &mut item.state)?;
                fields.text("region", &mut item.region)?;
            }
        }
        Ok(())
    }
}
pub(crate) fn decode(
    document: &Members,
    page: i64,
    page_size: i64,
    credentials: &crate::Credentials,
) -> Result<ListInstancesOutput> {
    let total = document.total("totalCount")?;
    let mut rows = PageItems::default();
    for data in document.matching("data") {
        rows.overlay(&Members::parse(data.get())?, "dataList")?;
    }
    rows.backing.truncate(rows.length.ok_or(())?);
    if rows.backing.len() > page_size as usize {
        return Err(());
    }
    let safe = |text: &str, max: usize| {
        !text.is_empty()
            && text.len() <= max
            && [
                &credentials.access_key_id,
                &credentials.access_key_secret,
                &credentials.project_id,
            ]
            .iter()
            .all(|key| !text.contains(key.reveal()))
    };
    if rows.backing.iter().any(|i| {
        !safe(&i.id, 256) || !safe(&i.name, 256) || !safe(&i.state, 64) || !safe(&i.region, 128)
    }) {
        return Err(());
    }
    Ok(ListInstancesOutput {
        items: rows.backing,
        total,
        page_number: page,
        page_size,
    })
}
