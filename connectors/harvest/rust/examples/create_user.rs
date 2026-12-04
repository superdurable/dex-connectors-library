// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_harvest::{
    Client, CreateUserInput, HarvestCreation, UserRecord, new_create_user_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "harvest";

// dex:group group-id:harvest-create group-label:"Harvest create"
// dex:explanation text:"Return the created Harvest record."
struct ReturnCreatedRecord;

impl Step for ReturnCreatedRecord {
    type Input = MutationResult<Option<UserRecord>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateUserFlow {
    create: MutationStep<CreateUserInput, HarvestCreation<CreateUserInput, UserRecord>>,
    complete: ReturnCreatedRecord,
}

impl CreateUserFlow {
    fn new(
        operation: HarvestCreation<CreateUserInput, UserRecord>,
    ) -> Result<Self, ValidationError> {
        let complete = ReturnCreatedRecord;
        let config = MutationStepConfig::new(
            "CreateUser",
            StepAnnotations::new("harvest-create", "Harvest create", "Create a Harvest user."),
            operation,
            ConnectionRef::new("harvest", CONNECTION_NAME),
            |input: &CreateUserInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            create: new_create_user_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateUserFlow {
    type StartInput = CreateUserInput;

    fn flow_type(&self) -> &'static str {
        "RustHarvestCreateUser"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.create).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateUserFlow::new(client.create_user())?)
}

#[test]
fn retries_and_returns_the_recorded_result() -> Result<(), Box<dyn Error>> {
    support::fixture::verify::<_, UserRecord>("createUser", |client| {
        CreateUserFlow::new(client.create_user())
    })
}
