// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, TemplateReference, UpdateTemplateInput, UpdateTemplateOperation,
    new_update_template_step,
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

// dex:group group-id:update-template group-label:"Update template"
// dex:explanation text:"Return the TemplateReference result."
struct ReturnTemplateReference;

impl Step for ReturnTemplateReference {
    type Input = MutationResult<Option<TemplateReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateTemplateFlow {
    action: MutationStep<UpdateTemplateInput, UpdateTemplateOperation>,
    complete: ReturnTemplateReference,
}

impl UpdateTemplateFlow {
    fn new(operation: UpdateTemplateOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTemplateReference;
        let config = MutationStepConfig::new(
            "UpdateTemplate",
            StepAnnotations::new(
                "update-template",
                "Update template",
                "Update template in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &UpdateTemplateInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_update_template_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateTemplateFlow {
    type StartInput = UpdateTemplateInput;

    fn flow_type(&self) -> &'static str {
        "RustResendUpdateTemplate"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateTemplateFlow::new(client.update_template())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, TemplateReference>("updateTemplate", |client| {
        UpdateTemplateFlow::new(client.update_template())
    })
}
