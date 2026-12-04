// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_mixpanel::{
    Client, EventImportResult, TrackEventInput, TrackEventOperation, new_track_event_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "mixpanel";

#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct Request {
    /// Event is the Mixpanel event name.
    #[serde(rename = "event")]
    event: String,
    /// DistinctID identifies the associated user and must remain stable across retries.
    #[serde(rename = "distinctID")]
    distinct_id: String,
    /// Time is the event's Unix timestamp in seconds and must remain stable across retries.
    #[serde(rename = "time")]
    time: i64,
    /// Properties contains optional non-secret string properties.
    #[serde(
        rename = "properties",
        default,
        skip_serializing_if = "std::collections::BTreeMap::is_empty"
    )]
    properties: std::collections::BTreeMap<String, String>,
}

// dex:group group-id:mixpanel group-label:"Mixpanel"
// dex:explanation text:"Complete the Flow with the selected Mixpanel result."
struct CompleteTrackEvent;

impl Step for CompleteTrackEvent {
    type Input = MutationResult<Option<EventImportResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:mixpanel group-label:"Mixpanel"
// dex:explanation text:"Import a deduplicated event."
struct PrepareRequest {
    query: Arc<MutationStep<TrackEventInput, TrackEventOperation>>,
}
impl Step for PrepareRequest {
    type Input = Request;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            MutationStep<TrackEventInput, TrackEventOperation>,
        >(
            &self.query,
            TrackEventInput {
                event: request.event,
                distinct_id: request.distinct_id,
                time: request.time,
                properties: request.properties,
            },
        ))
    }
}

struct TrackEventFlow {
    start: PrepareRequest,
    query: Arc<MutationStep<TrackEventInput, TrackEventOperation>>,
    complete: CompleteTrackEvent,
}

impl TrackEventFlow {
    fn new(operation: TrackEventOperation) -> Result<Self, ValidationError> {
        let complete = CompleteTrackEvent;
        let config = MutationStepConfig::new(
            "TrackEvent",
            StepAnnotations::new("mixpanel", "TrackEvent", "Import a deduplicated event."),
            operation,
            ConnectionRef::new("mixpanel", CONNECTION_NAME),
            |input: &TrackEventInput| input.clone(),
            BTreeMap::from([("imported".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_track_event_step(config)?);
        Ok(Self {
            start: PrepareRequest {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for TrackEventFlow {
    type StartInput = Request;

    fn flow_type(&self) -> &'static str {
        "RustMixpanelTrackEvent"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<TrackEventInput, TrackEventOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(TrackEventFlow::new(client.track_event())?)
}

#[test]
fn retries_and_returns_track_event() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new("trackEvent")?);
    let client = provider.client()?;
    let result: EventImportResult = support::read_once(
        || TrackEventFlow::new(client.track_event()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
