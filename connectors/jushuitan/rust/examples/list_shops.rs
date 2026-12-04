// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_jushuitan::{
    Client, ListShopsInput, ListShopsOperation, ListShopsOutput, new_list_shops_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "jushuitan";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ListShopsRequest {
    page_index: i64,
    page_size: i64,
}

// dex:group group-id:shop-list group-label:"ListShops"
// dex:explanation text:"Complete the Flow with the selected Jushuitan result."
struct CompleteListShops;

impl Step for CompleteListShops {
    type Input = QueryResult<Option<ListShopsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:jushuitan group-label:"Jushuitan"
// dex:explanation text:"Map the caller's selection to the Jushuitan query."
struct PrepareListShops {
    query: Arc<QueryStep<ListShopsInput, ListShopsOperation>>,
}
impl Step for PrepareListShops {
    type Input = ListShopsRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = ListShopsInput {
            page_index: request.page_index,
            page_size: request.page_size,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListShopsInput, ListShopsOperation>,
        >(&self.query, filters))
    }
}

struct ListShopsFlow {
    start: PrepareListShops,
    query: Arc<QueryStep<ListShopsInput, ListShopsOperation>>,
    complete: CompleteListShops,
}

impl ListShopsFlow {
    fn new(operation: ListShopsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListShops;
        let config = QueryStepConfig::new(
            "ListShops",
            StepAnnotations::new("shop-list", "ListShops", "List one page of enabled shops."),
            operation,
            ConnectionRef::new("jushuitan", CONNECTION_NAME),
            |input: &ListShopsInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_shops_step(config)?);
        Ok(Self {
            start: PrepareListShops {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListShopsFlow {
    type StartInput = ListShopsRequest;

    fn flow_type(&self) -> &'static str {
        "RustJushuitanListShops"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListShopsInput, ListShopsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListShopsFlow::new(client.list_shops())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listShops")?;
    let client = fixture.client()?;
    let result: ListShopsOutput = support::read_once(
        || ListShopsFlow::new(client.list_shops()),
        ListShopsRequest {
            page_index: 1,
            page_size: 10,
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
