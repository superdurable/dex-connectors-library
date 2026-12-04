// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_mongodb::{
    Client, DocumentSet, FindDocumentsInput, FindDocumentsOperation, new_find_documents_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "mongodb";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct StatusRequest {
    collection: String,
    status: String,
}

// dex:group group-id:find-documents group-label:"FindDocuments"
// dex:explanation text:"Complete the Flow with the selected MongoDB result."
struct CompleteFindDocuments;

impl Step for CompleteFindDocuments {
    type Input = QueryResult<Option<DocumentSet>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:mongodb group-label:"MongoDB"
// dex:explanation text:"Map the caller's selection to the MongoDB query."
struct PrepareFindDocuments {
    query: Arc<QueryStep<FindDocumentsInput, FindDocumentsOperation>>,
}
impl Step for PrepareFindDocuments {
    type Input = StatusRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = FindDocumentsInput {
            collection: request.collection,
            filter: serde_json::json!({"status":request.status}),
        };
        Ok(StepDecision::go_to::<
            QueryStep<FindDocumentsInput, FindDocumentsOperation>,
        >(&self.query, filters))
    }
}

struct FindDocumentsFlow {
    start: PrepareFindDocuments,
    query: Arc<QueryStep<FindDocumentsInput, FindDocumentsOperation>>,
    complete: CompleteFindDocuments,
}

impl FindDocumentsFlow {
    fn new(operation: FindDocumentsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteFindDocuments;
        let config = QueryStepConfig::new(
            "FindDocuments",
            StepAnnotations::new(
                "find-documents",
                "FindDocuments",
                "Find documents with the selected status.",
            ),
            operation,
            ConnectionRef::new("mongodb", CONNECTION_NAME),
            |input: &FindDocumentsInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_find_documents_step(config)?);
        Ok(Self {
            start: PrepareFindDocuments {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for FindDocumentsFlow {
    type StartInput = StatusRequest;

    fn flow_type(&self) -> &'static str {
        "RustMongoDBFindDocuments"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<FindDocumentsInput, FindDocumentsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(FindDocumentsFlow::new(client.find_documents())?)
}
#[test]
#[ignore = "requires the native MongoDB service and dexcli dev"]
fn reads_through_native_mongodb_and_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::CollectionFixture::new()?;
    let client = fixture.client()?;
    let result: DocumentSet = support::read_once(
        || FindDocumentsFlow::new(client.find_documents()),
        StatusRequest {
            collection: fixture.collection.clone(),
            status: "active".into(),
        },
    )?;
    assert_eq!(result.documents.len(), 2);
    assert!(result.documents.iter().all(|doc| doc["status"] == "active"));
    fixture.drop_collection()?;
    Ok(())
}
