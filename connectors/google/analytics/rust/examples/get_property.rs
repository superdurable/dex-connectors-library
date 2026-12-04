// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_google_analytics::{
    Client, GetPropertyInput, GetPropertyOperation, Property, new_get_property_step,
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
struct ReturnProperty;

impl Step for ReturnProperty {
    type Input = QueryResult<Option<Property>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetPropertyFlow {
    query: QueryStep<GetPropertyInput, GetPropertyOperation>,
    complete: ReturnProperty,
}

impl GetPropertyFlow {
    fn new(operation: GetPropertyOperation) -> Result<Self, ValidationError> {
        let complete = ReturnProperty;
        let config = QueryStepConfig::new(
            "GetProperty",
            StepAnnotations::new(
                "google-analytics-4",
                "Google Analytics resources",
                "Run the GA4 getProperty query.",
            ),
            operation,
            ConnectionRef::new("google-analytics-4", CONNECTION_NAME),
            |input: &GetPropertyInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_property_step(config)?,
            complete,
        })
    }
}

impl Flow for GetPropertyFlow {
    type StartInput = GetPropertyInput;

    fn flow_type(&self) -> &'static str {
        "RustGoogleAnalyticsGetProperty"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = std::sync::Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetPropertyFlow::new(queries.get_property())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("getProperty-found")?;
    let queries = provider.client()?;
    let result: Property = support::run_flow(
        || GetPropertyFlow::new(queries.get_property()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
