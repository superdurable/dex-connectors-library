// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, GetPageInput, GetPageOutput, SearchInput, SearchMatch, SearchOutput,
    client::{ID, OperationFailure},
    content::read_content,
    generated_definitions,
    records::{
        PageRecord, ParentRecord, PropertyRecord, RichText, cursor, from_null, parse_id,
        plain_text, title_of,
    },
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError,
};
use serde::Deserialize;
use serde_json::{Value, json};
use std::{collections::BTreeMap, sync::Arc};

impl Client {
    /// Bind the bounded search Query to this client.
    pub fn search(self: &Arc<Self>) -> SearchOperation {
        SearchOperation(self.clone())
    }

    /// Bind the page and content Query to this client.
    pub fn get_page(self: &Arc<Self>) -> GetPageOperation {
        GetPageOperation(self.clone())
    }
}

/// Search pages and data sources shared with the selected connection.
pub struct SearchOperation(Arc<Client>);

impl Query for SearchOperation {
    type Input = SearchInput;
    type Output = SearchOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::Search::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.read(call, input) {
            Ok((value, receipt))
                if value.matches.is_empty() && input.start_cursor.trim().is_empty() =>
            {
                QueryAttempt::branch(
                    "noMatch",
                    value,
                    receipt,
                    Some(Failure::new(
                        FailureKind::NotFound,
                        ID,
                        "search",
                        "No shared Notion title matched",
                    )),
                )
            }
            Ok((value, receipt)) => QueryAttempt::branch("searched", value, receipt, None),
            Err(failure) => failure.attempt("search", SearchOutput::default()),
        }
    }
}

impl SearchOperation {
    fn read(
        &self,
        call: &Call<'_>,
        input: &SearchInput,
    ) -> Result<(SearchOutput, Receipt), OperationFailure> {
        let page_size = limit(input.page_size, 20, 100)?;
        let payload = search_payload(input, page_size).ok_or_else(OperationFailure::invalid)?;
        let response = self
            .0
            .open(call)?
            .exchange("POST", "/search", [], Some(payload))?;
        let receipt = response.receipt("");
        let page: Option<SearchPage> = serde_json::from_slice(&response.body)
            .map_err(|_| OperationFailure::malformed(receipt.clone()))?;
        let page = page.unwrap_or_default();
        if page.results.len() > page_size {
            return Err(OperationFailure::malformed(receipt));
        }
        let next_cursor = cursor(page.next_cursor.as_deref().unwrap_or_default())
            .ok_or_else(|| OperationFailure::malformed(receipt.clone()))?;
        let mut matches = Vec::with_capacity(page.results.len());
        for record in page.results.into_iter().flatten() {
            if let Some(result) = record
                .output()
                .map_err(|()| OperationFailure::malformed(receipt.clone()))?
            {
                matches.push(result);
            }
        }
        Ok((
            SearchOutput {
                matches,
                next_cursor: if page.has_more {
                    next_cursor.into()
                } else {
                    String::new()
                },
                has_more: page.has_more,
            },
            receipt,
        ))
    }
}

/// Read one Notion page and optionally render its top-level block content.
pub struct GetPageOperation(Arc<Client>);

impl Query for GetPageOperation {
    type Input = GetPageInput;
    type Output = GetPageOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetPage::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.read(call, input) {
            Ok((value, receipt)) => QueryAttempt::branch("found", value, receipt, None),
            Err(failure) => failure.attempt("getPage", GetPageOutput::default()),
        }
    }
}

impl GetPageOperation {
    fn read(
        &self,
        call: &Call<'_>,
        input: &GetPageInput,
    ) -> Result<(GetPageOutput, Receipt), OperationFailure> {
        let page_id = parse_id(&input.page_id).ok_or_else(OperationFailure::invalid)?;
        let max_blocks = limit(input.max_blocks, 100, 500)?;
        let max_characters = limit(input.max_text_characters, 20_000, 100_000)?;
        let session = self.0.open(call)?;
        let response = session
            .exchange("GET", &format!("/pages/{page_id}"), [], None)
            .map_err(|failure| failure.with_object_id(&page_id))?;
        let receipt = response.receipt(&page_id);
        let page = serde_json::from_slice::<PageRecord>(&response.body)
            .ok()
            .and_then(PageRecord::output)
            .ok_or_else(|| OperationFailure::malformed(receipt.clone()))?;
        let content = if input.skip_content {
            Default::default()
        } else {
            read_content(&session, &receipt, &page.id, max_blocks, max_characters)
                .map_err(|failure| failure.for_page(receipt.clone()))?
        };
        Ok((GetPageOutput { page, content }, receipt))
    }
}

/// Build a typed Notion search Step.
pub fn new_search_step<I>(
    config: QueryStepConfig<I, SearchOperation>,
) -> Result<QueryStep<I, SearchOperation>, ValidationError> {
    require_notion(&config.connection.provider)?;
    QueryStep::new(config)
}

/// Build a typed Notion page read Step.
pub fn new_get_page_step<I>(
    config: QueryStepConfig<I, GetPageOperation>,
) -> Result<QueryStep<I, GetPageOperation>, ValidationError> {
    require_notion(&config.connection.provider)?;
    QueryStep::new(config)
}

pub(crate) fn require_notion(provider: &str) -> Result<(), ValidationError> {
    if provider == ID {
        Ok(())
    } else {
        Err(ValidationError::new(
            "Notion Step requires a Notion connection",
        ))
    }
}

pub(crate) fn limit(value: i64, fallback: usize, max: usize) -> Result<usize, OperationFailure> {
    if value == 0 {
        return Ok(fallback);
    }
    usize::try_from(value)
        .ok()
        .filter(|value| (1..=max).contains(value))
        .ok_or_else(OperationFailure::invalid)
}

fn search_payload(input: &SearchInput, page_size: usize) -> Option<Value> {
    let query = input.query.trim();
    if query.chars().count() > 1000 {
        return None;
    }
    let mut payload = json!({"page_size": page_size});
    if !query.is_empty() {
        payload["query"] = json!(query);
    }
    match input.object_type.as_str() {
        "" => {}
        object @ ("page" | "data_source") => {
            payload["filter"] = json!({"property": "object", "value": object})
        }
        _ => return None,
    }
    match input.sort_direction.as_str() {
        "" => {}
        direction @ ("ascending" | "descending") => {
            payload["sort"] = json!({"timestamp": "last_edited_time", "direction": direction})
        }
        _ => return None,
    }
    let cursor = cursor(&input.start_cursor)?;
    if !cursor.is_empty() {
        payload["start_cursor"] = json!(cursor);
    }
    Some(payload)
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct SearchPage {
    #[serde(deserialize_with = "from_null")]
    results: Vec<Option<SearchRecord>>,
    next_cursor: Option<String>,
    #[serde(deserialize_with = "from_null")]
    has_more: bool,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct SearchRecord {
    #[serde(deserialize_with = "from_null")]
    object: String,
    #[serde(deserialize_with = "from_null")]
    id: String,
    #[serde(deserialize_with = "from_null")]
    url: String,
    #[serde(deserialize_with = "from_null")]
    last_edited_time: String,
    #[serde(deserialize_with = "from_null")]
    in_trash: bool,
    #[serde(deserialize_with = "from_null")]
    parent: ParentRecord,
    #[serde(deserialize_with = "from_null")]
    title: Vec<RichText>,
    properties: Value,
}

impl SearchRecord {
    fn output(self) -> Result<Option<SearchMatch>, ()> {
        let title = match self.object.as_str() {
            "page" => {
                let records = serde_json::from_value::<Option<BTreeMap<String, PropertyRecord>>>(
                    self.properties,
                )
                .map_err(|_| ())?
                .unwrap_or_default();
                let properties = records
                    .into_iter()
                    .map(|(name, value)| (name, value.output(true)))
                    .collect();
                title_of(&properties)
            }
            "data_source" => plain_text(self.title),
            _ => return Ok(None),
        };
        Ok(Some(SearchMatch {
            object_type: self.object,
            id: parse_id(&self.id).ok_or(())?,
            title,
            url: self.url,
            parent: self.parent.output(),
            last_edited_time: self.last_edited_time,
            in_trash: self.in_trash,
        }))
    }
}
