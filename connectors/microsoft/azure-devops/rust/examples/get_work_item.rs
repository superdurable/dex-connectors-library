// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_microsoft_azure_devops::{
    Client, GetWorkItemInput, GetWorkItemOperation, WorkItemMetadata, new_get_work_item_step,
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
// dex:explanation text:"Return the getWorkItem result."
struct ReturnWorkItem;

impl Step for ReturnWorkItem {
    type Input = QueryResult<Option<WorkItemMetadata>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetWorkItemFlow {
    query: QueryStep<GetWorkItemInput, GetWorkItemOperation>,
    complete: ReturnWorkItem,
}

impl GetWorkItemFlow {
    fn new(operation: GetWorkItemOperation) -> Result<Self, ValidationError> {
        let complete = ReturnWorkItem;
        let config = QueryStepConfig::new(
            "GetWorkItem",
            StepAnnotations::new(
                "work-items",
                "Work items",
                "Read one Azure DevOps work item.",
            ),
            operation,
            ConnectionRef::new("azure-devops", CONNECTION_NAME),
            |input: &GetWorkItemInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_work_item_step(config)?,
            complete,
        })
    }
}

impl Flow for GetWorkItemFlow {
    type StartInput = GetWorkItemInput;

    fn flow_type(&self) -> &'static str {
        "RustAzureDevOpsGetWorkItem"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetWorkItemFlow::new(client.get_work_item())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getWorkItem")?;
    let client = fixture.client()?;
    let result: WorkItemMetadata = support::read_once(
        || GetWorkItemFlow::new(client.get_work_item()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
