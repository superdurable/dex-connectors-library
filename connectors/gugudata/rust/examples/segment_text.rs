// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_gugudata::{
    Client, SegmentTextInput, SegmentTextOperation, SegmentTextOutput, new_segment_text_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "gugudata";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct TextSegmentationRequest {
    text: String,
}

// dex:group group-id:segment-text group-label:"SegmentText"
// dex:explanation text:"Complete the Flow with the selected GuGuData result."
struct CompleteSegmentText;

impl Step for CompleteSegmentText {
    type Input = QueryResult<Option<SegmentTextOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:gugudata group-label:"GuGuData"
// dex:explanation text:"Map the caller's selection to the GuGuData query."
struct PrepareSegmentText {
    query: Arc<QueryStep<SegmentTextInput, SegmentTextOperation>>,
}
impl Step for PrepareSegmentText {
    type Input = TextSegmentationRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = SegmentTextInput { text: request.text };
        Ok(StepDecision::go_to::<
            QueryStep<SegmentTextInput, SegmentTextOperation>,
        >(&self.query, filters))
    }
}

struct SegmentTextFlow {
    start: PrepareSegmentText,
    query: Arc<QueryStep<SegmentTextInput, SegmentTextOperation>>,
    complete: CompleteSegmentText,
}

impl SegmentTextFlow {
    fn new(operation: SegmentTextOperation) -> Result<Self, ValidationError> {
        let complete = CompleteSegmentText;
        let config = QueryStepConfig::new(
            "SegmentText",
            StepAnnotations::new(
                "segment-text",
                "SegmentText",
                "Segment Chinese text into comma-separated words.",
            ),
            operation,
            ConnectionRef::new("gugudata", CONNECTION_NAME),
            |input: &SegmentTextInput| input.clone(),
            BTreeMap::from([("segmented".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_segment_text_step(config)?);
        Ok(Self {
            start: PrepareSegmentText {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for SegmentTextFlow {
    type StartInput = TextSegmentationRequest;

    fn flow_type(&self) -> &'static str {
        "RustGuGuDataSegmentText"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<SegmentTextInput, SegmentTextOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SegmentTextFlow::new(client.segment_text())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("segmentText")?;
    let client = fixture.client()?;
    let result: SegmentTextOutput = support::read_once(
        || SegmentTextFlow::new(client.segment_text()),
        TextSegmentationRequest {
            text: "计算机科学".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
