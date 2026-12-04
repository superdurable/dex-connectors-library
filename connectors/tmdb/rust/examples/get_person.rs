// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_tmdb::{Client, GetPersonInput, GetPersonOperation, Person, new_get_person_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "tmdb";

/// Start form for the TMDB getPerson Flow.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct GetPersonRequest {
    id: i64,
}

// dex:group group-id:get-person group-label:"GetPerson"
// dex:explanation text:"Complete the Flow with the selected TMDB result."
struct CompleteGetPerson;

impl Step for CompleteGetPerson {
    type Input = QueryResult<Option<Person>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:tmdb group-label:"TMDB"
// dex:explanation text:"Map the caller's selection to the TMDB query."
struct PrepareGetPerson {
    query: Arc<QueryStep<GetPersonInput, GetPersonOperation>>,
}
impl Step for PrepareGetPerson {
    type Input = GetPersonRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<GetPersonInput, GetPersonOperation>,
        >(&self.query, GetPersonInput { id: request.id }))
    }
}

struct GetPersonFlow {
    start: PrepareGetPerson,
    query: Arc<QueryStep<GetPersonInput, GetPersonOperation>>,
    complete: CompleteGetPerson,
}

impl GetPersonFlow {
    fn new(operation: GetPersonOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetPerson;
        let config = QueryStepConfig::new(
            "GetPerson",
            StepAnnotations::new("get-person", "GetPerson", "Read one TMDB person by ID."),
            operation,
            ConnectionRef::new("tmdb", CONNECTION_NAME),
            |input: &GetPersonInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_person_step(config)?);
        Ok(Self {
            start: PrepareGetPerson {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetPersonFlow {
    type StartInput = GetPersonRequest;

    fn flow_type(&self) -> &'static str {
        "RustTMDBGetPerson"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetPersonInput, GetPersonOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetPersonFlow::new(client.get_person())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getPerson")?;
    let client = fixture.client()?;
    let result: Person = support::read_once(
        || GetPersonFlow::new(client.get_person()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
