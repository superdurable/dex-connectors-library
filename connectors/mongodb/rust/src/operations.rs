// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client,
    document_read::{Command, DocumentRead},
    generated_definitions as definitions,
    models::*,
};
use dex_connectors_sdk::{
    Call, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig, ValidationError,
};
use std::sync::Arc;

/// Find documents selected by an Extended JSON filter.
pub struct FindDocumentsOperation(pub(crate) Arc<Client>);
impl Query for FindDocumentsOperation {
    type Input = FindDocumentsInput;
    type Output = DocumentSet;
    fn definition(&self) -> QueryDefinition {
        definitions::FindDocuments::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<DocumentSet> {
        DocumentRead::new(&self.0, "findDocuments", "found").invoke(
            call,
            &input.collection,
            Command::find(&input.filter),
        )
    }
}
/// Bind the findDocuments Query to the database connection and its branch targets.
pub fn new_find_documents_step<Input>(
    config: QueryStepConfig<Input, FindDocumentsOperation>,
) -> Result<QueryStep<Input, FindDocumentsOperation>, ValidationError> {
    if config.connection.provider != "mongodb" {
        return Err(ValidationError::new("MongoDB provider differs"));
    }
    QueryStep::new(config)
}

/// Read the bounded result of a read-only aggregation pipeline.
pub struct AggregateDocumentsOperation(pub(crate) Arc<Client>);
impl Query for AggregateDocumentsOperation {
    type Input = AggregateDocumentsInput;
    type Output = DocumentSet;
    fn definition(&self) -> QueryDefinition {
        definitions::AggregateDocuments::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<DocumentSet> {
        DocumentRead::new(&self.0, "aggregateDocuments", "aggregated").invoke(
            call,
            &input.collection,
            Command::aggregate(
                input.pipeline.as_deref().unwrap_or_default(),
                self.0.config.max_documents,
            ),
        )
    }
}
/// Bind the aggregateDocuments Query to the database connection and its branch targets.
pub fn new_aggregate_documents_step<Input>(
    config: QueryStepConfig<Input, AggregateDocumentsOperation>,
) -> Result<QueryStep<Input, AggregateDocumentsOperation>, ValidationError> {
    if config.connection.provider != "mongodb" {
        return Err(ValidationError::new("MongoDB provider differs"));
    }
    QueryStep::new(config)
}
