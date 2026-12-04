// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions as definitions, models::*, response};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};
impl Client {
    fn read<O: Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        sql: &str,
        params: &[(&str, &str)],
        decode: impl FnOnce(&[u8]) -> Option<O>,
    ) -> QueryAttempt<O> {
        let failed = |branch, kind, msg| {
            QueryAttempt::branch(
                branch,
                O::default(),
                Receipt::default(),
                Some(Failure::new(kind, "clickhouse", operation, msg)),
            )
        };
        let retry = |kind, delay| {
            QueryAttempt::retry(
                Failure::new(kind, "clickhouse", operation, "ClickHouse request failed"),
                delay,
            )
        };
        if params.iter().any(|(_, v)| {
            v.is_empty() || v.len() > 128 || v.trim() != *v || v.bytes().any(|b| b < 32 || b == 127)
        }) {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid ClickHouse metadata identifier",
            );
        }
        let mut query = form_urlencoded::Serializer::new(String::new());
        query.append_pair("query", sql);
        for (k, v) in params {
            query.append_pair(k, v);
        }
        let mut response = match self.send(call, &query.finish()) {
            Ok(r) => r,
            Err(FailureKind::Authentication) => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "ClickHouse credentials unavailable",
                );
            }
            Err(kind) => return retry(kind, 0.0),
        };
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        match response.status() {
            429 => return retry(FailureKind::RateLimit, delay),
            408 | 500.. => return retry(FailureKind::Availability, delay),
            200 => {}
            _ => {
                return failed(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    "ClickHouse rejected the metadata query",
                );
            }
        }
        match providerhttp::read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => match decode(&body) {
                Some(page) => QueryAttempt::branch("listed", page, Receipt::default(), None),
                None => failed(
                    "invalidResponse",
                    FailureKind::Protocol,
                    "Invalid ClickHouse metadata page",
                ),
            },
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => failed(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "ClickHouse response exceeded limit",
            ),
            Err(_) => retry(
                FailureKind::Transport,
                if operation == "listTables" {
                    0.0
                } else {
                    delay
                },
            ),
        }
    }
}

/// Read the first 100 databases in provider order.
pub struct ListDatabasesOperation(pub(crate) Arc<Client>);
impl Query for ListDatabasesOperation {
    type Input = ListDatabasesInput;
    type Output = DatabasesPage;
    fn definition(&self) -> QueryDefinition {
        definitions::ListDatabases::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "listDatabases",
            "SELECT name FROM system.databases ORDER BY name LIMIT 101 FORMAT JSON",
            &[],
            response::databases,
        )
    }
}
/// Bind the listDatabases Query to the database connection and its branch targets.
pub fn new_list_databases_step<Input>(
    config: QueryStepConfig<Input, ListDatabasesOperation>,
) -> Result<QueryStep<Input, ListDatabasesOperation>, ValidationError> {
    if config.connection.provider != "clickhouse" {
        return Err(ValidationError::new("ClickHouse provider differs"));
    }
    QueryStep::new(config)
}

/// Read the first 100 tables in provider order.
pub struct ListTablesOperation(pub(crate) Arc<Client>);
impl Query for ListTablesOperation {
    type Input = ListTablesInput;
    type Output = TablesPage;
    fn definition(&self) -> QueryDefinition {
        definitions::ListTables::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(call,"listTables","SELECT name FROM system.tables WHERE database = {database:String} ORDER BY name LIMIT 101 FORMAT JSON",&[("param_database",&input.database)],|body|response::tables(body,&input.database))
    }
}
/// Bind the listTables Query to the database connection and its branch targets.
pub fn new_list_tables_step<Input>(
    config: QueryStepConfig<Input, ListTablesOperation>,
) -> Result<QueryStep<Input, ListTablesOperation>, ValidationError> {
    if config.connection.provider != "clickhouse" {
        return Err(ValidationError::new("ClickHouse provider differs"));
    }
    QueryStep::new(config)
}

/// Read the first 100 columns in provider order.
pub struct ListColumnsOperation(pub(crate) Arc<Client>);
impl Query for ListColumnsOperation {
    type Input = ListColumnsInput;
    type Output = ColumnsPage;
    fn definition(&self) -> QueryDefinition {
        definitions::ListColumns::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(call,"listColumns","SELECT name, type FROM system.columns WHERE database = {database:String} AND table = {table:String} ORDER BY position LIMIT 101 FORMAT JSON",&[("param_database",&input.database),("param_table",&input.table)],|body|response::columns(body,input))
    }
}
/// Bind the listColumns Query to the database connection and its branch targets.
pub fn new_list_columns_step<Input>(
    config: QueryStepConfig<Input, ListColumnsOperation>,
) -> Result<QueryStep<Input, ListColumnsOperation>, ValidationError> {
    if config.connection.provider != "clickhouse" {
        return Err(ValidationError::new("ClickHouse provider differs"));
    }
    QueryStep::new(config)
}
