// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Page, QueryFilter, QuerySort,
    client::{OperationFailure, ProviderSession},
    data_source::DataSourceSelection,
    filter::{encode_filter, encode_sorts, valid_property},
    generated_definitions,
    queries::{limit, require_notion},
    records::{PageRecord, cursor, from_null},
};
use dex_connectors_sdk::{
    Call, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig, Receipt,
    ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::sync::Arc;

const OPERATION: &str = "queryDatabase";

/// Request one page of rows from a Notion data source.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct QueryDatabaseInput {
    /// Data source ID. Use this field or database_id. In Notion, open Manage data sources to copy it.
    pub data_source_id: String,
    /// Database ID or link. The database must contain exactly one data source.
    pub database_id: String,
    /// Optional typed row filter.
    pub filter: Option<QueryFilter>,
    /// Optional sort criteria in order of precedence, up to ten.
    pub sorts: Vec<QuerySort>,
    /// Up to 100 property names or IDs to return. An empty list returns every property.
    pub properties: Vec<String>,
    /// Rows per page from 1 to 100. Zero uses 50.
    pub page_size: i64,
    /// Next cursor from a preceding request with the same query.
    pub start_cursor: String,
}

/// One page of Notion database rows and its continuation state.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct QueryDatabaseOutput {
    /// Resolved data source ID. Reuse it to skip database lookup on subsequent calls.
    pub data_source_id: String,
    /// Row pages in provider order.
    pub pages: Vec<Page>,
    /// Cursor for the next page, when provided.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_cursor: String,
    /// Whether Notion reports another page.
    pub has_more: bool,
    /// Whether Notion reached its 10,000-row query limit. Narrow the filter to read beyond it.
    pub result_limit_reached: bool,
}

impl Client {
    /// Bind the database query to this client's Notion connection.
    pub fn query_database(self: &Arc<Self>) -> QueryDatabaseOperation {
        QueryDatabaseOperation(self.clone())
    }
}

/// Read a bounded page from a Notion data source, resolving a database ID when needed.
pub struct QueryDatabaseOperation(Arc<Client>);

impl Query for QueryDatabaseOperation {
    type Input = QueryDatabaseInput;
    type Output = QueryDatabaseOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::QueryDatabase::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let mut data_source_id = String::new();
        let result = (|| {
            let selection = DataSourceSelection::new(&input.data_source_id, &input.database_id)?;
            let page_size = limit(input.page_size, 50, 100)?;
            let payload = payload(input, page_size)?;
            let session = self.0.open(call)?;
            data_source_id = selection.resolve(&session)?;
            read_rows(&session, &data_source_id, input, payload, page_size)
        })();
        match result {
            Ok((output, receipt)) => QueryAttempt::branch("queried", output, receipt, None),
            Err(failure) => failure.attempt(
                OPERATION,
                QueryDatabaseOutput {
                    data_source_id,
                    ..Default::default()
                },
            ),
        }
    }
}

/// Build the typed Notion database query Step.
pub fn new_query_database_step<I>(
    config: QueryStepConfig<I, QueryDatabaseOperation>,
) -> Result<QueryStep<I, QueryDatabaseOperation>, ValidationError> {
    require_notion(&config.connection.provider)?;
    QueryStep::new(config)
}

fn payload(input: &QueryDatabaseInput, page_size: usize) -> Result<Value, OperationFailure> {
    if input.properties.len() > 100 || !input.properties.iter().all(|name| valid_property(name)) {
        return Err(OperationFailure::invalid()
            .with_message("Use at most 100 property names or IDs without surrounding spaces"));
    }
    let start_cursor = cursor(&input.start_cursor)
        .ok_or_else(|| OperationFailure::invalid().with_message("Use a Notion query cursor"))?;
    let mut payload = json!({"page_size": page_size, "result_type": "page"});
    if !start_cursor.is_empty() {
        payload["start_cursor"] = json!(start_cursor);
    }
    if let Some(filter) = &input.filter {
        payload["filter"] = encode_filter(filter).map_err(|_| {
            OperationFailure::invalid().with_message("Check the Notion query filter")
        })?;
    }
    if !input.sorts.is_empty() {
        payload["sorts"] = json!(encode_sorts(&input.sorts).map_err(|_| {
            OperationFailure::invalid().with_message("Check the Notion query sorts")
        })?);
    }
    Ok(payload)
}

fn read_rows(
    session: &ProviderSession<'_>,
    data_source_id: &str,
    input: &QueryDatabaseInput,
    payload: Value,
    page_size: usize,
) -> Result<(QueryDatabaseOutput, Receipt), OperationFailure> {
    let query = input
        .properties
        .iter()
        .cloned()
        .map(|property| ("filter_properties[]", property));
    let response = session
        .exchange(
            "POST",
            &format!("/data_sources/{data_source_id}/query"),
            query,
            Some(payload),
        )
        .map_err(|failure| failure.with_object_id(data_source_id))?;
    let receipt = response.receipt(data_source_id);
    let malformed = || OperationFailure::malformed(receipt.clone());
    let page = serde_json::from_slice::<Option<QueryPage>>(&response.body)
        .map_err(|_| malformed())?
        .unwrap_or_default();
    if page.results.len() > page_size {
        return Err(malformed());
    }
    let next_cursor =
        cursor(page.next_cursor.as_deref().unwrap_or_default()).ok_or_else(malformed)?;
    let pages = page
        .results
        .into_iter()
        .map(PageRecord::output)
        .collect::<Option<_>>()
        .ok_or_else(malformed)?;
    let output = QueryDatabaseOutput {
        data_source_id: data_source_id.into(),
        pages,
        next_cursor: if page.has_more {
            next_cursor.into()
        } else {
            String::new()
        },
        has_more: page.has_more,
        result_limit_reached: page
            .request_status
            .is_some_and(|status| status.incomplete_reason == "query_result_limit_reached"),
    };
    Ok((output, receipt))
}

#[derive(Default, Deserialize)]
#[serde(default)]
pub(crate) struct QueryPage {
    #[serde(deserialize_with = "from_null")]
    pub(crate) results: Vec<PageRecord>,
    pub(crate) next_cursor: Option<String>,
    #[serde(deserialize_with = "from_null")]
    pub(crate) has_more: bool,
    request_status: Option<RequestStatus>,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct RequestStatus {
    #[serde(rename = "type", deserialize_with = "from_null")]
    _kind: String,
    #[serde(deserialize_with = "from_null")]
    incomplete_reason: String,
}
