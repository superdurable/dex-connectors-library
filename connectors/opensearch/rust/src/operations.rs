// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{
    Client, generated_definitions,
    models::*,
    wire::{Decision, valid_index},
};
use dex_connectors_sdk::{
    Call, CallId, FailureKind, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition,
    MutationStep, MutationStepConfig, Query, QueryAttempt, QueryDefinition, QueryStep,
    QueryStepConfig, Receipt, Rfc3339NanoTimestamp, ValidationError,
};
use serde_json::Value;
use std::sync::Arc;

/// OpenSearch IndexDocument operation bound to a project connection.
pub struct IndexDocumentOperation(pub(crate) Arc<Client>);
impl Mutation for IndexDocumentOperation {
    type Input = IndexDocumentInput;
    type Output = IndexedDocument;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::IndexDocument::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        match self.execute(call, input) {
            Ok(output) => MutationAttempt::branch("indexed", output, Receipt::default(), None),
            Err(decision) => {
                let failure = decision.failure("indexDocument");
                match decision.branch {
                    Some(branch) => MutationAttempt::branch(
                        branch,
                        Self::Output::default(),
                        Receipt::default(),
                        Some(failure),
                    ),
                    None => MutationAttempt::retry(failure, decision.delay),
                }
            }
        }
    }
}
/// Construct the IndexDocument Step using its configured branches and retry policy.
pub fn new_index_document_step<I>(
    config: MutationStepConfig<I, IndexDocumentOperation>,
) -> Result<MutationStep<I, IndexDocumentOperation>, ValidationError> {
    if config.connection.provider != "opensearch" {
        return Err(ValidationError::new("connection provider differs"));
    }
    MutationStep::new(config)
}

/// OpenSearch DeleteDocument operation bound to a project connection.
pub struct DeleteDocumentOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteDocumentOperation {
    type Input = DeleteDocumentInput;
    type Output = DeletedDocument;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DeleteDocument::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        match self.execute(call, input) {
            Ok(output) => MutationAttempt::branch("absent", output, Receipt::default(), None),
            Err(decision) => {
                let failure = decision.failure("deleteDocument");
                match decision.branch {
                    Some(branch) => MutationAttempt::branch(
                        branch,
                        Self::Output::default(),
                        Receipt::default(),
                        Some(failure),
                    ),
                    None => MutationAttempt::retry(failure, decision.delay),
                }
            }
        }
    }
}
/// Construct the DeleteDocument Step using its configured branches and retry policy.
pub fn new_delete_document_step<I>(
    config: MutationStepConfig<I, DeleteDocumentOperation>,
) -> Result<MutationStep<I, DeleteDocumentOperation>, ValidationError> {
    if config.connection.provider != "opensearch" {
        return Err(ValidationError::new("connection provider differs"));
    }
    MutationStep::new(config)
}

/// OpenSearch GetDocument operation bound to a project connection.
pub struct GetDocumentOperation(pub(crate) Arc<Client>);
impl Query for GetDocumentOperation {
    type Input = GetDocumentInput;
    type Output = RetrievedDocument;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetDocument::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.execute(call, input) {
            Ok(output) => QueryAttempt::branch(
                "found",
                output,
                Receipt {
                    observed_at: Rfc3339NanoTimestamp::now_utc(),
                    ..Default::default()
                },
                None,
            ),
            Err(decision) => {
                let failure = decision.failure("getDocument");
                match decision.branch {
                    Some(branch) => QueryAttempt::branch(
                        branch,
                        Self::Output::default(),
                        Receipt::default(),
                        Some(failure),
                    ),
                    None => QueryAttempt::retry(failure, decision.delay),
                }
            }
        }
    }
}
/// Construct the GetDocument Step using its configured branches and retry policy.
pub fn new_get_document_step<I>(
    config: QueryStepConfig<I, GetDocumentOperation>,
) -> Result<QueryStep<I, GetDocumentOperation>, ValidationError> {
    if config.connection.provider != "opensearch" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}

/// OpenSearch SearchDocuments operation bound to a project connection.
pub struct SearchDocumentsOperation(pub(crate) Arc<Client>);
impl Query for SearchDocumentsOperation {
    type Input = SearchDocumentsInput;
    type Output = SearchPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::SearchDocuments::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.execute(call, input) {
            Ok(output) => QueryAttempt::branch("found", output, Receipt::default(), None),
            Err(decision) => {
                let failure = decision.failure("searchDocuments");
                match decision.branch {
                    Some(branch) => QueryAttempt::branch(
                        branch,
                        Self::Output::default(),
                        Receipt::default(),
                        Some(failure),
                    ),
                    None => QueryAttempt::retry(failure, decision.delay),
                }
            }
        }
    }
}
/// Construct the SearchDocuments Step using its configured branches and retry policy.
pub fn new_search_documents_step<I>(
    config: QueryStepConfig<I, SearchDocumentsOperation>,
) -> Result<QueryStep<I, SearchDocumentsOperation>, ValidationError> {
    if config.connection.provider != "opensearch" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}

impl IndexDocumentOperation {
    fn execute(
        &self,
        call: &Call<'_>,
        input: &IndexDocumentInput,
    ) -> Result<IndexedDocument, Decision> {
        let url = self.0.document_url(&input.index, &input.document_id)?;
        if !input.source.is_object() {
            return Err(Decision::invalid_input());
        }
        let body = serde_json::to_vec(&input.source).map_err(|_| Decision::invalid_input())?;
        if body.len() > self.0.config.max_document_bytes {
            return Err(Decision::invalid_input());
        }
        let response = self.0.send(call, "PUT", url, Some(body), false)?;
        if !matches!(response.status, 200 | 201) {
            return Err(response.write_failure());
        }
        let wire = response.body;
        if wire["_index"] != input.index
            || wire["_id"] != input.document_id
            || !matches!(wire["result"].as_str(), Some("created" | "updated"))
        {
            return Err(Decision::retry(
                FailureKind::Protocol,
                "OpenSearch indexing confirmation is unusable",
            ));
        }
        Ok(IndexedDocument {
            index: input.index.clone(),
            id: input.document_id.clone(),
        })
    }
}

impl DeleteDocumentOperation {
    fn execute(
        &self,
        call: &Call<'_>,
        input: &DeleteDocumentInput,
    ) -> Result<DeletedDocument, Decision> {
        let url = self.0.document_url(&input.index, &input.document_id)?;
        let response = self.0.send(call, "DELETE", url, None, false)?;
        if !matches!(response.status, 200 | 404) {
            return Err(response.write_failure());
        }
        let wire = response.body;
        let invalid = || {
            Decision::retry(
                FailureKind::Protocol,
                "OpenSearch deletion confirmation is unusable",
            )
        };
        if !valid_error_type(&wire["error"])
            || ["_index", "_id", "result"]
                .iter()
                .any(|name| !wire[name].is_null() && !wire[name].is_string())
        {
            return Err(invalid());
        }
        if response.status == 404
            && wire["error"]["type"] == "index_not_found_exception"
            && wire["_id"].as_str().unwrap_or("").is_empty()
            && wire["result"].as_str().unwrap_or("").is_empty()
        {
            return Err(Decision::missing_index());
        }
        if wire["_index"] != input.index
            || wire["_id"] != input.document_id
            || !matches!(wire["result"].as_str(), Some("deleted" | "not_found"))
        {
            return Err(invalid());
        }
        Ok(DeletedDocument {
            index: input.index.clone(),
            id: input.document_id.clone(),
            was_deleted: wire["result"] == "deleted",
        })
    }
}
fn valid_error_type(error: &Value) -> bool {
    error.is_null() || (error.is_object() && (error["type"].is_null() || error["type"].is_string()))
}

impl GetDocumentOperation {
    fn execute(
        &self,
        call: &Call<'_>,
        input: &GetDocumentInput,
    ) -> Result<RetrievedDocument, Decision> {
        let url = self.0.document_url(&input.index, &input.document_id)?;
        let response = self.0.send(call, "GET", url, None, false)?;
        let wire = &response.body;
        if response.status == 404 {
            if !valid_error_type(&wire["error"])
                || (!wire["found"].is_null() && !wire["found"].is_boolean())
            {
                return Err(Decision::invalid_response());
            }
            if wire["error"]["type"] == "index_not_found_exception" {
                return Err(Decision::missing_index());
            }
            if wire["found"] == false {
                return Err(Decision::branch(
                    "notFound",
                    FailureKind::NotFound,
                    "OpenSearch document was not found",
                ));
            }
            return Err(Decision::invalid_response());
        }
        if response.status != 200 {
            return Err(response.rejected());
        }
        let version = wire["_version"]
            .as_i64()
            .filter(|v| *v > 0)
            .ok_or_else(Decision::invalid_response)?;
        if wire["_index"] != input.index
            || wire["_id"] != input.document_id
            || wire["found"] != true
            || !wire["_source"].is_object()
        {
            return Err(Decision::invalid_response());
        }
        Ok(RetrievedDocument {
            index: input.index.clone(),
            id: input.document_id.clone(),
            version,
            source: wire["_source"].clone(),
        })
    }
}

impl SearchDocumentsOperation {
    fn execute(
        &self,
        call: &Call<'_>,
        input: &SearchDocumentsInput,
    ) -> Result<SearchPage, Decision> {
        let size = if input.size == 0 { 10 } else { input.size };
        if !valid_index(&input.index)
            || input.query.trim().is_empty()
            || input.query.len() > 4096
            || !(1..=100).contains(&size)
            || !(0..=10000 - size).contains(&input.from)
        {
            return Err(Decision::invalid_input());
        }
        let query = form_urlencoded::Serializer::new(String::new())
            .append_pair("allow_partial_search_results", "false")
            .append_pair("from", &input.from.to_string())
            .append_pair("q", &input.query)
            .append_pair("size", &size.to_string())
            .finish();
        let url = format!(
            "{}/{}/_search?{query}",
            self.0.config.cluster_url, input.index
        );
        let response = self.0.send(call, "GET", url, None, true)?;
        decode_page(&response.body)
    }
}

fn decode_page(wire: &Value) -> Result<SearchPage, Decision> {
    let invalid = Decision::invalid_response;
    let timed_out = wire["timed_out"].as_bool().ok_or_else(invalid)?;
    let shards = wire["_shards"].as_object().ok_or_else(invalid)?;
    let failed = shards
        .get("failed")
        .filter(|v| !v.is_null())
        .map(|v| v.as_i64().ok_or_else(invalid))
        .transpose()?
        .unwrap_or(0);
    let page = &wire["hits"];
    if !page.is_null() && !page.is_object() {
        return Err(invalid());
    }
    let total = &page["total"];
    if !total.is_null() && !total.is_object() {
        return Err(invalid());
    }
    let count = if total["value"].is_null() {
        0
    } else {
        total["value"].as_i64().ok_or_else(invalid)?
    };
    let relation = if total["relation"].is_null() {
        ""
    } else {
        total["relation"].as_str().ok_or_else(invalid)?
    };
    let mut hits = Vec::new();
    let mut missing_fields = false;
    if !page["hits"].is_null() {
        for hit in page["hits"].as_array().ok_or_else(invalid)? {
            if !hit.is_null() && !hit.is_object() {
                return Err(invalid());
            }
            let string_field = |name: &str| {
                if hit[name].is_null() {
                    Ok("")
                } else {
                    hit[name].as_str().ok_or_else(invalid)
                }
            };
            let index = string_field("_index")?;
            let id = string_field("_id")?;
            let score = hit
                .get("_score")
                .filter(|v| !v.is_null())
                .map(|v| v.as_f64().filter(|n| n.is_finite()).ok_or_else(invalid))
                .transpose()?;
            missing_fields |= index.is_empty() || id.is_empty() || hit.get("_source").is_none();
            hits.push(SearchHit {
                index: index.into(),
                id: id.into(),
                score,
                source: hit["_source"].clone(),
            });
        }
    }
    if timed_out || failed > 0 {
        return Err(Decision::retry(
            FailureKind::Availability,
            "OpenSearch search was incomplete",
        ));
    }
    if count < 0 || !matches!(relation, "eq" | "gte") || page["hits"].is_null() || missing_fields {
        return Err(invalid());
    }
    Ok(SearchPage {
        total: count,
        relation: relation.into(),
        hits,
    })
}
