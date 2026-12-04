// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_elastic_elasticsearch::{
    Client, IndexedDocument, UpdateDocumentInput, UpdateDocumentOperation, new_update_document_step,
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
    /// Fields to merge into the document.
    fields: serde_json::Map<String, serde_json::Value>,
}

// dex:group group-id:elasticsearch group-label:"Elasticsearch"
// dex:explanation text:"Complete the Flow with the selected Elasticsearch result."
struct CompleteUpdateDocument;

impl Step for CompleteUpdateDocument {
    type Input = MutationResult<Option<IndexedDocument>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:elasticsearch group-label:"Elasticsearch"
// dex:explanation text:"Merge absolute field values into an existing document."
struct PrepareRequest {
    query: Arc<MutationStep<UpdateDocumentInput, UpdateDocumentOperation>>,
}
impl Step for PrepareRequest {
    type Input = Request;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            MutationStep<UpdateDocumentInput, UpdateDocumentOperation>,
        >(
            &self.query,
            UpdateDocumentInput {
                index: request.index,
                document_id: request.document_id,
                fields: request.fields.into(),
            },
        ))
    }
}

struct UpdateDocumentFlow {
    start: PrepareRequest,
    query: Arc<MutationStep<UpdateDocumentInput, UpdateDocumentOperation>>,
    complete: CompleteUpdateDocument,
}

impl UpdateDocumentFlow {
    fn new(operation: UpdateDocumentOperation) -> Result<Self, ValidationError> {
        let complete = CompleteUpdateDocument;
        let config = MutationStepConfig::new(
            "UpdateDocument",
            StepAnnotations::new(
                "elasticsearch",
                "UpdateDocument",
                "Merge absolute field values into an existing document.",
            ),
            operation,
            ConnectionRef::new("elasticsearch", CONNECTION_NAME),
            |input: &UpdateDocumentInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_update_document_step(config)?);
        Ok(Self {
            start: PrepareRequest {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for UpdateDocumentFlow {
    type StartInput = Request;

    fn flow_type(&self) -> &'static str {
        "RustElasticsearchUpdateDocument"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<UpdateDocumentInput, UpdateDocumentOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateDocumentFlow::new(client.update_document())?)
}

#[test]
fn retries_and_returns_update_document() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new("updateDocument")?);
    let client = provider.client()?;
    let result: IndexedDocument = support::read_once(
        || UpdateDocumentFlow::new(client.update_document()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
