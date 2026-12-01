// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_notion::{
    Client, QueryDatabaseInput, QueryDatabaseOperation, QueryFilter, QuerySort,
};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{ConnectionRef, Query, StepAttempt, dex_retry_error, run_query};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "notion-workspace";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct QueryDatabaseRequest {
    data_source_id: Option<String>,
    database_id: Option<String>,
    filter: Option<PropertyFilter>,
    sorts: Option<Vec<RowSort>>,
    properties: Option<Vec<String>>,
    page_size: Option<i64>,
    start_cursor: Option<String>,
}

#[derive(Clone, Deserialize, Serialize)]
struct PropertyFilter {
    property: String,
    #[serde(rename = "type")]
    property_type: String,
    condition: String,
    text: String,
}

#[derive(Clone, Deserialize, Serialize)]
struct RowSort {
    property: Option<String>,
    timestamp: Option<String>,
    direction: Option<String>,
}

// dex:group group-id:notion group-label:"Notion"
// dex:explanation text:"Resolve a Notion data source and read one filtered page of database rows."
struct QueryDatabaseStep {
    operation: QueryDatabaseOperation,
}

impl Step for QueryDatabaseStep {
    type Input = QueryDatabaseRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let call = attempt
            .new_call(
                ConnectionRef::new("notion", CONNECTION_NAME),
                self.operation.definition().operation,
            )
            .map_err(HandlerError::from_error)?;
        let result = run_query(
            &self.operation,
            &call,
            &QueryDatabaseInput {
                data_source_id: input.data_source_id.unwrap_or_default(),
                database_id: input.database_id.unwrap_or_default(),
                filter: input.filter.map(|filter| QueryFilter {
                    property: filter.property,
                    property_type: filter.property_type,
                    condition: filter.condition,
                    text: filter.text,
                    ..Default::default()
                }),
                sorts: input
                    .sorts
                    .unwrap_or_default()
                    .into_iter()
                    .map(|sort| QuerySort {
                        property: sort.property.unwrap_or_default(),
                        timestamp: sort.timestamp.unwrap_or_default(),
                        direction: sort.direction.unwrap_or_default(),
                    })
                    .collect(),
                properties: input.properties.unwrap_or_default(),
                page_size: input.page_size.unwrap_or_default(),
                start_cursor: input.start_cursor.unwrap_or_default(),
            },
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "queried" {
            return Ok(StepDecision::force_fail(format!(
                "Notion query selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct QueryDatabaseFlow {
    read: QueryDatabaseStep,
}

impl Flow for QueryDatabaseFlow {
    type StartInput = QueryDatabaseRequest;

    fn flow_type(&self) -> &'static str {
        "RustNotionQueryDatabase"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(QueryDatabaseFlow {
        read: QueryDatabaseStep {
            operation: client.query_database(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_notion::QueryDatabaseOutput;
    let fixture = support::fixture::RecordedProvider::new("queryDatabase-database-lookup", 0)?;
    let client = fixture.client(CONNECTION_NAME)?;
    let result: QueryDatabaseOutput = support::run_flow_once(
        || {
            Ok(QueryDatabaseFlow {
                read: QueryDatabaseStep {
                    operation: client.query_database(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
