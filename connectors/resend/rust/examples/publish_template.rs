// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, PublishTemplateInput, PublishTemplateOperation, TemplateReference,
    new_publish_template_step,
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

// dex:group group-id:publish-template group-label:"Publish template"
// dex:explanation text:"Return the TemplateReference result."
struct ReturnTemplateReference;

impl Step for ReturnTemplateReference {
    type Input = MutationResult<Option<TemplateReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct PublishTemplateFlow {
    action: MutationStep<PublishTemplateInput, PublishTemplateOperation>,
    complete: ReturnTemplateReference,
}

impl PublishTemplateFlow {
    fn new(operation: PublishTemplateOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTemplateReference;
        let config = MutationStepConfig::new(
            "PublishTemplate",
            StepAnnotations::new(
                "publish-template",
                "Publish template",
                "Publish template from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &PublishTemplateInput| input.clone(),
            BTreeMap::from([("published".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_publish_template_step(config)?,
            complete,
        })
    }
}

impl Flow for PublishTemplateFlow {
    type StartInput = PublishTemplateInput;

    fn flow_type(&self) -> &'static str {
        "RustResendPublishTemplate"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(PublishTemplateFlow::new(client.publish_template())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, TemplateReference>("publishTemplate", |client| {
        PublishTemplateFlow::new(client.publish_template())
    })
}
