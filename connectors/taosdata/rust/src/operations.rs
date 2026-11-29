// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, ListDatabasesInput, ListDatabasesOutput, generated_definitions as definitions, response,
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};
/// Lists accessible databases through a fixed metadata query.
pub struct ListDatabasesOperation(pub(crate) Arc<Client>);
impl Query for ListDatabasesOperation {
    type Input = ListDatabasesInput;
    type Output = ListDatabasesOutput;
    fn definition(&self) -> QueryDefinition {
        definitions::ListDatabases::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let Ok(account) = self.0.credentials.resolve(call) else {
            return invalid_credentials();
        };
        let origin = account.cloud_url.reveal();
        let token = account.cloud_token.reveal();
        if !valid_origin(origin)
            || token.is_empty()
            || token.len() > 1024
            || !token.bytes().all(|c| (0x21..=0x7e).contains(&c))
        {
            return invalid_credentials();
        }
        let query = form_urlencoded::Serializer::new(String::new())
            .append_pair("token", token)
            .finish()
            .replace('*', "%2A")
            .replace("%7E", "~");
        let request =
            providerhttp::ProviderHttpRequest::new("POST", format!("{origin}/rest/sql?{query}"))
                .header("Content-Type", "text/plain")
                .body(
                    b"select name, ntables, status from information_schema.ins_databases;".to_vec(),
                );
        let Ok(mut response) = self.0.http.send_traced(&request) else {
            return retry(0.0);
        };
        let status = response.status();
        if status == 408 || status == 429 || status >= 500 {
            return retry(providerhttp::parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            ));
        }
        let body = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Response exceeds configured limit",
                );
            }
            Err(_) => return retry(0.0),
        };
        if status != 200 {
            return failed(
                "providerRejected",
                match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                },
                "Metadata request rejected",
            );
        }
        match response::decode(&body, origin, token) {
            Ok(Some(rows)) => QueryAttempt::branch("listed", rows, Receipt::default(), None),
            Ok(None) => failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "TDengine Cloud rejected the query",
            ),
            Err(_) => failed(
                "invalidResponse",
                FailureKind::Protocol,
                "TDengine Cloud returned invalid metadata",
            ),
        }
    }
}
fn valid_origin(origin: &str) -> bool {
    let Some(host) = origin.strip_prefix("https://") else {
        return false;
    };
    host.len() <= 253
        && (host.ends_with(".cloud.tdengine.com") || host.ends_with(".cloud.taosdata.com"))
        && host.split('.').all(|label| {
            !label.is_empty()
                && label.len() <= 63
                && !label.starts_with('-')
                && !label.ends_with('-')
                && label
                    .bytes()
                    .all(|b| b == b'-' || b.is_ascii_lowercase() || b.is_ascii_digit())
        })
}
fn invalid_credentials() -> QueryAttempt<ListDatabasesOutput> {
    failed(
        "defect",
        FailureKind::Authentication,
        "Invalid TDengine Cloud credentials",
    )
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ListDatabasesOutput> {
    QueryAttempt::branch(
        branch,
        ListDatabasesOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "taosdata", "listDatabases", message)),
    )
}
fn retry(delay: f64) -> QueryAttempt<ListDatabasesOutput> {
    QueryAttempt::retry(
        Failure::new(
            FailureKind::Availability,
            "taosdata",
            "listDatabases",
            "TDengine Cloud unavailable",
        ),
        delay,
    )
}
/// Bind the listDatabases Query to the database connection and its branch targets.
pub fn new_list_databases_step<Input>(
    config: QueryStepConfig<Input, ListDatabasesOperation>,
) -> Result<QueryStep<Input, ListDatabasesOperation>, ValidationError> {
    if config.connection.provider != "taosdata" {
        return Err(ValidationError::new("TDengine provider differs"));
    }
    QueryStep::new(config)
}
