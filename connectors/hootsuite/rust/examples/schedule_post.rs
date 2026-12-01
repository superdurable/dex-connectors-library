// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_hootsuite::{
    Client, SchedulePostInput, SchedulePostOperation, ScheduledPostReceipt, new_schedule_post_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "hootsuite";

#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct SchedulePostRequest {
    text: String,
    social_profile_id: String,
    scheduled_send_time: String,
}

// dex:group group-id:hootsuite group-label:"Hootsuite"
// dex:explanation text:"Complete the Flow with the selected Hootsuite result."
struct CompleteSchedulePost;

impl Step for CompleteSchedulePost {
    type Input = MutationResult<Option<ScheduledPostReceipt>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:hootsuite group-label:"Hootsuite"
// dex:explanation text:"Schedule one message on a Hootsuite profile."
struct PrepareSchedulePost {
    mutation: Arc<MutationStep<SchedulePostInput, SchedulePostOperation>>,
}
impl Step for PrepareSchedulePost {
    type Input = SchedulePostRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            MutationStep<SchedulePostInput, SchedulePostOperation>,
        >(
            &self.mutation,
            SchedulePostInput {
                text: input.text,
                social_profile_id: input.social_profile_id,
                scheduled_send_time: input.scheduled_send_time,
            },
        ))
    }
}

struct SchedulePostFlow {
    start: PrepareSchedulePost,
    mutation: Arc<MutationStep<SchedulePostInput, SchedulePostOperation>>,
    complete: CompleteSchedulePost,
}

impl SchedulePostFlow {
    fn new(operation: SchedulePostOperation) -> Result<Self, ValidationError> {
        let complete = CompleteSchedulePost;
        let config = MutationStepConfig::new(
            "SchedulePost",
            StepAnnotations::new(
                "hootsuite",
                "SchedulePost",
                "Schedule one message on a Hootsuite profile.",
            ),
            operation,
            ConnectionRef::new("hootsuite", CONNECTION_NAME),
            |input: &SchedulePostInput| input.clone(),
            BTreeMap::from([("scheduled".to_owned(), BranchTarget::to(&complete))]),
        );
        let mutation = Arc::new(new_schedule_post_step(config)?);
        Ok(Self {
            start: PrepareSchedulePost {
                mutation: mutation.clone(),
            },
            mutation,
            complete,
        })
    }
}

impl Flow for SchedulePostFlow {
    type StartInput = SchedulePostRequest;

    fn flow_type(&self) -> &'static str {
        "RustHootsuiteSchedulePost"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<SchedulePostInput, SchedulePostOperation>>(&self.mutation)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SchedulePostFlow::new(client.schedule_post())?)
}

#[test]
fn retries_and_returns_schedule_post() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("schedulePost")?;
    let client = provider.client()?;
    let result: ScheduledPostReceipt = support::read_once(
        || SchedulePostFlow::new(client.schedule_post()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
