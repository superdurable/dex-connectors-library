// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_amazon_lambda::{
    Client, DeleteFunctionInput, DeleteFunctionOperation, FunctionWriteResult,
    new_delete_function_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "amazon-lambda";

#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct DeleteFunctionRequest {
    function_name: String,
}

// dex:group group-id:amazon-lambda group-label:"Amazon Lambda"
// dex:explanation text:"Complete the Flow with the selected Lambda result."
struct CompleteDeleteFunction;

impl Step for CompleteDeleteFunction {
    type Input = MutationResult<Option<FunctionWriteResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:amazon-lambda group-label:"Amazon Lambda"
// dex:explanation text:"Delete the named Lambda function."
struct PrepareDeleteFunction {
    mutation: Arc<MutationStep<DeleteFunctionInput, DeleteFunctionOperation>>,
}
impl Step for PrepareDeleteFunction {
    type Input = DeleteFunctionRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            MutationStep<DeleteFunctionInput, DeleteFunctionOperation>,
        >(
            &self.mutation,
            DeleteFunctionInput {
                function_name: input.function_name,
            },
        ))
    }
}

struct DeleteFunctionFlow {
    start: PrepareDeleteFunction,
    mutation: Arc<MutationStep<DeleteFunctionInput, DeleteFunctionOperation>>,
    complete: CompleteDeleteFunction,
}

impl DeleteFunctionFlow {
    fn new(operation: DeleteFunctionOperation) -> Result<Self, ValidationError> {
        let complete = CompleteDeleteFunction;
        let config = MutationStepConfig::new(
            "DeleteFunction",
            StepAnnotations::new(
                "amazon-lambda",
                "DeleteFunction",
                "Delete the named Lambda function.",
            ),
            operation,
            ConnectionRef::new("amazon-lambda", CONNECTION_NAME),
            |input: &DeleteFunctionInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        let mutation = Arc::new(new_delete_function_step(config)?);
        Ok(Self {
            start: PrepareDeleteFunction {
                mutation: mutation.clone(),
            },
            mutation,
            complete,
        })
    }
}

impl Flow for DeleteFunctionFlow {
    type StartInput = DeleteFunctionRequest;

    fn flow_type(&self) -> &'static str {
        "RustAmazonLambdaDeleteFunction"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<DeleteFunctionInput, DeleteFunctionOperation>>(&self.mutation)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteFunctionFlow::new(client.delete_function())?)
}

#[test]
fn retries_and_returns_delete_function() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("deleteFunction")?;
    let client = provider.client()?;
    let result: FunctionWriteResult = support::read_once(
        || DeleteFunctionFlow::new(client.delete_function()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
