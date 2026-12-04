// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{
    Client, generated_definitions,
    models::*,
    wire::{Decision, RequestKind, valid_index},
};
use dex_connectors_sdk::{
    Call, CallId, FailureKind, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition,
    MutationStep, MutationStepConfig, Query, QueryAttempt, QueryDefinition, QueryStep,
    QueryStepConfig, Receipt, ValidationError,
};
use serde_json::Value;
use std::sync::Arc;

/// Elasticsearch UpdateDocument operation bound to a project connection.
pub struct UpdateDocumentOperation(pub(crate) Arc<Client>);
impl Mutation for UpdateDocumentOperation {
    type Input = UpdateDocumentInput;
    type Output = IndexedDocument;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateDocument::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        match self.execute(call, input) {
            Ok(output) => MutationAttempt::branch("updated", output, Receipt::default(), None),
            Err(decision) => {
                let failure = decision.failure("updateDocument");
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
/// Construct the UpdateDocument Step using its configured branches and retry policy.
pub fn new_update_document_step<I>(
    config: MutationStepConfig<I, UpdateDocumentOperation>,
) -> Result<MutationStep<I, UpdateDocumentOperation>, ValidationError> {
    if config.connection.provider != "elasticsearch" {
        return Err(ValidationError::new("connection provider differs"));
    }
    MutationStep::new(config)
}

/// Elasticsearch IndexDocument operation bound to a project connection.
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
    if config.connection.provider != "elasticsearch" {
        return Err(ValidationError::new("connection provider differs"));
    }
    MutationStep::new(config)
}

/// Elasticsearch DeleteDocument operation bound to a project connection.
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
    if config.connection.provider != "elasticsearch" {
        return Err(ValidationError::new("connection provider differs"));
    }
    MutationStep::new(config)
}

/// Elasticsearch GetDocument operation bound to a project connection.
pub struct GetDocumentOperation(pub(crate) Arc<Client>);
impl Query for GetDocumentOperation {
    type Input = GetDocumentInput;
    type Output = RetrievedDocument;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetDocument::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.execute(call, input) {
            Ok(output) => QueryAttempt::branch("found", output, Receipt::default(), None),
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
    if config.connection.provider != "elasticsearch" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}

/// Elasticsearch SearchDocuments operation bound to a project connection.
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
    if config.connection.provider != "elasticsearch" {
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
        let url = self
            .0
            .document_url(&input.index, "_doc", &input.document_id)?;
        if !input.source.is_object() {
            return Err(Decision::invalid_input());
        }
        let body = serde_json::to_vec(&input.source).map_err(|_| Decision::invalid_input())?;
        if body.len() > self.0.config.max_document_bytes {
            return Err(Decision::invalid_input());
        }
        let response = self
            .0
            .send(call, "PUT", url, Some(body), RequestKind::Document)?;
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
                "Elasticsearch indexing confirmation is unusable",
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
        let url = self
            .0
            .document_url(&input.index, "_doc", &input.document_id)?;
        let response = self
            .0
            .send(call, "DELETE", url, None, RequestKind::Document)?;
        if !matches!(response.status, 200 | 404) {
            return Err(response.write_failure());
        }
        let wire = response.body;
        let invalid = || {
            Decision::retry(
                FailureKind::Protocol,
                "Elasticsearch deletion confirmation is unusable",
            )
        };
        if !valid_error_type(&wire["error"])
            || ["_index", "_id", "result"]
                .iter()
                .any(|name| !wire[name].is_null() && !wire[name].is_string())
        {
            return Err(invalid());
        }
        if response.status == 404 && wire["error"]["type"] == "index_not_found_exception" {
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
        let url = self
            .0
            .document_url(&input.index, "_doc", &input.document_id)?;
        let response = self
            .0
            .send(call, "GET", url, None, RequestKind::Document)
            .map_err(|issue| {
                if issue.kind == FailureKind::ResponseTooLarge {
                    Decision::branch("invalidResponse", issue.kind, issue.message)
                } else {
                    issue
                }
            })?;
        let wire = &response.body;
        if response.status == 404 {
            return Err(Decision::branch(
                "notFound",
                FailureKind::NotFound,
                "Elasticsearch document was not found",
            ));
        }
        if response.status != 200 {
            return Err(response.rejected());
        }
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
        let response = self.0.send(call, "GET", url, None, RequestKind::Search)?;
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
            "Elasticsearch search was incomplete",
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

/// Elasticsearch CreateIndex operation bound to a project connection.
pub struct CreateIndexOperation(pub(crate) Arc<Client>);
impl Mutation for CreateIndexOperation {
    type Input = IndexNameInput;
    type Output = IndexResult;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateIndex::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        match self.execute(call, input) {
            Ok(output) => MutationAttempt::branch("present", output, Receipt::default(), None),
            Err(decision) => {
                let failure = decision.failure("createIndex");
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
/// Construct the CreateIndex Step using its configured branches and retry policy.
pub fn new_create_index_step<I>(
    config: MutationStepConfig<I, CreateIndexOperation>,
) -> Result<MutationStep<I, CreateIndexOperation>, ValidationError> {
    if config.connection.provider != "elasticsearch" {
        return Err(ValidationError::new("connection provider differs"));
    }
    MutationStep::new(config)
}

/// Elasticsearch DeleteIndex operation bound to a project connection.
pub struct DeleteIndexOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteIndexOperation {
    type Input = IndexNameInput;
    type Output = IndexResult;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DeleteIndex::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        match self.execute(call, input) {
            Ok(output) => MutationAttempt::branch("absent", output, Receipt::default(), None),
            Err(decision) => {
                let failure = decision.failure("deleteIndex");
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
/// Construct the DeleteIndex Step using its configured branches and retry policy.
pub fn new_delete_index_step<I>(
    config: MutationStepConfig<I, DeleteIndexOperation>,
) -> Result<MutationStep<I, DeleteIndexOperation>, ValidationError> {
    if config.connection.provider != "elasticsearch" {
        return Err(ValidationError::new("connection provider differs"));
    }
    MutationStep::new(config)
}

/// Elasticsearch GetIndex operation bound to a project connection.
pub struct GetIndexOperation(pub(crate) Arc<Client>);
impl Query for GetIndexOperation {
    type Input = IndexNameInput;
    type Output = IndexDetails;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetIndex::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.execute(call, input) {
            Ok(output) => QueryAttempt::branch("found", output, Receipt::default(), None),
            Err(decision) => {
                let failure = decision.failure("getIndex");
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
/// Construct the GetIndex Step using its configured branches and retry policy.
pub fn new_get_index_step<I>(
    config: QueryStepConfig<I, GetIndexOperation>,
) -> Result<QueryStep<I, GetIndexOperation>, ValidationError> {
    if config.connection.provider != "elasticsearch" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}

/// Elasticsearch ListIndices operation bound to a project connection.
pub struct ListIndicesOperation(pub(crate) Arc<Client>);
impl Query for ListIndicesOperation {
    type Input = ListIndicesInput;
    type Output = IndexList;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListIndices::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.execute(call, input) {
            Ok(output) => QueryAttempt::branch("found", output, Receipt::default(), None),
            Err(decision) => {
                let failure = decision.failure("listIndices");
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
/// Construct the ListIndices Step using its configured branches and retry policy.
pub fn new_list_indices_step<I>(
    config: QueryStepConfig<I, ListIndicesOperation>,
) -> Result<QueryStep<I, ListIndicesOperation>, ValidationError> {
    if config.connection.provider != "elasticsearch" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}

impl Client {
    fn index_endpoint(&self, name: &str) -> Result<String, Decision> {
        if !valid_index(name) {
            return Err(Decision::invalid_input());
        }
        Ok(format!("{}/{name}", self.config.cluster_url))
    }
    fn read_index_metadata(
        &self,
        call: &Call<'_>,
        url: String,
        single: bool,
    ) -> Result<Vec<IndexDetails>, Decision> {
        let response = self
            .send(call, "GET", url, None, RequestKind::Index)
            .map_err(|issue| {
                if issue.kind == FailureKind::ResponseTooLarge {
                    Decision::branch("invalidResponse", issue.kind, issue.message)
                } else {
                    issue
                }
            })?;
        if single && response.status == 404 {
            return Err(Decision::branch(
                "notFound",
                FailureKind::NotFound,
                "Elasticsearch index was not found",
            ));
        }
        if response.status != 200 {
            return Err(response.rejected());
        }
        let mut indices = Vec::new();
        for (name, metadata) in response
            .body
            .as_object()
            .ok_or_else(Decision::invalid_response)?
        {
            if !valid_index(name)
                || !["settings", "aliases", "mappings"]
                    .iter()
                    .all(|key| metadata.get(key).is_some())
            {
                return Err(Decision::invalid_response());
            }
            indices.push(IndexDetails {
                index: name.clone(),
                metadata: metadata.clone(),
            });
        }
        indices.sort_by(|left, right| left.index.cmp(&right.index));
        Ok(indices)
    }
}

impl CreateIndexOperation {
    fn execute(&self, call: &Call<'_>, input: &IndexNameInput) -> Result<IndexResult, Decision> {
        let response = self.0.send(
            call,
            "PUT",
            self.0.index_endpoint(&input.index)?,
            None,
            RequestKind::Index,
        )?;
        match response.status {
            400 if response.body["error"]["type"] == "resource_already_exists_exception" => (),
            200 if response.body["acknowledged"] == true => (),
            200 => {
                return Err(Decision::retry(
                    FailureKind::Protocol,
                    "Elasticsearch did not acknowledge index creation",
                ));
            }
            _ => return Err(response.write_failure()),
        }
        Ok(IndexResult {
            index: input.index.clone(),
        })
    }
}

impl DeleteIndexOperation {
    fn execute(&self, call: &Call<'_>, input: &IndexNameInput) -> Result<IndexResult, Decision> {
        let response = self.0.send(
            call,
            "DELETE",
            self.0.index_endpoint(&input.index)?,
            None,
            RequestKind::Index,
        )?;
        match response.status {
            404 if response.body["error"]["type"] == "index_not_found_exception" => (),
            200 if response.body["acknowledged"] == true => (),
            200 => {
                return Err(Decision::retry(
                    FailureKind::Protocol,
                    "Elasticsearch did not acknowledge index deletion",
                ));
            }
            _ => return Err(response.write_failure()),
        }
        Ok(IndexResult {
            index: input.index.clone(),
        })
    }
}

impl GetIndexOperation {
    fn execute(&self, call: &Call<'_>, input: &IndexNameInput) -> Result<IndexDetails, Decision> {
        let mut indices =
            self.0
                .read_index_metadata(call, self.0.index_endpoint(&input.index)?, true)?;
        if indices.len() != 1 || indices[0].index != input.index {
            return Err(Decision::invalid_response());
        }
        Ok(indices.remove(0))
    }
}

impl ListIndicesOperation {
    fn execute(&self, call: &Call<'_>, _: &ListIndicesInput) -> Result<IndexList, Decision> {
        let url = format!(
            "{}/*?expand_wildcards=open,closed&allow_no_indices=true",
            self.0.config.cluster_url
        );
        Ok(IndexList {
            indices: self.0.read_index_metadata(call, url, false)?,
        })
    }
}

impl UpdateDocumentOperation {
    fn execute(
        &self,
        call: &Call<'_>,
        input: &UpdateDocumentInput,
    ) -> Result<IndexedDocument, Decision> {
        let url = self
            .0
            .document_url(&input.index, "_update", &input.document_id)?;
        if !input.fields.is_object() {
            return Err(Decision::invalid_input());
        }
        let fields = serde_json::to_vec(&input.fields).map_err(|_| Decision::invalid_input())?;
        if fields.len() > self.0.config.max_document_bytes {
            return Err(Decision::invalid_input());
        }
        let mut body = Vec::from(br#"{"doc":"#.as_slice());
        body.extend_from_slice(&fields);
        body.push(b'}');
        let response = self
            .0
            .send(call, "POST", url, Some(body), RequestKind::Index)?;
        if response.status != 200 {
            let decision = response.write_failure();
            if response.status == 404 && decision.branch == Some("providerRejected") {
                return Err(Decision::branch(
                    "notFound",
                    FailureKind::NotFound,
                    "Elasticsearch document or index was not found",
                ));
            }
            return Err(decision);
        }
        let wire = response.body;
        if wire["_index"] != input.index
            || wire["_id"] != input.document_id
            || !matches!(wire["result"].as_str(), Some("noop" | "updated"))
        {
            return Err(Decision::retry(
                FailureKind::Protocol,
                "Elasticsearch update confirmation is unusable",
            ));
        }
        Ok(IndexedDocument {
            index: input.index.clone(),
            id: input.document_id.clone(),
        })
    }
}
