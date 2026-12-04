// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    BatchAddSuppressionsInput, BatchAddSuppressionsOperation, Client, SuppressionBatch,
    new_batch_add_suppressions_step,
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

// dex:group group-id:batch-add-suppressions group-label:"Batch add suppressions"
// dex:explanation text:"Return the SuppressionBatch result."
struct ReturnSuppressionBatch;

impl Step for ReturnSuppressionBatch {
    type Input = MutationResult<Option<SuppressionBatch>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct BatchAddSuppressionsFlow {
    action: MutationStep<BatchAddSuppressionsInput, BatchAddSuppressionsOperation>,
    complete: ReturnSuppressionBatch,
}

impl BatchAddSuppressionsFlow {
    fn new(operation: BatchAddSuppressionsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSuppressionBatch;
        let config = MutationStepConfig::new(
            "BatchAddSuppressions",
            StepAnnotations::new(
                "batch-add-suppressions",
                "Batch add suppressions",
                "Batch add suppressions in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &BatchAddSuppressionsInput| input.clone(),
            BTreeMap::from([("added".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_batch_add_suppressions_step(config)?,
            complete,
        })
    }
}

impl Flow for BatchAddSuppressionsFlow {
    type StartInput = BatchAddSuppressionsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendBatchAddSuppressions"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(BatchAddSuppressionsFlow::new(
        client.batch_add_suppressions(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, SuppressionBatch>("batchAddSuppressions", |client| {
        BatchAddSuppressionsFlow::new(client.batch_add_suppressions())
    })
}
