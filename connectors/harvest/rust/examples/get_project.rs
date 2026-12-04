// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_harvest::{Client, GetProjectInput, HarvestQuery, Project, new_get_project_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "harvest";

// dex:group group-id:harvest-read group-label:"Harvest records"
// dex:explanation text:"Return the selected project."
struct ReturnHarvestRead;

impl Step for ReturnHarvestRead {
    type Input = QueryResult<Option<Project>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetProjectFlow {
    query: QueryStep<GetProjectInput, HarvestQuery<GetProjectInput, Project>>,
    complete: ReturnHarvestRead,
}

impl GetProjectFlow {
    fn new(operation: HarvestQuery<GetProjectInput, Project>) -> Result<Self, ValidationError> {
        let complete = ReturnHarvestRead;
        let config = QueryStepConfig::new(
            "GetProject",
            StepAnnotations::new(
                "harvest-read",
                "Harvest records",
                "Read the selected record from projects.",
            ),
            operation,
            ConnectionRef::new("harvest", CONNECTION_NAME),
            |input: &GetProjectInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_project_step(config)?,
            complete,
        })
    }
}

impl Flow for GetProjectFlow {
    type StartInput = GetProjectInput;

    fn flow_type(&self) -> &'static str {
        "RustHarvestGetProject"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetProjectFlow::new(client.get_project())?)
}

#[test]
fn retries_and_returns_the_recorded_result() -> Result<(), Box<dyn Error>> {
    support::fixture::verify::<_, Project>("getProject", |client| {
        GetProjectFlow::new(client.get_project())
    })
}
