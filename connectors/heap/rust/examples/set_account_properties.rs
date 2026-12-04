// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_heap::{
    AccountPropertiesResult, Client, SetAccountPropertiesInput, SetAccountPropertiesOperation,
    new_set_account_properties_step,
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

// dex:group group-id:set-account-properties group-label:"SetAccountProperties"
// dex:explanation text:"Complete the Flow with the selected Heap result."
struct CompleteSetAccountProperties;

impl Step for CompleteSetAccountProperties {
    type Input = MutationResult<Option<AccountPropertiesResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SetAccountPropertiesFlow {
    update: MutationStep<SetAccountPropertiesInput, SetAccountPropertiesOperation>,
    complete: CompleteSetAccountProperties,
}

impl SetAccountPropertiesFlow {
    fn new(operation: SetAccountPropertiesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteSetAccountProperties;
        let config = MutationStepConfig::new(
            "SetAccountProperties",
            StepAnnotations::new(
                "set-account-properties",
                "SetAccountProperties",
                "Submit a setAccountProperties write in the Heap environment.",
            ),
            operation,
            ConnectionRef::new("heap", CONNECTION_NAME),
            |input: &SetAccountPropertiesInput| input.clone(),
            BTreeMap::from([("accepted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            update: new_set_account_properties_step(config)?,
            complete,
        })
    }
}

impl Flow for SetAccountPropertiesFlow {
    type StartInput = SetAccountPropertiesInput;

    fn flow_type(&self) -> &'static str {
        "RustHeapSetAccountProperties"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.update).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SetAccountPropertiesFlow::new(
        client.set_account_properties(),
    )?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::HeapApi::start("SetAccountProperties")?;
    let client = fixture.client()?;
    let result: AccountPropertiesResult = support::read_once(
        || SetAccountPropertiesFlow::new(client.set_account_properties()),
        SetAccountPropertiesInput {
            account_id: "account-1".into(),
            properties: Some(BTreeMap::from([("Plan".into(), "Pro".into())])),
        },
    )?;
    assert!(result.accepted);
    fixture.verify();
    Ok(())
}
