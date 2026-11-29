// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_heap::{
    Client, SetUserPropertiesInput, SetUserPropertiesOperation, UserPropertiesResult,
    new_set_user_properties_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "heap";

// dex:group group-id:set-user-properties group-label:"SetUserProperties"
// dex:explanation text:"Complete the Flow with the selected Heap result."
struct CompleteSetUserProperties;

impl Step for CompleteSetUserProperties {
    type Input = MutationResult<Option<UserPropertiesResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SetUserPropertiesFlow {
    update: MutationStep<SetUserPropertiesInput, SetUserPropertiesOperation>,
    complete: CompleteSetUserProperties,
}

impl SetUserPropertiesFlow {
    fn new(operation: SetUserPropertiesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteSetUserProperties;
        let config = MutationStepConfig::new(
            "SetUserProperties",
            StepAnnotations::new(
                "set-user-properties",
                "SetUserProperties",
                "Submit a setUserProperties write in the Heap environment.",
            ),
            operation,
            ConnectionRef::new("heap", CONNECTION_NAME),
            |input: &SetUserPropertiesInput| input.clone(),
            BTreeMap::from([("accepted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            update: new_set_user_properties_step(config)?,
            complete,
        })
    }
}

impl Flow for SetUserPropertiesFlow {
    type StartInput = SetUserPropertiesInput;

    fn flow_type(&self) -> &'static str {
        "RustHeapSetUserProperties"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.update).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SetUserPropertiesFlow::new(client.set_user_properties())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::HeapApi::start("SetUserProperties")?;
    let client = fixture.client()?;
    let result: UserPropertiesResult = support::read_once(
        || SetUserPropertiesFlow::new(client.set_user_properties()),
        SetUserPropertiesInput {
            identity: "member-1".into(),
            properties: Some(BTreeMap::from([("Plan".into(), "Pro".into())])),
        },
    )?;
    assert!(result.accepted);
    fixture.verify();
    Ok(())
}
