// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    client::{OperationFailure, ProviderSession},
    records::{from_null, parse_id},
};
use serde::Deserialize;

pub(crate) enum DataSourceSelection {
    DataSource(String),
    Database(String),
}

impl DataSourceSelection {
    pub(crate) fn new(data_source_id: &str, database_id: &str) -> Result<Self, OperationFailure> {
        match (data_source_id.trim(), database_id.trim()) {
            ("", id) if !id.is_empty() => parse_id(id).map(Self::Database),
            (id, "") if !id.is_empty() => parse_id(id).map(Self::DataSource),
            _ => {
                return Err(OperationFailure::invalid()
                    .with_message("Set exactly one of dataSourceId and databaseId"));
            }
        }
        .ok_or_else(|| OperationFailure::invalid().with_message("Use a Notion ID or Notion link"))
    }

    pub(crate) fn resolve(self, session: &ProviderSession<'_>) -> Result<String, OperationFailure> {
        let database_id = match self {
            Self::DataSource(id) => return Ok(id),
            Self::Database(id) => id,
        };
        let response = session
            .exchange("GET", &format!("/databases/{database_id}"), [], None)
            .map_err(|failure| failure.with_object_id(&database_id))?;
        let receipt = response.receipt(&database_id);
        let database = serde_json::from_slice::<DatabaseRecord>(&response.body)
            .ok()
            .filter(|database| database.object == "database" && database.data_sources.len() <= 100)
            .ok_or_else(|| OperationFailure::malformed(receipt.clone()))?;
        let sources = database
            .data_sources
            .into_iter()
            .map(|record| parse_id(&record.id))
            .collect::<Option<Vec<_>>>()
            .ok_or_else(|| OperationFailure::malformed(receipt.clone()))?;
        let message = match sources.as_slice() {
            [id] => return Ok(id.clone()),
            [] => "The database has no usable data source. Set dataSourceId",
            _ => "The database has multiple data sources. Select one and set dataSourceId",
        };
        Err(OperationFailure::invalid()
            .for_page(receipt)
            .with_message(message))
    }
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct DatabaseRecord {
    #[serde(deserialize_with = "from_null")]
    object: String,
    #[serde(deserialize_with = "from_null")]
    data_sources: Vec<DataSourceRecord>,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct DataSourceRecord {
    #[serde(deserialize_with = "from_null")]
    id: String,
}
