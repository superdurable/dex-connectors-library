// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_elastic_elasticsearch::{
    Client, SearchDocumentsInput, SearchDocumentsOperation, SearchPage, new_search_documents_step,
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
    /// Lucene query string.
    query: String,
    /// Hit limit. Zero selects ten.
    #[serde(default)]
    size: i64,
    /// Offset into the result window.
    #[serde(default)]
    from: i64,
}

// dex:group group-id:elasticsearch group-label:"Elasticsearch"
// dex:explanation text:"Complete the Flow with the selected Elasticsearch result."
struct CompleteSearchDocuments;

impl Step for CompleteSearchDocuments {
    type Input = QueryResult<Option<SearchPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:elasticsearch group-label:"Elasticsearch"
// dex:explanation text:"Search one index for matching documents."
struct PrepareRequest {
    query: Arc<QueryStep<SearchDocumentsInput, SearchDocumentsOperation>>,
}
impl Step for PrepareRequest {
    type Input = Request;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<SearchDocumentsInput, SearchDocumentsOperation>,
        >(
            &self.query,
            SearchDocumentsInput {
                index: request.index,
                query: request.query,
                size: request.size,
                from: request.from,
            },
        ))
    }
}

struct SearchDocumentsFlow {
    start: PrepareRequest,
    query: Arc<QueryStep<SearchDocumentsInput, SearchDocumentsOperation>>,
    complete: CompleteSearchDocuments,
}

impl SearchDocumentsFlow {
    fn new(operation: SearchDocumentsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteSearchDocuments;
        let config = QueryStepConfig::new(
            "SearchDocuments",
            StepAnnotations::new(
                "elasticsearch",
                "SearchDocuments",
                "Search one index for matching documents.",
            ),
            operation,
            ConnectionRef::new("elasticsearch", CONNECTION_NAME),
            |input: &SearchDocumentsInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_search_documents_step(config)?);
        Ok(Self {
            start: PrepareRequest {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for SearchDocumentsFlow {
    type StartInput = Request;

    fn flow_type(&self) -> &'static str {
        "RustElasticsearchSearchDocuments"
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
fn retries_and_returns_search_documents() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new("searchDocuments")?);
    let client = provider.client()?;
    let result: SearchPage = support::read_once(
        || SearchDocumentsFlow::new(client.search_documents()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
