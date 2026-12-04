// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_newsapi::{
    Client, ListSourcesInput, ListSourcesOperation, SourcesPage, new_list_sources_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "newsapi";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct PublisherRequest {
    language: String,
}

// dex:group group-id:list-sources group-label:"ListSources"
// dex:explanation text:"Complete the Flow with the selected NewsAPI result."
struct CompleteListSources;

impl Step for CompleteListSources {
    type Input = QueryResult<Option<SourcesPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:newsapi group-label:"NewsAPI"
// dex:explanation text:"Map the caller's selection to the NewsAPI query."
struct PrepareListSources {
    query: Arc<QueryStep<ListSourcesInput, ListSourcesOperation>>,
}
impl Step for PrepareListSources {
    type Input = PublisherRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = ListSourcesInput {
            language: request.language,
            ..Default::default()
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListSourcesInput, ListSourcesOperation>,
        >(&self.query, filters))
    }
}

struct ListSourcesFlow {
    start: PrepareListSources,
    query: Arc<QueryStep<ListSourcesInput, ListSourcesOperation>>,
    complete: CompleteListSources,
}

impl ListSourcesFlow {
    fn new(operation: ListSourcesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListSources;
        let config = QueryStepConfig::new(
            "ListSources",
            StepAnnotations::new(
                "list-sources",
                "ListSources",
                "List publishers in a language.",
            ),
            operation,
            ConnectionRef::new("newsapi", CONNECTION_NAME),
            |input: &ListSourcesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_sources_step(config)?);
        Ok(Self {
            start: PrepareListSources {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListSourcesFlow {
    type StartInput = PublisherRequest;

    fn flow_type(&self) -> &'static str {
        "RustNewsAPIListSources"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListSourcesInput, ListSourcesOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListSourcesFlow::new(client.list_sources())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::NewsApi::start("ListSources")?;
    let client = fixture.client()?;
    let result: SourcesPage = support::read_once(
        || ListSourcesFlow::new(client.list_sources()),
        PublisherRequest {
            language: "en".into(),
        },
    )?;
    assert_eq!(result.sources[0].id, "paper");
    fixture.verify();
    Ok(())
}
