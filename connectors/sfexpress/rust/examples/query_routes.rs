// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_sfexpress::{
    Client, QueryRoutesInput, QueryRoutesOperation, RouteQueryResult, new_query_routes_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "sfexpress";

/// Selection entered when starting this Flow in Dex Web.
// dex:group group-id:routes group-label:"QueryRoutes"
// dex:explanation text:"Complete the Flow with the selected SfExpress result."
struct CompleteQueryRoutes;

impl Step for CompleteQueryRoutes {
    type Input = QueryResult<Option<RouteQueryResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:sfexpress group-label:"SfExpress"
// dex:explanation text:"Map the caller's selection to the SfExpress query."
struct PrepareQueryRoutes {
    query: Arc<QueryStep<QueryRoutesInput, QueryRoutesOperation>>,
}
impl Step for PrepareQueryRoutes {
    type Input = QueryRoutesInput;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<QueryRoutesInput, QueryRoutesOperation>,
        >(&self.query, input))
    }
}

struct QueryRoutesFlow {
    start: PrepareQueryRoutes,
    query: Arc<QueryStep<QueryRoutesInput, QueryRoutesOperation>>,
    complete: CompleteQueryRoutes,
}

impl QueryRoutesFlow {
    fn new(operation: QueryRoutesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteQueryRoutes;
        let config = QueryStepConfig::new(
            "QueryRoutes",
            StepAnnotations::new(
                "routes",
                "QueryRoutes",
                "Read standard route events for the requested waybill.",
            ),
            operation,
            ConnectionRef::new("sfexpress", CONNECTION_NAME),
            |input: &QueryRoutesInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_query_routes_step(config)?);
        Ok(Self {
            start: PrepareQueryRoutes {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for QueryRoutesFlow {
    type StartInput = QueryRoutesInput;

    fn flow_type(&self) -> &'static str {
        "RustSfExpressQueryRoutes"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<QueryRoutesInput, QueryRoutesOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(QueryRoutesFlow::new(client.query_routes())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new("queryRoutes-found"));
    let (client, connections) = fixture.client()?;
    for run in 1..=2 {
        let result: RouteQueryResult = support::read_once(
            || QueryRoutesFlow::new(client.query_routes()),
            serde_json::from_value(fixture.scenario["input"].clone())?,
        )?;
        assert_eq!(
            serde_json::to_value(result)?,
            fixture.scenario["expected"]["output"]
        );
        assert_eq!(
            fixture.calls.load(std::sync::atomic::Ordering::SeqCst),
            run + 1
        );
        if run == 1 {
            use dex_connectors_sdk::projectconfig::{ConnectionKey, CredentialMaterial};
            connections.replace_credential(
                &ConnectionKey::new("sfexpress", "sfexpress"),
                1,
                &CredentialMaterial {
                    credentials: serde_json::from_value(
                        serde_json::json!({"partner_id":"rotated-id","checkword":"rotated-secret"}),
                    )?,
                    expires_at: None,
                    auth_method: "api_key".into(),
                },
            )?;
        }
    }
    Ok(())
}
