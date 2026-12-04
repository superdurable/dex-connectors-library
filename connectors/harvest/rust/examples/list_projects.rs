// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_harvest::{
    Client, HarvestQuery, ListProjectsInput, ProjectPage, new_list_projects_step,
};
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
// dex:explanation text:"Return the requested projects page."
struct ReturnHarvestRead;

impl Step for ReturnHarvestRead {
    type Input = QueryResult<Option<ProjectPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListProjectsFlow {
    query: QueryStep<ListProjectsInput, HarvestQuery<ListProjectsInput, ProjectPage>>,
    complete: ReturnHarvestRead,
}

impl ListProjectsFlow {
    fn new(
        operation: HarvestQuery<ListProjectsInput, ProjectPage>,
    ) -> Result<Self, ValidationError> {
        let complete = ReturnHarvestRead;
        let config = QueryStepConfig::new(
            "ListProjects",
            StepAnnotations::new(
                "harvest-read",
                "Harvest records",
                "Read the selected page of projects.",
            ),
            operation,
            ConnectionRef::new("harvest", CONNECTION_NAME),
            |input: &ListProjectsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_projects_step(config)?,
            complete,
        })
    }
}

impl Flow for ListProjectsFlow {
    type StartInput = ListProjectsInput;

    fn flow_type(&self) -> &'static str {
        "RustHarvestListProjects"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListProjectsFlow::new(client.list_projects())?)
}

#[test]
fn retries_and_returns_the_recorded_result() -> Result<(), Box<dyn Error>> {
    support::fixture::verify::<_, ProjectPage>("listProjects", |client| {
        ListProjectsFlow::new(client.list_projects())
    })
}
