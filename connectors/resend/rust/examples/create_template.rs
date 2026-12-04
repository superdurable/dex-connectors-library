// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, CreateTemplateInput, CreateTemplateOperation, TemplateReference,
    new_create_template_step,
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

// dex:group group-id:create-template group-label:"Create template"
// dex:explanation text:"Return the TemplateReference result."
struct ReturnTemplateReference;

impl Step for ReturnTemplateReference {
    type Input = MutationResult<Option<TemplateReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateTemplateFlow {
    action: MutationStep<CreateTemplateInput, CreateTemplateOperation>,
    complete: ReturnTemplateReference,
}

impl CreateTemplateFlow {
    fn new(operation: CreateTemplateOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTemplateReference;
        let config = MutationStepConfig::new(
            "CreateTemplate",
            StepAnnotations::new(
                "create-template",
                "Create template",
                "Create template in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &CreateTemplateInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_create_template_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateTemplateFlow {
    type StartInput = CreateTemplateInput;

    fn flow_type(&self) -> &'static str {
        "RustResendCreateTemplate"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateTemplateFlow::new(client.create_template())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, TemplateReference>("createTemplate", |client| {
        CreateTemplateFlow::new(client.create_template())
    })
}
