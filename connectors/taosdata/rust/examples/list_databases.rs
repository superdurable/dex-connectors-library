// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_taosdata::{
    Client, ListDatabasesInput, ListDatabasesOperation, ListDatabasesOutput,
    new_list_databases_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "taosdata";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct DatabaseCatalogRequest {}

// dex:group group-id:list-databases group-label:"ListDatabases"
// dex:explanation text:"Complete the Flow with the selected TDengine result."
struct CompleteListDatabases;

impl Step for CompleteListDatabases {
    type Input = QueryResult<Option<ListDatabasesOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:taosdata group-label:"TDengine"
// dex:explanation text:"Map the caller's selection to the TDengine query."
struct PrepareListDatabases {
    query: Arc<QueryStep<ListDatabasesInput, ListDatabasesOperation>>,
}
impl Step for PrepareListDatabases {
    type Input = DatabaseCatalogRequest;
    fn execute(&self, _: &mut Context, _request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = ListDatabasesInput {};
        Ok(StepDecision::go_to::<
            QueryStep<ListDatabasesInput, ListDatabasesOperation>,
        >(&self.query, filters))
    }
}

struct ListDatabasesFlow {
    start: PrepareListDatabases,
    query: Arc<QueryStep<ListDatabasesInput, ListDatabasesOperation>>,
    complete: CompleteListDatabases,
}

impl ListDatabasesFlow {
    fn new(operation: ListDatabasesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListDatabases;
        let config = QueryStepConfig::new(
            "ListDatabases",
            StepAnnotations::new(
                "list-databases",
                "ListDatabases",
                "List the databases visible to the connected account.",
            ),
            operation,
            ConnectionRef::new("taosdata", CONNECTION_NAME),
            |input: &ListDatabasesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_databases_step(config)?);
        Ok(Self {
            start: PrepareListDatabases {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListDatabasesFlow {
    type StartInput = DatabaseCatalogRequest;

    fn flow_type(&self) -> &'static str {
        "RustTDengineListDatabases"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListDatabasesInput, ListDatabasesOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListDatabasesFlow::new(client.list_databases())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::MetadataEndpoint::default());
    let client = provider.client()?;
    let result: ListDatabasesOutput = support::read_once(
        || ListDatabasesFlow::new(client.list_databases()),
        DatabaseCatalogRequest {},
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        serde_json::json!({"databases":[{"name":"analytics","tableCount":3,"status":"ready"}]})
    );
    provider.verify();
    Ok(())
}
