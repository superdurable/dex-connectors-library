// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_microsoft_azure_devops::{
    Client, ListProjectsInput, ListProjectsOperation, Projects, new_list_projects_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "azure-devops";

// dex:group group-id:work-items group-label:"Work items"
// dex:explanation text:"Return the listProjects result."
struct ReturnProjects;

impl Step for ReturnProjects {
    type Input = QueryResult<Option<Projects>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListProjectsFlow {
    query: QueryStep<ListProjectsInput, ListProjectsOperation>,
    complete: ReturnProjects,
}

impl ListProjectsFlow {
    fn new(operation: ListProjectsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnProjects;
        let config = QueryStepConfig::new(
            "ListProjects",
            StepAnnotations::new(
                "work-items",
                "Work items",
                "List a page of Azure DevOps projects.",
            ),
            operation,
            ConnectionRef::new("azure-devops", CONNECTION_NAME),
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
        "RustAzureDevOpsListProjects"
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
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listProjects")?;
    let client = fixture.client()?;
    let result: Projects = support::read_once(
        || ListProjectsFlow::new(client.list_projects()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
