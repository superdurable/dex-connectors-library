// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_microsoft_azure_devops::{
    Client, QueryWorkItemsInput, QueryWorkItemsOperation, WorkItemIDs, new_query_work_items_step,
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
// dex:explanation text:"Return the queryWorkItems result."
struct ReturnWorkItemIDs;

impl Step for ReturnWorkItemIDs {
    type Input = QueryResult<Option<WorkItemIDs>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct QueryWorkItemsFlow {
    query: QueryStep<QueryWorkItemsInput, QueryWorkItemsOperation>,
    complete: ReturnWorkItemIDs,
}

impl QueryWorkItemsFlow {
    fn new(operation: QueryWorkItemsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnWorkItemIDs;
        let config = QueryStepConfig::new(
            "QueryWorkItems",
            StepAnnotations::new(
                "work-items",
                "Work items",
                "Query work item IDs using WIQL.",
            ),
            operation,
            ConnectionRef::new("azure-devops", CONNECTION_NAME),
            |input: &QueryWorkItemsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_query_work_items_step(config)?,
            complete,
        })
    }
}

impl Flow for QueryWorkItemsFlow {
    type StartInput = QueryWorkItemsInput;

    fn flow_type(&self) -> &'static str {
        "RustAzureDevOpsQueryWorkItems"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(QueryWorkItemsFlow::new(client.query_work_items())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("queryWorkItems")?;
    let client = fixture.client()?;
    let result: WorkItemIDs = support::read_once(
        || QueryWorkItemsFlow::new(client.query_work_items()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
