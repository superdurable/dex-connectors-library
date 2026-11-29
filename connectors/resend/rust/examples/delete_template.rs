// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DeleteTemplateInput, DeleteTemplateOperation, DeletedTemplate, new_delete_template_step,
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

// dex:group group-id:delete-template group-label:"Delete template"
// dex:explanation text:"Return the DeletedTemplate result."
struct ReturnDeletedTemplate;

impl Step for ReturnDeletedTemplate {
    type Input = MutationResult<Option<DeletedTemplate>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DeleteTemplateFlow {
    deletion: MutationStep<DeleteTemplateInput, DeleteTemplateOperation>,
    complete: ReturnDeletedTemplate,
}

impl DeleteTemplateFlow {
    fn new(operation: DeleteTemplateOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDeletedTemplate;
        let config = MutationStepConfig::new(
            "DeleteTemplate",
            StepAnnotations::new(
                "delete-template",
                "Delete template",
                "Delete template from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &DeleteTemplateInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            deletion: new_delete_template_step(config)?,
            complete,
        })
    }
}

impl Flow for DeleteTemplateFlow {
    type StartInput = DeleteTemplateInput;

    fn flow_type(&self) -> &'static str {
        "RustResendDeleteTemplate"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.deletion).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteTemplateFlow::new(client.delete_template())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, DeletedTemplate>("deleteTemplate", |client| {
        DeleteTemplateFlow::new(client.delete_template())
    })
}
