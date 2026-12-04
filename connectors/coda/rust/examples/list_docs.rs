// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_coda::{Client, DocsPage, ListDocsInput, ListDocsOperation, new_list_docs_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "coda";

// dex:group group-id:coda group-label:"Coda"
// dex:explanation text:"Return the listDocs result."
struct ReturnDocsPage;

impl Step for ReturnDocsPage {
    type Input = QueryResult<Option<DocsPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListDocsFlow {
    query: QueryStep<ListDocsInput, ListDocsOperation>,
    complete: ReturnDocsPage,
}

impl ListDocsFlow {
    fn new(operation: ListDocsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDocsPage;
        let config = QueryStepConfig::new(
            "ListDocs",
            StepAnnotations::new("coda", "Coda", "List one page of accessible documents."),
            operation,
            ConnectionRef::new("coda", CONNECTION_NAME),
            |input: &ListDocsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_docs_step(config)?,
            complete,
        })
    }
}

impl Flow for ListDocsFlow {
    type StartInput = ListDocsInput;

    fn flow_type(&self) -> &'static str {
        "RustCodaListDocs"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListDocsFlow::new(client.list_docs())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listDocs")?;
    let client = fixture.client()?;
    let result: DocsPage = support::read_once(
        || ListDocsFlow::new(client.list_docs()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
