// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, DeleteSMSInput, DeleteSMSOperation, DeletedSMS, new_delete_sms_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "close";

/// Start input for the Close deletion.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct DeleteSMSRequest {
    sms_id: String,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteDeleteSMS;

impl Step for CompleteDeleteSMS {
    type Input = MutationResult<Option<DeletedSMS>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Delete the selected Close SMS."
struct PrepareDeleteSMS {
    deletion: Arc<MutationStep<DeleteSMSInput, DeleteSMSOperation>>,
}
impl Step for PrepareDeleteSMS {
    type Input = DeleteSMSRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let deletion_input = DeleteSMSInput {
            sms_id: input.sms_id,
        };
        Ok(StepDecision::go_to::<
            MutationStep<DeleteSMSInput, DeleteSMSOperation>,
        >(&self.deletion, deletion_input))
    }
}

struct DeleteSMSFlow {
    start: PrepareDeleteSMS,
    deletion: Arc<MutationStep<DeleteSMSInput, DeleteSMSOperation>>,
    complete: CompleteDeleteSMS,
}

impl DeleteSMSFlow {
    fn new(operation: DeleteSMSOperation) -> Result<Self, ValidationError> {
        let complete = CompleteDeleteSMS;
        let config = MutationStepConfig::new(
            "DeleteSMS",
            StepAnnotations::new("close", "DeleteSMS", "Delete the selected Close SMS."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &DeleteSMSInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        let deletion = Arc::new(new_delete_sms_step(config)?);
        Ok(Self {
            start: PrepareDeleteSMS {
                deletion: deletion.clone(),
            },
            deletion,
            complete,
        })
    }
}

impl Flow for DeleteSMSFlow {
    type StartInput = DeleteSMSRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseDeleteSMS"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<DeleteSMSInput, DeleteSMSOperation>>(&self.deletion)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteSMSFlow::new(client.delete_sms())?)
}

#[test]
fn retries_and_returns_delete_sms() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("deleteSMS")?;
    let client = provider.client()?;
    let result: DeletedSMS = support::read_once(
        || DeleteSMSFlow::new(client.delete_sms()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
