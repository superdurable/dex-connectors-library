// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_lucid::{
    Client, DocumentDetails, GetDocumentInput, GetDocumentOperation, new_get_document_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "lucid";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetDocumentRequest {
    id: String,
}

// dex:group group-id:get-document group-label:"GetDocument"
// dex:explanation text:"Complete the Flow with the selected Lucid result."
struct CompleteGetDocument;

impl Step for CompleteGetDocument {
    type Input = QueryResult<Option<DocumentDetails>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:lucid group-label:"Lucid"
// dex:explanation text:"Map the caller's selection to the Lucid query."
struct PrepareGetDocument {
    query: Arc<QueryStep<GetDocumentInput, GetDocumentOperation>>,
}
impl Step for PrepareGetDocument {
    type Input = GetDocumentRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetDocumentInput { id: request.id };
        Ok(StepDecision::go_to::<
            QueryStep<GetDocumentInput, GetDocumentOperation>,
        >(&self.query, filters))
    }
}

struct GetDocumentFlow {
    start: PrepareGetDocument,
    query: Arc<QueryStep<GetDocumentInput, GetDocumentOperation>>,
    complete: CompleteGetDocument,
}

impl GetDocumentFlow {
    fn new(operation: GetDocumentOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetDocument;
        let config = QueryStepConfig::new(
            "GetDocument",
            StepAnnotations::new(
                "get-document",
                "GetDocument",
                "Read selected metadata for one document.",
            ),
            operation,
            ConnectionRef::new("lucid", CONNECTION_NAME),
            |input: &GetDocumentInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_document_step(config)?);
        Ok(Self {
            start: PrepareGetDocument {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetDocumentFlow {
    type StartInput = GetDocumentRequest;

    fn flow_type(&self) -> &'static str {
        "RustLucidGetDocument"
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
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getDocument")?;
    let client = fixture.client()?;
    let result: DocumentDetails = support::read_once(
        || GetDocumentFlow::new(client.get_document()),
        GetDocumentRequest {
            id: "110808fd-4553-4316-bccf-4f25ff59a532".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
