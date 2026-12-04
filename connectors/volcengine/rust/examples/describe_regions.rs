// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_volcengine::{
    Client, DescribeRegionsInput, DescribeRegionsOperation, DescribeRegionsOutput,
    new_describe_regions_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "volcengine";

/// Selection entered when starting the region query.
#[derive(serde::Serialize, serde::Deserialize, Default)]
#[serde(default, rename_all = "camelCase")]
struct RegionSelection {
    max_results: i64,
    next_token: String,
}

// dex:group group-id:ecs-regions group-label:"DescribeRegions"
// dex:explanation text:"Complete the Flow with the selected Volcengine result."
struct CompleteDescribeRegions;

impl Step for CompleteDescribeRegions {
    type Input = QueryResult<Option<DescribeRegionsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:volcengine group-label:"Volcengine"
// dex:explanation text:"Map the caller's selection to the Volcengine query."
struct PrepareDescribeRegions {
    query: Arc<QueryStep<DescribeRegionsInput, DescribeRegionsOperation>>,
}
impl Step for PrepareDescribeRegions {
    type Input = RegionSelection;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<DescribeRegionsInput, DescribeRegionsOperation>,
        >(
            &self.query,
            DescribeRegionsInput {
                max_results: request.max_results,
                next_token: request.next_token,
            },
        ))
    }
}

struct DescribeRegionsFlow {
    start: PrepareDescribeRegions,
    query: Arc<QueryStep<DescribeRegionsInput, DescribeRegionsOperation>>,
    complete: CompleteDescribeRegions,
}

impl DescribeRegionsFlow {
    fn new(operation: DescribeRegionsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteDescribeRegions;
        let config = QueryStepConfig::new(
            "DescribeRegions",
            StepAnnotations::new(
                "ecs-regions",
                "DescribeRegions",
                "List the ECS regions returned by Volcengine.",
            ),
            operation,
            ConnectionRef::new("volcengine", CONNECTION_NAME),
            |input: &DescribeRegionsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_describe_regions_step(config)?);
        Ok(Self {
            start: PrepareDescribeRegions {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for DescribeRegionsFlow {
    type StartInput = RegionSelection;

    fn flow_type(&self) -> &'static str {
        "RustVolcengineDescribeRegions"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<DescribeRegionsInput, DescribeRegionsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DescribeRegionsFlow::new(client.describe_regions())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("describeRegions")?;
    let client = fixture.client()?;
    let result: DescribeRegionsOutput = support::read_once(
        || DescribeRegionsFlow::new(client.describe_regions()),
        RegionSelection {
            max_results: 20,
            next_token: "next-page=".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
