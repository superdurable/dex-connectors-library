// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_netlify::{
    CancelDeployInput, CancelDeployOperation, Client, Deploy, new_cancel_deploy_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "netlify";

#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct CancelDeployRequest {
    deploy_id: String,
}

// dex:group group-id:close group-label:"Netlify"
// dex:explanation text:"Complete the Flow with the selected Netlify result."
struct CompleteCancelDeploy;

impl Step for CompleteCancelDeploy {
    type Input = MutationResult<Option<Deploy>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Netlify"
// dex:explanation text:"Cancel the selected Netlify deploy."
struct PrepareCancelDeploy {
    mutation: Arc<MutationStep<CancelDeployInput, CancelDeployOperation>>,
}
impl Step for PrepareCancelDeploy {
    type Input = CancelDeployRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            MutationStep<CancelDeployInput, CancelDeployOperation>,
        >(
            &self.mutation,
            CancelDeployInput {
                deploy_id: input.deploy_id,
            },
        ))
    }
}

struct CancelDeployFlow {
    start: PrepareCancelDeploy,
    mutation: Arc<MutationStep<CancelDeployInput, CancelDeployOperation>>,
    complete: CompleteCancelDeploy,
}

impl CancelDeployFlow {
    fn new(operation: CancelDeployOperation) -> Result<Self, ValidationError> {
        let complete = CompleteCancelDeploy;
        let config = MutationStepConfig::new(
            "CancelDeploy",
            StepAnnotations::new(
                "netlify",
                "CancelDeploy",
                "Cancel the selected Netlify deploy.",
            ),
            operation,
            ConnectionRef::new("netlify", CONNECTION_NAME),
            |input: &CancelDeployInput| input.clone(),
            BTreeMap::from([("cancelled".to_owned(), BranchTarget::to(&complete))]),
        );
        let mutation = Arc::new(new_cancel_deploy_step(config)?);
        Ok(Self {
            start: PrepareCancelDeploy {
                mutation: mutation.clone(),
            },
            mutation,
            complete,
        })
    }
}

impl Flow for CancelDeployFlow {
    type StartInput = CancelDeployRequest;

    fn flow_type(&self) -> &'static str {
        "RustNetlifyCancelDeploy"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<CancelDeployInput, CancelDeployOperation>>(&self.mutation)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CancelDeployFlow::new(client.cancel_deploy())?)
}

#[test]
fn retries_and_returns_cancel_deploy() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("cancelDeploy")?;
    let client = provider.client()?;
    let result: Deploy = support::read_once(
        || CancelDeployFlow::new(client.cancel_deploy()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
