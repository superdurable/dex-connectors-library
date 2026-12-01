// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_amazon_lambda::{
    Client, FunctionDetails, UpdateFunctionDescriptionInput, UpdateFunctionDescriptionOperation,
    new_update_function_description_step,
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
struct UpdateFunctionDescriptionRequest {
    function_name: String,
    description: String,
}

// dex:group group-id:amazon-lambda group-label:"Amazon Lambda"
// dex:explanation text:"Complete the Flow with the selected Lambda result."
struct CompleteUpdateFunctionDescription;

impl Step for CompleteUpdateFunctionDescription {
    type Input = MutationResult<Option<FunctionDetails>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:amazon-lambda group-label:"Amazon Lambda"
// dex:explanation text:"Replace the named Lambda function description."
struct PrepareUpdateFunctionDescription {
    mutation: Arc<MutationStep<UpdateFunctionDescriptionInput, UpdateFunctionDescriptionOperation>>,
}
impl Step for PrepareUpdateFunctionDescription {
    type Input = UpdateFunctionDescriptionRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            MutationStep<UpdateFunctionDescriptionInput, UpdateFunctionDescriptionOperation>,
        >(
            &self.mutation,
            UpdateFunctionDescriptionInput {
                function_name: input.function_name,
                description: input.description,
            },
        ))
    }
}

struct UpdateFunctionDescriptionFlow {
    start: PrepareUpdateFunctionDescription,
    mutation: Arc<MutationStep<UpdateFunctionDescriptionInput, UpdateFunctionDescriptionOperation>>,
    complete: CompleteUpdateFunctionDescription,
}

impl UpdateFunctionDescriptionFlow {
    fn new(operation: UpdateFunctionDescriptionOperation) -> Result<Self, ValidationError> {
        let complete = CompleteUpdateFunctionDescription;
        let config = MutationStepConfig::new(
            "UpdateFunctionDescription",
            StepAnnotations::new(
                "amazon-lambda",
                "UpdateFunctionDescription",
                "Replace the named Lambda function description.",
            ),
            operation,
            ConnectionRef::new("amazon-lambda", CONNECTION_NAME),
            |input: &UpdateFunctionDescriptionInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        let mutation = Arc::new(new_update_function_description_step(config)?);
        Ok(Self {
            start: PrepareUpdateFunctionDescription {
                mutation: mutation.clone(),
            },
            mutation,
            complete,
        })
    }
}

impl Flow for UpdateFunctionDescriptionFlow {
    type StartInput = UpdateFunctionDescriptionRequest;

    fn flow_type(&self) -> &'static str {
        "RustAmazonLambdaUpdateFunctionDescription"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<UpdateFunctionDescriptionInput, UpdateFunctionDescriptionOperation>>(&self.mutation)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateFunctionDescriptionFlow::new(
        client.update_function_description(),
    )?)
}

#[test]
fn retries_and_returns_update_function_description() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("updateFunctionDescription")?;
    let client = provider.client()?;
    let result: FunctionDetails = support::read_once(
        || UpdateFunctionDescriptionFlow::new(client.update_function_description()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
