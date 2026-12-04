// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_lucid::{
    Client, DocumentsPage, SearchDocumentsInput, SearchDocumentsOperation,
    new_search_documents_step,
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
struct SearchDocumentsRequest {
    keywords: String,
    #[serde(default)]
    page_token: String,
}

// dex:group group-id:search-documents group-label:"SearchDocuments"
// dex:explanation text:"Complete the Flow with the selected Lucid result."
struct CompleteSearchDocuments;

impl Step for CompleteSearchDocuments {
    type Input = QueryResult<Option<DocumentsPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:lucid group-label:"Lucid"
// dex:explanation text:"Map the caller's selection to the Lucid query."
struct PrepareSearchDocuments {
    query: Arc<QueryStep<SearchDocumentsInput, SearchDocumentsOperation>>,
}
impl Step for PrepareSearchDocuments {
    type Input = SearchDocumentsRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = SearchDocumentsInput {
            keywords: request.keywords,
            page_token: request.page_token,
        };
        Ok(StepDecision::go_to::<
            QueryStep<SearchDocumentsInput, SearchDocumentsOperation>,
        >(&self.query, filters))
    }
}

struct SearchDocumentsFlow {
    start: PrepareSearchDocuments,
    query: Arc<QueryStep<SearchDocumentsInput, SearchDocumentsOperation>>,
    complete: CompleteSearchDocuments,
}

impl SearchDocumentsFlow {
    fn new(operation: SearchDocumentsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteSearchDocuments;
        let config = QueryStepConfig::new(
            "SearchDocuments",
            StepAnnotations::new(
                "search-documents",
                "SearchDocuments",
                "Search accessible documents by keywords.",
            ),
            operation,
            ConnectionRef::new("lucid", CONNECTION_NAME),
            |input: &SearchDocumentsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_search_documents_step(config)?);
        Ok(Self {
            start: PrepareSearchDocuments {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for SearchDocumentsFlow {
    type StartInput = SearchDocumentsRequest;

    fn flow_type(&self) -> &'static str {
        "RustLucidSearchDocuments"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<SearchDocumentsInput, SearchDocumentsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SearchDocumentsFlow::new(client.search_documents())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("searchDocuments")?;
    let client = fixture.client()?;
    let result: DocumentsPage = support::read_once(
        || SearchDocumentsFlow::new(client.search_documents()),
        SearchDocumentsRequest {
            keywords: "roadmap".into(),
            page_token: "cursor-1".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
