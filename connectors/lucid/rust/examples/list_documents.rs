// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_lucid::{
    Client, DocumentsPage, ListDocumentsInput, ListDocumentsOperation, new_list_documents_step,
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
struct ListDocumentsRequest {
    #[serde(default)]
    page_token: String,
}

// dex:group group-id:list-documents group-label:"ListDocuments"
// dex:explanation text:"Complete the Flow with the selected Lucid result."
struct CompleteListDocuments;

impl Step for CompleteListDocuments {
    type Input = QueryResult<Option<DocumentsPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:lucid group-label:"Lucid"
// dex:explanation text:"Map the caller's selection to the Lucid query."
struct PrepareListDocuments {
    query: Arc<QueryStep<ListDocumentsInput, ListDocumentsOperation>>,
}
impl Step for PrepareListDocuments {
    type Input = ListDocumentsRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = ListDocumentsInput {
            page_token: request.page_token,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListDocumentsInput, ListDocumentsOperation>,
        >(&self.query, filters))
    }
}

struct ListDocumentsFlow {
    start: PrepareListDocuments,
    query: Arc<QueryStep<ListDocumentsInput, ListDocumentsOperation>>,
    complete: CompleteListDocuments,
}

impl ListDocumentsFlow {
    fn new(operation: ListDocumentsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListDocuments;
        let config = QueryStepConfig::new(
            "ListDocuments",
            StepAnnotations::new(
                "list-documents",
                "ListDocuments",
                "List a page of accessible documents.",
            ),
            operation,
            ConnectionRef::new("lucid", CONNECTION_NAME),
            |input: &ListDocumentsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_documents_step(config)?);
        Ok(Self {
            start: PrepareListDocuments {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListDocumentsFlow {
    type StartInput = ListDocumentsRequest;

    fn flow_type(&self) -> &'static str {
        "RustLucidListDocuments"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListDocumentsInput, ListDocumentsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListDocumentsFlow::new(client.list_documents())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listDocuments")?;
    let client = fixture.client()?;
    let result: DocumentsPage = support::read_once(
        || ListDocumentsFlow::new(client.list_documents()),
        ListDocumentsRequest {
            page_token: "cursor-1".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
