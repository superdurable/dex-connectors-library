// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_atlassian_confluence::{
    Client, SearchPagesInput, SearchPagesOperation, SearchPagesOutput, new_search_pages_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error, sync::Arc};

const CONNECTION_NAME: &str = "confluence";

// dex:group group-id:confluence-pages group-label:"Confluence records"
// dex:explanation text:"Return the page matches from the Confluence search."
struct ReturnPages;

impl Step for ReturnPages {
    type Input = QueryResult<Option<SearchPagesOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SearchPagesFlow {
    query: QueryStep<SearchPagesInput, SearchPagesOperation>,
    complete: ReturnPages,
}

impl SearchPagesFlow {
    fn new(operation: SearchPagesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnPages;
        let config = QueryStepConfig::new(
            "SearchPages",
            StepAnnotations::new(
                "confluence-pages",
                "Confluence records",
                "Search Confluence pages using typed CQL filters.",
            ),
            operation,
            ConnectionRef::new("atlassian", CONNECTION_NAME),
            |input: &SearchPagesInput| input.clone(),
            BTreeMap::from([("searched".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_search_pages_step(config)?,
            complete,
        })
    }
}

impl Flow for SearchPagesFlow {
    type StartInput = SearchPagesInput;

    fn flow_type(&self) -> &'static str {
        "RustConfluenceSearchPages"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SearchPagesFlow::new(client.search_pages())?)
}

#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProvider::new("searchPages-success", 0)?;
    let client = fixture.client()?;
    let result: SearchPagesOutput = support::read_once(
        || SearchPagesFlow::new(client.search_pages()),
        fixture.input(),
    )?;
    fixture.verify(result);
    Ok(())
}
