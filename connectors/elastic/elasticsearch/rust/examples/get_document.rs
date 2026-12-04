// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_elastic_elasticsearch::{
    Client, GetDocumentInput, GetDocumentOperation, RetrievedDocument, new_get_document_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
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
struct CompleteGetDocument;

impl Step for CompleteGetDocument {
    type Input = QueryResult<Option<RetrievedDocument>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:elasticsearch group-label:"Elasticsearch"
// dex:explanation text:"Retrieve one document by its stable ID."
struct PrepareRequest {
    query: Arc<QueryStep<GetDocumentInput, GetDocumentOperation>>,
}
impl Step for PrepareRequest {
    type Input = Request;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<GetDocumentInput, GetDocumentOperation>,
        >(
            &self.query,
            GetDocumentInput {
                index: request.index,
                document_id: request.document_id,
            },
        ))
    }
}

struct GetDocumentFlow {
    start: PrepareRequest,
    query: Arc<QueryStep<GetDocumentInput, GetDocumentOperation>>,
    complete: CompleteGetDocument,
}

impl GetDocumentFlow {
    fn new(operation: GetDocumentOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetDocument;
        let config = QueryStepConfig::new(
            "GetDocument",
            StepAnnotations::new(
                "elasticsearch",
                "GetDocument",
                "Retrieve one document by its stable ID.",
            ),
            operation,
            ConnectionRef::new("elasticsearch", CONNECTION_NAME),
            |input: &GetDocumentInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_document_step(config)?);
        Ok(Self {
            start: PrepareRequest {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetDocumentFlow {
    type StartInput = Request;

    fn flow_type(&self) -> &'static str {
        "RustElasticsearchGetDocument"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetDocumentInput, GetDocumentOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetDocumentFlow::new(client.get_document())?)
}

#[test]
fn retries_and_returns_get_document() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new("getDocument")?);
    let client = provider.client()?;
    let result: RetrievedDocument = support::read_once(
        || GetDocumentFlow::new(client.get_document()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
