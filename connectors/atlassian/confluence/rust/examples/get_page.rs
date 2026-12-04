// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_atlassian_confluence::{
    Client, GetPageInput, GetPageOperation, Page, new_get_page_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error, sync::Arc};

const CONNECTION_NAME: &str = "confluence";

// dex:group group-id:confluence-pages group-label:"Confluence records"
// dex:explanation text:"Return the page and its converted body."
struct ReturnPage;

impl Step for ReturnPage {
    type Input = QueryResult<Option<Page>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetPageFlow {
    query: QueryStep<GetPageInput, GetPageOperation>,
    complete: ReturnPage,
}

impl GetPageFlow {
    fn new(operation: GetPageOperation) -> Result<Self, ValidationError> {
        let complete = ReturnPage;
        let config = QueryStepConfig::new(
            "GetPage",
            StepAnnotations::new(
                "confluence-pages",
                "Confluence records",
                "Read one Confluence page and convert its body.",
            ),
            operation,
            ConnectionRef::new("atlassian", CONNECTION_NAME),
            |input: &GetPageInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_page_step(config)?,
            complete,
        })
    }
}

impl Flow for GetPageFlow {
    type StartInput = GetPageInput;

    fn flow_type(&self) -> &'static str {
        "RustConfluenceGetPage"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetPageFlow::new(client.get_page())?)
}

#[test]
fn retries_storage_and_atlas_doc_format_reads_in_dex() -> Result<(), Box<dyn Error>> {
    for scenario in ["getPage-success", "getPage-adf"] {
        let fixture = support::fixture::RecordedProvider::new(scenario, 0)?;
        let client = fixture.client()?;
        let page: Page =
            support::read_once(|| GetPageFlow::new(client.get_page()), fixture.input())?;
        fixture.verify(page);
    }
    Ok(())
}
