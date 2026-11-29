// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    BatchRemoveSuppressionsInput, BatchRemoveSuppressionsOperation, Client,
    RemovedSuppressionBatch, new_batch_remove_suppressions_step,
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

// dex:group group-id:batch-remove-suppressions group-label:"Batch remove suppressions"
// dex:explanation text:"Return the RemovedSuppressionBatch result."
struct ReturnRemovedSuppressionBatch;

impl Step for ReturnRemovedSuppressionBatch {
    type Input = MutationResult<Option<RemovedSuppressionBatch>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct BatchRemoveSuppressionsFlow {
    action: MutationStep<BatchRemoveSuppressionsInput, BatchRemoveSuppressionsOperation>,
    complete: ReturnRemovedSuppressionBatch,
}

impl BatchRemoveSuppressionsFlow {
    fn new(operation: BatchRemoveSuppressionsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRemovedSuppressionBatch;
        let config = MutationStepConfig::new(
            "BatchRemoveSuppressions",
            StepAnnotations::new(
                "batch-remove-suppressions",
                "Batch remove suppressions",
                "Batch remove suppressions in Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &BatchRemoveSuppressionsInput| input.clone(),
            BTreeMap::from([("removed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            action: new_batch_remove_suppressions_step(config)?,
            complete,
        })
    }
}

impl Flow for BatchRemoveSuppressionsFlow {
    type StartInput = BatchRemoveSuppressionsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendBatchRemoveSuppressions"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.action).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(BatchRemoveSuppressionsFlow::new(
        client.batch_remove_suppressions(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, RemovedSuppressionBatch>(
        "batchRemoveSuppressions",
        |client| BatchRemoveSuppressionsFlow::new(client.batch_remove_suppressions()),
    )
}
