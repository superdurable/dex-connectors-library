// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_mixpanel::{
    Client, ListSavedCohortsInput, ListSavedCohortsOperation, SavedCohorts,
    new_list_saved_cohorts_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "mixpanel";

#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct Request {
    /// Limit is the maximum number of cohorts, from 1 through 1000.
    #[serde(rename = "limit")]
    limit: i64,
}

// dex:group group-id:mixpanel group-label:"Mixpanel"
// dex:explanation text:"Complete the Flow with the selected Mixpanel result."
struct CompleteListSavedCohorts;

impl Step for CompleteListSavedCohorts {
    type Input = QueryResult<Option<SavedCohorts>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:mixpanel group-label:"Mixpanel"
// dex:explanation text:"List saved cohort metadata."
struct PrepareRequest {
    query: Arc<QueryStep<ListSavedCohortsInput, ListSavedCohortsOperation>>,
}
impl Step for PrepareRequest {
    type Input = Request;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<ListSavedCohortsInput, ListSavedCohortsOperation>,
        >(
            &self.query,
            ListSavedCohortsInput {
                limit: request.limit,
            },
        ))
    }
}

struct ListSavedCohortsFlow {
    start: PrepareRequest,
    query: Arc<QueryStep<ListSavedCohortsInput, ListSavedCohortsOperation>>,
    complete: CompleteListSavedCohorts,
}

impl ListSavedCohortsFlow {
    fn new(operation: ListSavedCohortsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListSavedCohorts;
        let config = QueryStepConfig::new(
            "ListSavedCohorts",
            StepAnnotations::new(
                "mixpanel",
                "ListSavedCohorts",
                "List saved cohort metadata.",
            ),
            operation,
            ConnectionRef::new("mixpanel", CONNECTION_NAME),
            |input: &ListSavedCohortsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_saved_cohorts_step(config)?);
        Ok(Self {
            start: PrepareRequest {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListSavedCohortsFlow {
    type StartInput = Request;

    fn flow_type(&self) -> &'static str {
        "RustMixpanelListSavedCohorts"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListSavedCohortsInput, ListSavedCohortsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListSavedCohortsFlow::new(client.list_saved_cohorts())?)
}

#[test]
fn retries_and_returns_list_saved_cohorts() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new("listSavedCohorts")?);
    let client = provider.client()?;
    let result: SavedCohorts = support::read_once(
        || ListSavedCohortsFlow::new(client.list_saved_cohorts()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
