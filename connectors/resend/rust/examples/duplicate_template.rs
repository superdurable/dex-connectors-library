// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, DuplicateTemplateInput, DuplicateTemplateOperation, TemplateReference,
    new_duplicate_template_step,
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

// dex:group group-id:duplicate-template group-label:"Duplicate template"
// dex:explanation text:"Return the TemplateReference result."
struct ReturnTemplateReference;

impl Step for ReturnTemplateReference {
    type Input = MutationResult<Option<TemplateReference>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DuplicateTemplateFlow {
    action: MutationStep<DuplicateTemplateInput, DuplicateTemplateOperation>,
    complete: ReturnTemplateReference,
}

impl DuplicateTemplateFlow {
    fn new(operation: DuplicateTemplateOperation) -> Result<Self, ValidationError> {
        Self::with_send_cap(operation, None)
    }

    fn with_send_cap(
        operation: DuplicateTemplateOperation,
        cap: Option<u32>,
    ) -> Result<Self, ValidationError> {
        let complete = ReturnTemplateReference;
        let mut config = MutationStepConfig::new(
            "DuplicateTemplate",
            StepAnnotations::new(
                "duplicate-template",
                "Duplicate template",
                "Duplicate template in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &DuplicateTemplateInput| input.clone(),
            BTreeMap::from([("duplicated".to_owned(), BranchTarget::to(&complete))]),
        );
        config.max_sends_override = cap;
        Ok(Self {
            action: new_duplicate_template_step(config)?,
            complete,
        })
    }
}

impl Flow for DuplicateTemplateFlow {
    type StartInput = DuplicateTemplateInput;

    fn flow_type(&self) -> &'static str {
        "RustResendDuplicateTemplate"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DuplicateTemplateFlow::new(client.duplicate_template())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, TemplateReference>("duplicateTemplate", |client| {
        DuplicateTemplateFlow::new(client.duplicate_template())
    })?;
    support::fixture::read_capped_fixture::<_, TemplateReference>("duplicateTemplate", |client| {
        DuplicateTemplateFlow::with_send_cap(client.duplicate_template(), Some(2))
    })
}
