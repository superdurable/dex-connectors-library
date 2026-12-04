// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_amazon_lambda::{
    Client, FunctionDetails, GetFunctionInput, GetFunctionOperation, new_get_function_step,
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
struct GetFunctionRequest {
    function_name: String,
}

// dex:group group-id:amazon-lambda group-label:"Amazon Lambda"
// dex:explanation text:"Complete the Flow with the selected Lambda result."
struct CompleteGetFunction;

impl Step for CompleteGetFunction {
    type Input = QueryResult<Option<FunctionDetails>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:amazon-lambda group-label:"Amazon Lambda"
// dex:explanation text:"Read the named Lambda function."
struct PrepareGetFunction {
    query: Arc<QueryStep<GetFunctionInput, GetFunctionOperation>>,
}
impl Step for PrepareGetFunction {
    type Input = GetFunctionRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<GetFunctionInput, GetFunctionOperation>,
        >(
            &self.query,
            GetFunctionInput {
                function_name: input.function_name,
            },
        ))
    }
}

struct GetFunctionFlow {
    start: PrepareGetFunction,
    query: Arc<QueryStep<GetFunctionInput, GetFunctionOperation>>,
    complete: CompleteGetFunction,
}

impl GetFunctionFlow {
    fn new(operation: GetFunctionOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetFunction;
        let config = QueryStepConfig::new(
            "GetFunction",
            StepAnnotations::new(
                "amazon-lambda",
                "GetFunction",
                "Read the named Lambda function.",
            ),
            operation,
            ConnectionRef::new("amazon-lambda", CONNECTION_NAME),
            |input: &GetFunctionInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_function_step(config)?);
        Ok(Self {
            start: PrepareGetFunction {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetFunctionFlow {
    type StartInput = GetFunctionRequest;

    fn flow_type(&self) -> &'static str {
        "RustAmazonLambdaGetFunction"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetFunctionInput, GetFunctionOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetFunctionFlow::new(client.get_function())?)
}

#[test]
fn retries_and_returns_get_function() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("getFunction")?;
    let client = provider.client()?;
    let result: FunctionDetails = support::read_once(
        || GetFunctionFlow::new(client.get_function()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
