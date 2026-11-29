// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_apifox::{
    Client, GetProjectAPISummaryInput, GetProjectAPISummaryOperation, GetProjectAPISummaryOutput,
    new_get_project_api_summary_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "apifox";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ProjectSummaryRequest {
    #[serde(rename = "projectID")]
    project_id: String,
}

// dex:group group-id:get-project-api-summary group-label:"GetProjectAPISummary"
// dex:explanation text:"Complete the Flow with the selected Apifox result."
struct CompleteGetProjectAPISummary;

impl Step for CompleteGetProjectAPISummary {
    type Input = QueryResult<Option<GetProjectAPISummaryOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:apifox group-label:"Apifox"
// dex:explanation text:"Map the caller's selection to the Apifox query."
struct PrepareGetProjectAPISummary {
    query: Arc<QueryStep<GetProjectAPISummaryInput, GetProjectAPISummaryOperation>>,
}
impl Step for PrepareGetProjectAPISummary {
    type Input = ProjectSummaryRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetProjectAPISummaryInput {
            project_id: request.project_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetProjectAPISummaryInput, GetProjectAPISummaryOperation>,
        >(&self.query, filters))
    }
}

struct GetProjectAPISummaryFlow {
    start: PrepareGetProjectAPISummary,
    query: Arc<QueryStep<GetProjectAPISummaryInput, GetProjectAPISummaryOperation>>,
    complete: CompleteGetProjectAPISummary,
}

impl GetProjectAPISummaryFlow {
    fn new(operation: GetProjectAPISummaryOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetProjectAPISummary;
        let config = QueryStepConfig::new(
            "GetProjectAPISummary",
            StepAnnotations::new(
                "get-project-api-summary",
                "GetProjectAPISummary",
                "Summarize a project’s exported OpenAPI definition.",
            ),
            operation,
            ConnectionRef::new("apifox", CONNECTION_NAME),
            |input: &GetProjectAPISummaryInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_project_api_summary_step(config)?);
        Ok(Self {
            start: PrepareGetProjectAPISummary {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetProjectAPISummaryFlow {
    type StartInput = ProjectSummaryRequest;

    fn flow_type(&self) -> &'static str {
        "RustApifoxGetProjectAPISummary"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetProjectAPISummaryInput, GetProjectAPISummaryOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetProjectAPISummaryFlow::new(
        client.get_project_api_summary(),
    )?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getProjectAPISummary")?;
    let client = fixture.client()?;
    let result: GetProjectAPISummaryOutput = support::read_once(
        || GetProjectAPISummaryFlow::new(client.get_project_api_summary()),
        ProjectSummaryRequest {
            project_id: "123".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
