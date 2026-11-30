// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_google_analytics::{
    AudiencesPage, Client, ListAudiencesInput, ListAudiencesOperation, new_list_audiences_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error};

const CONNECTION_NAME: &str = "google-analytics-4";

// dex:group group-id:google-analytics-4 group-label:"Google Analytics resources"
// dex:explanation text:"Return the selected Google Analytics resources to the caller."
struct ReturnAudiencesPage;

impl Step for ReturnAudiencesPage {
    type Input = QueryResult<Option<AudiencesPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListAudiencesFlow {
    query: QueryStep<ListAudiencesInput, ListAudiencesOperation>,
    complete: ReturnAudiencesPage,
}

impl ListAudiencesFlow {
    fn new(operation: ListAudiencesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnAudiencesPage;
        let config = QueryStepConfig::new(
            "ListAudiences",
            StepAnnotations::new(
                "google-analytics-4",
                "Google Analytics resources",
                "Run the GA4 listAudiences query.",
            ),
            operation,
            ConnectionRef::new("google-analytics-4", CONNECTION_NAME),
            |input: &ListAudiencesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_audiences_step(config)?,
            complete,
        })
    }
}

impl Flow for ListAudiencesFlow {
    type StartInput = ListAudiencesInput;

    fn flow_type(&self) -> &'static str {
        "RustGoogleAnalyticsListAudiences"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = std::sync::Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListAudiencesFlow::new(queries.list_audiences())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("listAudiences-listed")?;
    let queries = provider.client()?;
    let result: AudiencesPage = support::run_flow(
        || ListAudiencesFlow::new(queries.list_audiences()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
