// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_huaweicloud::{
    Client, ListAccessibleProjectsInput, ListAccessibleProjectsOperation,
    ListAccessibleProjectsOutput, new_list_accessible_projects_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "huaweicloud";

/// Start input for the connected IAM user’s project list.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ProjectListRequest {}

// dex:group group-id:huaweicloud group-label:"HuaweiCloud"
// dex:explanation text:"Complete the Flow with the selected HuaweiCloud result."
struct CompleteListAccessibleProjects;

impl Step for CompleteListAccessibleProjects {
    type Input = QueryResult<Option<ListAccessibleProjectsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:huaweicloud group-label:"HuaweiCloud"
// dex:explanation text:"Request projects accessible to the connected IAM user."
struct PrepareListAccessibleProjects {
    query: Arc<QueryStep<ListAccessibleProjectsInput, ListAccessibleProjectsOperation>>,
}
impl Step for PrepareListAccessibleProjects {
    type Input = ProjectListRequest;
    fn execute(&self, _: &mut Context, _: Self::Input) -> HandlerResult<StepDecision> {
        let filters = ListAccessibleProjectsInput {};
        Ok(StepDecision::go_to::<
            QueryStep<ListAccessibleProjectsInput, ListAccessibleProjectsOperation>,
        >(&self.query, filters))
    }
}

struct ListAccessibleProjectsFlow {
    start: PrepareListAccessibleProjects,
    query: Arc<QueryStep<ListAccessibleProjectsInput, ListAccessibleProjectsOperation>>,
    complete: CompleteListAccessibleProjects,
}

impl ListAccessibleProjectsFlow {
    fn new(operation: ListAccessibleProjectsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListAccessibleProjects;
        let config = QueryStepConfig::new(
            "ListAccessibleProjects",
            StepAnnotations::new(
                "huaweicloud",
                "ListAccessibleProjects",
                "Read the accessible IAM projects.",
            ),
            operation,
            ConnectionRef::new("huaweicloud", CONNECTION_NAME),
            |input: &ListAccessibleProjectsInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_accessible_projects_step(config)?);
        Ok(Self {
            start: PrepareListAccessibleProjects {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListAccessibleProjectsFlow {
    type StartInput = ProjectListRequest;

    fn flow_type(&self) -> &'static str {
        "RustHuaweiCloudListAccessibleProjects"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListAccessibleProjectsInput, ListAccessibleProjectsOperation>>(
                &self.query,
            )
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListAccessibleProjectsFlow::new(
        client.list_accessible_projects(),
    )?)
}

#[test]
fn retries_and_returns_list_accessible_projects() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: ListAccessibleProjectsOutput = support::read_once(
        || ListAccessibleProjectsFlow::new(client.list_accessible_projects()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 4);
    Ok(())
}
