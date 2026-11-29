// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_heap::{
    Client, EventTracked, TrackEventInput, TrackEventOperation, new_track_event_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "heap";

// dex:group group-id:track-event group-label:"TrackEvent"
// dex:explanation text:"Complete the Flow with the selected Heap result."
struct CompleteTrackEvent;

impl Step for CompleteTrackEvent {
    type Input = MutationResult<Option<EventTracked>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct TrackEventFlow {
    event: MutationStep<TrackEventInput, TrackEventOperation>,
    complete: CompleteTrackEvent,
}

impl TrackEventFlow {
    fn new(operation: TrackEventOperation) -> Result<Self, ValidationError> {
        let complete = CompleteTrackEvent;
        let config = MutationStepConfig::new(
            "TrackEvent",
            StepAnnotations::new(
                "track-event",
                "TrackEvent",
                "Submit a trackEvent write in the Heap environment.",
            ),
            operation,
            ConnectionRef::new("heap", CONNECTION_NAME),
            |input: &TrackEventInput| input.clone(),
            BTreeMap::from([("tracked".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            event: new_track_event_step(config)?,
            complete,
        })
    }
}

impl Flow for TrackEventFlow {
    type StartInput = TrackEventInput;

    fn flow_type(&self) -> &'static str {
        "RustHeapTrackEvent"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.event).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(TrackEventFlow::new(client.track_event())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::HeapApi::start("TrackEvent")?;
    let client = fixture.client()?;
    for _ in 0..2 {
        let result: EventTracked = support::read_once(
            || TrackEventFlow::new(client.track_event()),
            TrackEventInput {
                identity: "member-1".into(),
                event: "Upgraded".into(),
                ..Default::default()
            },
        )?;
        assert!(result.accepted);
    }
    fixture.verify();
    Ok(())
}
