// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_clickhouse::{
    Client, ListTablesInput, ListTablesOperation, TablesPage, new_list_tables_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "clickhouse";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct TableCatalogRequest {
    database: String,
}

// dex:group group-id:list-tables group-label:"ListTables"
// dex:explanation text:"Complete the Flow with the selected ClickHouse result."
struct CompleteListTables;

impl Step for CompleteListTables {
    type Input = QueryResult<Option<TablesPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:clickhouse group-label:"ClickHouse"
// dex:explanation text:"Map the caller's selection to the ClickHouse query."
struct PrepareListTables {
    query: Arc<QueryStep<ListTablesInput, ListTablesOperation>>,
}
impl Step for PrepareListTables {
    type Input = TableCatalogRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = ListTablesInput {
            database: request.database,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListTablesInput, ListTablesOperation>,
        >(&self.query, filters))
    }
}

struct ListTablesFlow {
    start: PrepareListTables,
    query: Arc<QueryStep<ListTablesInput, ListTablesOperation>>,
    complete: CompleteListTables,
}

impl ListTablesFlow {
    fn new(operation: ListTablesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListTables;
        let config = QueryStepConfig::new(
            "ListTables",
            StepAnnotations::new(
                "list-tables",
                "ListTables",
                "List the tables in the selected database.",
            ),
            operation,
            ConnectionRef::new("clickhouse", CONNECTION_NAME),
            |input: &ListTablesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_tables_step(config)?);
        Ok(Self {
            start: PrepareListTables {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListTablesFlow {
    type StartInput = TableCatalogRequest;

    fn flow_type(&self) -> &'static str {
        "RustClickHouseListTables"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListTablesInput, ListTablesOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListTablesFlow::new(client.list_tables())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::DatabaseServer::start("listTables")?;
    let client = fixture.client()?;
    let result: TablesPage = support::read_once(
        || ListTablesFlow::new(client.list_tables()),
        TableCatalogRequest {
            database: "analytics".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
