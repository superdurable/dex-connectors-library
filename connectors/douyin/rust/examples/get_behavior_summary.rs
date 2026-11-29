// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_douyin::{
    Client, GetBehaviorSummaryInput, GetBehaviorSummaryOperation, GetBehaviorSummaryOutput,
    new_get_behavior_summary_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "douyin";

// dex:group group-id:douyin group-label:"Douyin"
// dex:explanation text:"Return the getBehaviorSummary result."
struct ReturnGetBehaviorSummaryOutput;

impl Step for ReturnGetBehaviorSummaryOutput {
    type Input = QueryResult<Option<GetBehaviorSummaryOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetBehaviorSummaryFlow {
    query: QueryStep<GetBehaviorSummaryInput, GetBehaviorSummaryOperation>,
    complete: ReturnGetBehaviorSummaryOutput,
}

impl GetBehaviorSummaryFlow {
    fn new(operation: GetBehaviorSummaryOperation) -> Result<Self, ValidationError> {
        let complete = ReturnGetBehaviorSummaryOutput;
        let config = QueryStepConfig::new(
            "GetBehaviorSummary",
            StepAnnotations::new(
                "douyin",
                "Douyin",
                "Read aggregate mini app activity for one completed reporting day.",
            ),
            operation,
            ConnectionRef::new("douyin", CONNECTION_NAME),
            |input: &GetBehaviorSummaryInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_behavior_summary_step(config)?,
            complete,
        })
    }
}

impl Flow for GetBehaviorSummaryFlow {
    type StartInput = GetBehaviorSummaryInput;

    fn flow_type(&self) -> &'static str {
        "RustDouyinGetBehaviorSummary"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetBehaviorSummaryFlow::new(client.get_behavior_summary())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getBehaviorSummary")?;
    let client = fixture.client()?;
    let result: GetBehaviorSummaryOutput = support::read_once(
        || GetBehaviorSummaryFlow::new(client.get_behavior_summary()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
