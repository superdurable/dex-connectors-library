// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Column, StatementStats, cancellation::Status};
use dex_connectors_sdk::providerhttp::{self, ProviderHttpError, ProviderHttpResponse};
use serde::{
    Deserialize, Deserializer,
    de::{DeserializeSeed, IgnoredAny, MapAccess, SeqAccess, Visitor},
};
use std::{
    fmt,
    io::{BufReader, Read},
};

const BODY_LIMIT: usize = 256 << 20;

pub(crate) enum ReadError {
    TooLarge,
    Transport,
    Malformed,
}

#[derive(Default)]
pub(crate) struct Partition {
    pub(crate) status: Status,
    pub(crate) metadata: Option<Metadata>,
    pub(crate) stats: Option<StatementStats>,
    pub(crate) rows: Rows,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(crate) struct Metadata {
    pub(crate) format: Option<String>,
    #[serde(rename = "rowType")]
    pub(crate) columns: Option<Vec<Column>>,
    pub(crate) num_rows: Option<i64>,
    pub(crate) partition_info: Option<Vec<IgnoredAny>>,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
struct ProviderStats {
    num_rows_inserted: Option<i64>,
    num_rows_updated: Option<i64>,
    num_rows_deleted: Option<i64>,
    num_duplicate_rows_updated: Option<i64>,
}

impl From<ProviderStats> for StatementStats {
    fn from(stats: ProviderStats) -> Self {
        Self {
            rows_inserted: stats.num_rows_inserted.unwrap_or_default(),
            rows_updated: stats.num_rows_updated.unwrap_or_default(),
            rows_deleted: stats.num_rows_deleted.unwrap_or_default(),
            duplicate_rows_updated: stats.num_duplicate_rows_updated.unwrap_or_default(),
        }
    }
}

#[derive(Default)]
pub(crate) struct Rows {
    pub(crate) rows: Vec<Vec<Option<String>>>,
    pub(crate) skipped: bool,
}

pub(crate) fn read(
    response: &mut ProviderHttpResponse,
    max_rows: usize,
    max_bytes: usize,
) -> Result<Partition, ReadError> {
    let gzip = response
        .headers()
        .get("Content-Encoding")
        .is_some_and(|value| value.eq_ignore_ascii_case("gzip"));
    let body =
        providerhttp::read_bounded_body(response, BODY_LIMIT).map_err(|error| match error {
            ProviderHttpError::BodyTooLarge(_) => ReadError::TooLarge,
            _ => ReadError::Transport,
        })?;
    let seed = PartitionSeed(RowsSeed {
        max_rows,
        max_bytes: max_bytes * 2,
    });
    if gzip {
        let decoder = BufReader::new(flate2::read::MultiGzDecoder::new(body.as_slice()));
        let mut limited = decoder.take((BODY_LIMIT + 1) as u64);
        let result = {
            let mut json = serde_json::Deserializer::from_reader(&mut limited);
            seed.deserialize(&mut json).and_then(|result| {
                json.end()?;
                Ok(result)
            })
        };
        if limited.limit() == 0 {
            return Err(ReadError::TooLarge);
        }
        result.map_err(|_| ReadError::Malformed)
    } else {
        let mut json = serde_json::Deserializer::from_slice(&body);
        let result = seed
            .deserialize(&mut json)
            .map_err(|_| ReadError::Malformed)?;
        json.end().map_err(|_| ReadError::Malformed)?;
        Ok(result)
    }
}

struct PartitionSeed(RowsSeed);

impl<'de> DeserializeSeed<'de> for PartitionSeed {
    type Value = Partition;
    fn deserialize<D: Deserializer<'de>>(self, deserializer: D) -> Result<Partition, D::Error> {
        deserializer.deserialize_any(self)
    }
}

impl<'de> Visitor<'de> for PartitionSeed {
    type Value = Partition;
    fn expecting(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        formatter.write_str("a Snowflake partition object or row array")
    }
    fn visit_seq<S: SeqAccess<'de>>(self, sequence: S) -> Result<Partition, S::Error> {
        let rows = self.0.visit_seq(sequence)?;
        Ok(Partition {
            rows,
            ..Partition::default()
        })
    }
    fn visit_map<M: MapAccess<'de>>(self, mut fields: M) -> Result<Partition, M::Error> {
        let mut partition = Partition::default();
        while let Some(field) = fields.next_key::<String>()? {
            match field.as_str() {
                "data" => partition.rows = fields.next_value_seed(self.0)?,
                "resultSetMetaData" => partition.metadata = fields.next_value()?,
                "stats" => {
                    partition.stats = fields
                        .next_value::<Option<ProviderStats>>()?
                        .map(Into::into)
                }
                "code" => partition.status.code = fields.next_value()?,
                "sqlState" => partition.status.sql_state = fields.next_value()?,
                "statementHandle" => partition.status.statement_handle = fields.next_value()?,
                "createdOn" => partition.status.created_on = fields.next_value()?,
                _ => {
                    fields.next_value::<IgnoredAny>()?;
                }
            }
        }
        Ok(partition)
    }
}

#[derive(Clone, Copy)]
struct RowsSeed {
    max_rows: usize,
    max_bytes: usize,
}
impl<'de> DeserializeSeed<'de> for RowsSeed {
    type Value = Rows;
    fn deserialize<D: Deserializer<'de>>(self, deserializer: D) -> Result<Rows, D::Error> {
        deserializer.deserialize_any(self)
    }
}

impl<'de> Visitor<'de> for RowsSeed {
    type Value = Rows;
    fn expecting(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        formatter.write_str("an array of Snowflake rows or null")
    }
    fn visit_unit<E: serde::de::Error>(self) -> Result<Rows, E> {
        Ok(Rows::default())
    }
    fn visit_seq<S: SeqAccess<'de>>(self, mut sequence: S) -> Result<Rows, S::Error> {
        let mut retained = Rows::default();
        let mut bytes = 0;
        loop {
            if retained.skipped || retained.rows.len() >= self.max_rows {
                let Some(_) = sequence.next_element::<IgnoredAny>()? else {
                    break;
                };
                retained.skipped = true;
                continue;
            }
            let Some(row) = sequence.next_element::<Option<Vec<Option<String>>>>()? else {
                break;
            };
            let row = row.unwrap_or_default();
            let row_bytes = 2 + row
                .iter()
                .map(|cell| cell.as_ref().map_or(5, |text| text.len() + 3))
                .sum::<usize>();
            bytes += row_bytes;
            if bytes > self.max_bytes {
                retained.skipped = true
            } else {
                retained.rows.push(row);
            }
        }
        Ok(retained)
    }
}
