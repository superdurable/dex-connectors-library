// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, DeleteMeetingInput, DeleteMeetingOperation, DeletedMeeting, new_delete_meeting_step,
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
struct DeleteMeetingRequest {
    meeting_id: String,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteDeleteMeeting;

impl Step for CompleteDeleteMeeting {
    type Input = MutationResult<Option<DeletedMeeting>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Delete the selected Close meeting."
struct PrepareDeleteMeeting {
    deletion: Arc<MutationStep<DeleteMeetingInput, DeleteMeetingOperation>>,
}
impl Step for PrepareDeleteMeeting {
    type Input = DeleteMeetingRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let deletion_input = DeleteMeetingInput {
            meeting_id: input.meeting_id,
        };
        Ok(StepDecision::go_to::<
            MutationStep<DeleteMeetingInput, DeleteMeetingOperation>,
        >(&self.deletion, deletion_input))
    }
}

struct DeleteMeetingFlow {
    start: PrepareDeleteMeeting,
    deletion: Arc<MutationStep<DeleteMeetingInput, DeleteMeetingOperation>>,
    complete: CompleteDeleteMeeting,
}

impl DeleteMeetingFlow {
    fn new(operation: DeleteMeetingOperation) -> Result<Self, ValidationError> {
        let complete = CompleteDeleteMeeting;
        let config = MutationStepConfig::new(
            "DeleteMeeting",
            StepAnnotations::new(
                "close",
                "DeleteMeeting",
                "Delete the selected Close meeting.",
            ),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &DeleteMeetingInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        let deletion = Arc::new(new_delete_meeting_step(config)?);
        Ok(Self {
            start: PrepareDeleteMeeting {
                deletion: deletion.clone(),
            },
            deletion,
            complete,
        })
    }
}

impl Flow for DeleteMeetingFlow {
    type StartInput = DeleteMeetingRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseDeleteMeeting"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<DeleteMeetingInput, DeleteMeetingOperation>>(&self.deletion)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteMeetingFlow::new(client.delete_meeting())?)
}

#[test]
fn retries_and_returns_delete_meeting() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("deleteMeeting")?;
    let client = provider.client()?;
    let result: DeletedMeeting = support::read_once(
        || DeleteMeetingFlow::new(client.delete_meeting()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
