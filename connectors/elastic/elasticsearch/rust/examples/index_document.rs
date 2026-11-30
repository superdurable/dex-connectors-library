// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_elastic_elasticsearch::{
    Client, IndexDocumentInput, IndexDocumentOperation, IndexedDocument, new_index_document_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "elasticsearch";

#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct Request {
    /// Concrete lowercase index name.
    index: String,
    /// Stable document ID.
    document_id: String,
    /// Complete document source.
    source: serde_json::Map<String, serde_json::Value>,
}

// dex:group group-id:elasticsearch group-label:"Elasticsearch"
// dex:explanation text:"Complete the Flow with the selected Elasticsearch result."
struct CompleteIndexDocument;

impl Step for CompleteIndexDocument {
    type Input = MutationResult<Option<IndexedDocument>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:elasticsearch group-label:"Elasticsearch"
// dex:explanation text:"Replace the full source under a stable document ID."
struct PrepareRequest {
    query: Arc<MutationStep<IndexDocumentInput, IndexDocumentOperation>>,
}
impl Step for PrepareRequest {
    type Input = Request;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            MutationStep<IndexDocumentInput, IndexDocumentOperation>,
        >(
            &self.query,
            IndexDocumentInput {
                index: request.index,
                document_id: request.document_id,
                source: request.source.into(),
            },
        ))
    }
}

struct IndexDocumentFlow {
    start: PrepareRequest,
    query: Arc<MutationStep<IndexDocumentInput, IndexDocumentOperation>>,
    complete: CompleteIndexDocument,
}

impl IndexDocumentFlow {
    fn new(operation: IndexDocumentOperation) -> Result<Self, ValidationError> {
        let complete = CompleteIndexDocument;
        let config = MutationStepConfig::new(
            "IndexDocument",
            StepAnnotations::new(
                "elasticsearch",
                "IndexDocument",
                "Replace the full source under a stable document ID.",
            ),
            operation,
            ConnectionRef::new("elasticsearch", CONNECTION_NAME),
            |input: &IndexDocumentInput| input.clone(),
            BTreeMap::from([("indexed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_index_document_step(config)?);
        Ok(Self {
            start: PrepareRequest {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for IndexDocumentFlow {
    type StartInput = Request;

    fn flow_type(&self) -> &'static str {
        "RustElasticsearchIndexDocument"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<IndexDocumentInput, IndexDocumentOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(IndexDocumentFlow::new(client.index_document())?)
}

#[test]
fn retries_and_returns_index_document() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new("indexDocument")?);
    let client = provider.client()?;
    let result: IndexedDocument = support::read_once(
        || IndexDocumentFlow::new(client.index_document()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
