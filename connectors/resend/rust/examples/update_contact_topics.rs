// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, UpdateContactTopicsInput, UpdateContactTopicsOperation, UpdatedContactTopics,
    new_update_contact_topics_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "resend";

// dex:group group-id:update-contact-topics group-label:"Update contact topics"
// dex:explanation text:"Return the UpdatedContactTopics result."
struct ReturnUpdatedContactTopics;

impl Step for ReturnUpdatedContactTopics {
    type Input = MutationResult<Option<UpdatedContactTopics>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateContactTopicsFlow {
    action: MutationStep<UpdateContactTopicsInput, UpdateContactTopicsOperation>,
    complete: ReturnUpdatedContactTopics,
}

impl UpdateContactTopicsFlow {
    fn new(operation: UpdateContactTopicsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnUpdatedContactTopics;
        let config = MutationStepConfig::new(
            "UpdateContactTopics",
            StepAnnotations::new(
                "update-contact-topics",
                "Update contact topics",
                "Update contact topics in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &UpdateContactTopicsInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_contact_topics_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateContactTopicsFlow {
    type StartInput = UpdateContactTopicsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendUpdateContactTopics"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateContactTopicsFlow::new(
        client.update_contact_topics(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, UpdatedContactTopics>("updateContactTopics", |client| {
        UpdateContactTopicsFlow::new(client.update_contact_topics())
    })
}
