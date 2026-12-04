// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, GetMeetingInput, GetMeetingOperation, MeetingActivity, new_get_meeting_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "close";

/// Start input for the Close query.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetMeetingRequest {
    meeting_id: String,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteGetMeeting;

impl Step for CompleteGetMeeting {
    type Input = QueryResult<Option<MeetingActivity>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read the selected meeting from Close."
struct PrepareGetMeeting {
    query: Arc<QueryStep<GetMeetingInput, GetMeetingOperation>>,
}
impl Step for PrepareGetMeeting {
    type Input = GetMeetingRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let query_input = GetMeetingInput {
            meeting_id: input.meeting_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetMeetingInput, GetMeetingOperation>,
        >(&self.query, query_input))
    }
}

struct GetMeetingFlow {
    start: PrepareGetMeeting,
    query: Arc<QueryStep<GetMeetingInput, GetMeetingOperation>>,
    complete: CompleteGetMeeting,
}

impl GetMeetingFlow {
    fn new(operation: GetMeetingOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetMeeting;
        let config = QueryStepConfig::new(
            "GetMeeting",
            StepAnnotations::new(
                "close",
                "GetMeeting",
                "Read the selected meeting from Close.",
            ),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &GetMeetingInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_meeting_step(config)?);
        Ok(Self {
            start: PrepareGetMeeting {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetMeetingFlow {
    type StartInput = GetMeetingRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseGetMeeting"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetMeetingInput, GetMeetingOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetMeetingFlow::new(client.get_meeting())?)
}

#[test]
fn retries_and_returns_get_meeting() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("getMeeting")?;
    let client = provider.client()?;
    let result: MeetingActivity = support::read_once(
        || GetMeetingFlow::new(client.get_meeting()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
