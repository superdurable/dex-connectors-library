// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_amazon_lambda::{
    Client, FunctionPage, ListFunctionsInput, ListFunctionsOperation, new_list_functions_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "amazon-lambda";

#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ListFunctionsRequest {
    marker: String,
    max_items: i64,
}

// dex:group group-id:amazon-lambda group-label:"Amazon Lambda"
// dex:explanation text:"Complete the Flow with the selected Lambda result."
struct CompleteListFunctions;

impl Step for CompleteListFunctions {
    type Input = QueryResult<Option<FunctionPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:amazon-lambda group-label:"Amazon Lambda"
// dex:explanation text:"Read one page of Lambda functions."
struct PrepareListFunctions {
    query: Arc<QueryStep<ListFunctionsInput, ListFunctionsOperation>>,
}
impl Step for PrepareListFunctions {
    type Input = ListFunctionsRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<ListFunctionsInput, ListFunctionsOperation>,
        >(
            &self.query,
            ListFunctionsInput {
                marker: input.marker,
                max_items: input.max_items,
            },
        ))
    }
}

struct ListFunctionsFlow {
    start: PrepareListFunctions,
    query: Arc<QueryStep<ListFunctionsInput, ListFunctionsOperation>>,
    complete: CompleteListFunctions,
}

impl ListFunctionsFlow {
    fn new(operation: ListFunctionsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListFunctions;
        let config = QueryStepConfig::new(
            "ListFunctions",
            StepAnnotations::new(
                "amazon-lambda",
                "ListFunctions",
                "Read one page of Lambda functions.",
            ),
            operation,
            ConnectionRef::new("amazon-lambda", CONNECTION_NAME),
            |input: &ListFunctionsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_functions_step(config)?);
        Ok(Self {
            start: PrepareListFunctions {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListFunctionsFlow {
    type StartInput = ListFunctionsRequest;

    fn flow_type(&self) -> &'static str {
        "RustAmazonLambdaListFunctions"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListFunctionsInput, ListFunctionsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListFunctionsFlow::new(client.list_functions())?)
}

#[test]
fn retries_and_returns_list_functions() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("listFunctions")?;
    let client = provider.client()?;
    let result: FunctionPage = support::read_once(
        || ListFunctionsFlow::new(client.list_functions()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
