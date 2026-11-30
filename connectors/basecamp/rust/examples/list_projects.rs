// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    ListProjectsInput, ListProjectsOperation, ProjectsPage, ResourceQueries, new_list_projects_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error};

const CONNECTION_NAME: &str = "basecamp";

// dex:group group-id:basecamp-resources group-label:"Basecamp resources"
// dex:explanation text:"Return the selected Basecamp resources to the caller."
struct ReturnProjectsPage;

impl Step for ReturnProjectsPage {
    type Input = QueryResult<Option<ProjectsPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListProjectsFlow {
    query: QueryStep<ListProjectsInput, ListProjectsOperation>,
    complete: ReturnProjectsPage,
}

impl ListProjectsFlow {
    fn new(operation: ListProjectsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnProjectsPage;
        let config = QueryStepConfig::new(
            "ListProjects",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "List the active projects in the selected account.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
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
        "RustBasecampListProjects"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = ResourceQueries::from_project(&project, CONNECTION_NAME)?;
    support::serve(ListProjectsFlow::new(queries.list_projects())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("listProjects-success")?;
    let queries = provider.client()?;
    let result: ProjectsPage = support::read_once(
        || ListProjectsFlow::new(queries.list_projects()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
