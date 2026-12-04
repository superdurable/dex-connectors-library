// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    CallPage, Client, ListCallsInput, ListCallsOperation, new_list_calls_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "close";

/// Start input for the Close query.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ListCallsRequest {
    lead_id: String,
    #[serde(default)]
    skip: i64,
    #[serde(default)]
    limit: i64,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteListCalls;

impl Step for CompleteListCalls {
    type Input = QueryResult<Option<CallPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read a page of calls from Close."
struct PrepareListCalls {
    query: Arc<QueryStep<ListCallsInput, ListCallsOperation>>,
}
impl Step for PrepareListCalls {
    type Input = ListCallsRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let query_input = ListCallsInput {
            lead_id: input.lead_id,
            skip: input.skip,
            limit: input.limit,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListCallsInput, ListCallsOperation>,
        >(&self.query, query_input))
    }
}

struct ListCallsFlow {
    start: PrepareListCalls,
    query: Arc<QueryStep<ListCallsInput, ListCallsOperation>>,
    complete: CompleteListCalls,
}

impl ListCallsFlow {
    fn new(operation: ListCallsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListCalls;
        let config = QueryStepConfig::new(
            "ListCalls",
            StepAnnotations::new("close", "ListCalls", "Read a page of calls from Close."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &ListCallsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_calls_step(config)?);
        Ok(Self {
            start: PrepareListCalls {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListCallsFlow {
    type StartInput = ListCallsRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseListCalls"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListCallsInput, ListCallsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListCallsFlow::new(client.list_calls())?)
}

#[test]
fn retries_and_returns_list_calls() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("listCalls")?;
    let client = provider.client()?;
    let result: CallPage = support::read_once(
        || ListCallsFlow::new(client.list_calls()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
