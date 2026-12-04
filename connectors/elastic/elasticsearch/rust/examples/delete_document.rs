// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_elastic_elasticsearch::{
    Client, DeleteDocumentInput, DeleteDocumentOperation, DeletedDocument, new_delete_document_step,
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
}

// dex:group group-id:elasticsearch group-label:"Elasticsearch"
// dex:explanation text:"Complete the Flow with the selected Elasticsearch result."
struct CompleteDeleteDocument;

impl Step for CompleteDeleteDocument {
    type Input = MutationResult<Option<DeletedDocument>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:elasticsearch group-label:"Elasticsearch"
// dex:explanation text:"Ensure the document is absent."
struct PrepareRequest {
    query: Arc<MutationStep<DeleteDocumentInput, DeleteDocumentOperation>>,
}
impl Step for PrepareRequest {
    type Input = Request;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            MutationStep<DeleteDocumentInput, DeleteDocumentOperation>,
        >(
            &self.query,
            DeleteDocumentInput {
                index: request.index,
                document_id: request.document_id,
            },
        ))
    }
}

struct DeleteDocumentFlow {
    start: PrepareRequest,
    query: Arc<MutationStep<DeleteDocumentInput, DeleteDocumentOperation>>,
    complete: CompleteDeleteDocument,
}

impl DeleteDocumentFlow {
    fn new(operation: DeleteDocumentOperation) -> Result<Self, ValidationError> {
        let complete = CompleteDeleteDocument;
        let config = MutationStepConfig::new(
            "DeleteDocument",
            StepAnnotations::new(
                "elasticsearch",
                "DeleteDocument",
                "Ensure the document is absent.",
            ),
            operation,
            ConnectionRef::new("elasticsearch", CONNECTION_NAME),
            |input: &DeleteDocumentInput| input.clone(),
            BTreeMap::from([("absent".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_delete_document_step(config)?);
        Ok(Self {
            start: PrepareRequest {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for DeleteDocumentFlow {
    type StartInput = Request;

    fn flow_type(&self) -> &'static str {
        "RustElasticsearchDeleteDocument"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<DeleteDocumentInput, DeleteDocumentOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteDocumentFlow::new(client.delete_document())?)
}

#[test]
fn retries_and_returns_delete_document() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new("deleteDocument")?);
    let client = provider.client()?;
    let result: DeletedDocument = support::read_once(
        || DeleteDocumentFlow::new(client.delete_document()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
