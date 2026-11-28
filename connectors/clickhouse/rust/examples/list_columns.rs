// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_clickhouse::{
    Client, ColumnsPage, ListColumnsInput, ListColumnsOperation, new_list_columns_step,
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
struct TableSchemaRequest {
    database: String,
    table: String,
}

// dex:group group-id:list-columns group-label:"ListColumns"
// dex:explanation text:"Complete the Flow with the selected ClickHouse result."
struct CompleteListColumns;

impl Step for CompleteListColumns {
    type Input = QueryResult<Option<ColumnsPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:clickhouse group-label:"ClickHouse"
// dex:explanation text:"Map the caller's selection to the ClickHouse query."
struct PrepareListColumns {
    query: Arc<QueryStep<ListColumnsInput, ListColumnsOperation>>,
}
impl Step for PrepareListColumns {
    type Input = TableSchemaRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = ListColumnsInput {
            database: request.database,
            table: request.table,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListColumnsInput, ListColumnsOperation>,
        >(&self.query, filters))
    }
}

struct ListColumnsFlow {
    start: PrepareListColumns,
    query: Arc<QueryStep<ListColumnsInput, ListColumnsOperation>>,
    complete: CompleteListColumns,
}

impl ListColumnsFlow {
    fn new(operation: ListColumnsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListColumns;
        let config = QueryStepConfig::new(
            "ListColumns",
            StepAnnotations::new(
                "list-columns",
                "ListColumns",
                "Inspect columns in their declared table order.",
            ),
            operation,
            ConnectionRef::new("clickhouse", CONNECTION_NAME),
            |input: &ListColumnsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_columns_step(config)?);
        Ok(Self {
            start: PrepareListColumns {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListColumnsFlow {
    type StartInput = TableSchemaRequest;

    fn flow_type(&self) -> &'static str {
        "RustClickHouseListColumns"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListColumnsInput, ListColumnsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListColumnsFlow::new(client.list_columns())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::DatabaseServer::start("listColumns")?;
    let client = fixture.client()?;
    let result: ColumnsPage = support::read_once(
        || ListColumnsFlow::new(client.list_columns()),
        TableSchemaRequest {
            database: "analytics".into(),
            table: "events".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
