// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_mixpanel::{
    Client, QueriedProfiles, QueryProfilesInput, QueryProfilesOperation, new_query_profiles_step,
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
    /// DistinctID is the user identity in Mixpanel.
    #[serde(rename = "distinctID")]
    distinct_id: String,
}

// dex:group group-id:mixpanel group-label:"Mixpanel"
// dex:explanation text:"Complete the Flow with the selected Mixpanel result."
struct CompleteQueryProfiles;

impl Step for CompleteQueryProfiles {
    type Input = QueryResult<Option<QueriedProfiles>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:mixpanel group-label:"Mixpanel"
// dex:explanation text:"Read one profile identity."
struct PrepareRequest {
    query: Arc<QueryStep<QueryProfilesInput, QueryProfilesOperation>>,
}
impl Step for PrepareRequest {
    type Input = Request;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<QueryProfilesInput, QueryProfilesOperation>,
        >(
            &self.query,
            QueryProfilesInput {
                distinct_id: request.distinct_id,
            },
        ))
    }
}

struct QueryProfilesFlow {
    start: PrepareRequest,
    query: Arc<QueryStep<QueryProfilesInput, QueryProfilesOperation>>,
    complete: CompleteQueryProfiles,
}

impl QueryProfilesFlow {
    fn new(operation: QueryProfilesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteQueryProfiles;
        let config = QueryStepConfig::new(
            "QueryProfiles",
            StepAnnotations::new("mixpanel", "QueryProfiles", "Read one profile identity."),
            operation,
            ConnectionRef::new("mixpanel", CONNECTION_NAME),
            |input: &QueryProfilesInput| input.clone(),
            BTreeMap::from([("queried".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_query_profiles_step(config)?);
        Ok(Self {
            start: PrepareRequest {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for QueryProfilesFlow {
    type StartInput = Request;

    fn flow_type(&self) -> &'static str {
        "RustMixpanelQueryProfiles"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<QueryProfilesInput, QueryProfilesOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(QueryProfilesFlow::new(client.query_profiles())?)
}

#[test]
fn retries_and_returns_query_profiles() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new("queryProfiles")?);
    let client = provider.client()?;
    let result: QueriedProfiles = support::read_once(
        || QueryProfilesFlow::new(client.query_profiles()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
