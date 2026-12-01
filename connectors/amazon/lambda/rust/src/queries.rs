// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, DispatchError,
    generated_definitions::{GetFunction, ListFunctions},
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp::ProviderHttpError,
};
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::sync::Arc;

pub(crate) const FUNCTIONS: &str = "/2015-03-31/functions";

/// Name of the function in the configured AWS Region.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetFunctionInput {
    /// Unqualified Lambda function name.
    pub function_name: String,
}

/// The identity of one Lambda function.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
pub struct FunctionDetails {
    /// Function name.
    pub name: String,
    /// Function ARN.
    pub arn: String,
}

/// Optional controls for reading a page of Lambda functions.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListFunctionsInput {
    /// Continuation marker from the previous page. Blank starts at the beginning.
    pub marker: String,
    /// Requested page size from 1 to 50. Zero uses the AWS default.
    pub max_items: i64,
}

/// A single Lambda function page.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct FunctionPage {
    /// Function identities on this page.
    pub functions: Vec<FunctionDetails>,
    /// Continuation marker. Blank means the final page.
    pub next_marker: String,
}

/// Read one function in the configured Region.
pub struct GetFunctionOperation(pub(crate) Arc<Client>);

impl Query for GetFunctionOperation {
    type Input = GetFunctionInput;
    type Output = FunctionDetails;
    fn definition(&self) -> QueryDefinition {
        GetFunction::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let name = &input.function_name;
        if !valid_name(name) {
            return failed(
                "getFunction",
                "defect",
                FailureKind::Validation,
                "Lambda function name is invalid",
            );
        }
        self.0.read(
            call,
            ReadOperation::Get,
            &format!("{FUNCTIONS}/{name}"),
            |document| {
                let details = function(field(document, "Configuration")?)?;
                (details.name == *name).then_some(details)
            },
        )
    }
}

/// Read one page of functions in the configured Region.
pub struct ListFunctionsOperation(pub(crate) Arc<Client>);

impl Query for ListFunctionsOperation {
    type Input = ListFunctionsInput;
    type Output = FunctionPage;
    fn definition(&self) -> QueryDefinition {
        ListFunctions::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.marker.len() > 2048
            || input.marker.contains(['\r', '\n'])
            || !(0..=50).contains(&input.max_items)
        {
            return failed(
                "listFunctions",
                "defect",
                FailureKind::Validation,
                "Lambda page input is invalid",
            );
        }
        let mut parameters = form_urlencoded::Serializer::new(String::new());
        if !input.marker.is_empty() {
            parameters.append_pair("Marker", &input.marker);
        }
        if input.max_items > 0 {
            parameters.append_pair("MaxItems", &input.max_items.to_string());
        }
        let query = parameters.finish();
        let path = if query.is_empty() {
            FUNCTIONS.to_owned()
        } else {
            format!("{FUNCTIONS}?{query}")
        };
        self.0.read(call, ReadOperation::List, &path, |document| {
            let functions = field(document, "Functions")?.as_array()?;
            let next_marker = string_field(document, "NextMarker")?;
            if functions.len() > 50 || next_marker.len() > 2048 {
                return None;
            }
            Some(FunctionPage {
                functions: functions.iter().map(function).collect::<Option<_>>()?,
                next_marker: next_marker.into(),
            })
        })
    }
}

/// Build the GetFunction Step with a named Lambda connection.
pub fn new_get_function_step<I>(
    config: QueryStepConfig<I, GetFunctionOperation>,
) -> Result<QueryStep<I, GetFunctionOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    QueryStep::new(config)
}

/// Build the ListFunctions Step with a named Lambda connection.
pub fn new_list_functions_step<I>(
    config: QueryStepConfig<I, ListFunctionsOperation>,
) -> Result<QueryStep<I, ListFunctionsOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    QueryStep::new(config)
}

enum ReadOperation {
    Get,
    List,
}

impl Client {
    fn read<O: Default + Serialize>(
        &self,
        call: &Call<'_>,
        operation: ReadOperation,
        path: &str,
        decode: impl FnOnce(&Value) -> Option<O>,
    ) -> QueryAttempt<O> {
        let (operation_id, success, invalid, missing) = match operation {
            ReadOperation::Get => (
                "getFunction",
                "found",
                "Lambda returned invalid function JSON",
                true,
            ),
            ReadOperation::List => (
                "listFunctions",
                "listed",
                "Lambda returned invalid function page JSON",
                false,
            ),
        };
        let failure =
            |kind, message: &str| Failure::new(kind, "amazon-lambda", operation_id, message);
        let terminal = |branch, kind, message| failed(operation_id, branch, kind, message);
        let exchange = match self.send(call, "GET", path, None) {
            Ok(exchange) => exchange,
            Err(DispatchError::Credential) => {
                return terminal(
                    "defect",
                    FailureKind::Authentication,
                    "Lambda credentials are unavailable or invalid",
                );
            }
            Err(DispatchError::Request) => {
                return QueryAttempt::retry(
                    failure(FailureKind::Transport, "Lambda request failed"),
                    0.0,
                );
            }
        };
        match exchange.status {
            429 => {
                return QueryAttempt::retry(
                    failure(FailureKind::RateLimit, "Lambda rate limited the request"),
                    exchange.delay,
                );
            }
            408 | 500.. => {
                return QueryAttempt::retry(
                    failure(
                        FailureKind::Availability,
                        "Lambda is temporarily unavailable",
                    ),
                    exchange.delay,
                );
            }
            404 if missing => {
                return QueryAttempt::branch("missing", O::default(), Receipt::default(), None);
            }
            200 => {}
            status => {
                return QueryAttempt::branch(
                    "providerRejected",
                    O::default(),
                    Receipt::default(),
                    Some(failure(
                        FailureKind::ProviderRejection,
                        &format!("Lambda rejected HTTP {status}"),
                    )),
                );
            }
        }
        let body = match exchange.body {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return terminal(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Lambda response exceeded the configured limit",
                );
            }
            Err(_) => {
                return QueryAttempt::retry(
                    failure(FailureKind::Transport, "Lambda response was interrupted"),
                    0.0,
                );
            }
        };
        if let Some(value) = serde_json::from_slice(&body)
            .ok()
            .and_then(|document| decode(&document))
        {
            let safe = serde_json::to_value(&value)
                .is_ok_and(|document| !includes_secret(&document, &exchange.credentials));
            if safe {
                return QueryAttempt::branch(success, value, Receipt::default(), None);
            }
            return terminal(
                "defect",
                FailureKind::Authentication,
                "Lambda credentials are unavailable or invalid",
            );
        }
        terminal("invalidResponse", FailureKind::Protocol, invalid)
    }
}

pub(crate) fn require_provider(provider: &str) -> Result<(), ValidationError> {
    if provider != "amazon-lambda" {
        return Err(ValidationError::new("Lambda connection provider differs"));
    }
    Ok(())
}

pub(crate) fn valid_name(name: &str) -> bool {
    (1..=64).contains(&name.len())
        && name
            .bytes()
            .all(|byte| byte.is_ascii_alphanumeric() || matches!(byte, b'_' | b'-'))
}

pub(crate) fn function(document: &Value) -> Option<FunctionDetails> {
    let name = string_field(document, "FunctionName")?;
    let arn = string_field(document, "FunctionArn")?;
    if name.is_empty() || arn.is_empty() {
        return None;
    }
    Some(FunctionDetails {
        name: name.into(),
        arn: arn.into(),
    })
}

pub(crate) fn string_field<'a>(document: &'a Value, name: &str) -> Option<&'a str> {
    match field(document, name) {
        None | Some(Value::Null) => Some(""),
        Some(value) => value.as_str(),
    }
}

fn field<'a>(document: &'a Value, name: &str) -> Option<&'a Value> {
    document.get(name).or_else(|| {
        document
            .as_object()?
            .iter()
            .find(|(key, _)| key.eq_ignore_ascii_case(name))
            .map(|(_, value)| value)
    })
}

fn failed<O: Default>(
    operation: &str,
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<O> {
    QueryAttempt::branch(
        branch,
        O::default(),
        Receipt::default(),
        Some(Failure::new(kind, "amazon-lambda", operation, message)),
    )
}

fn includes_secret(value: &Value, credentials: &crate::Credentials) -> bool {
    match value {
        Value::String(text) => credentials.includes_secret(text),
        Value::Object(fields) => fields
            .values()
            .any(|value| includes_secret(value, credentials)),
        Value::Array(values) => values
            .iter()
            .any(|value| includes_secret(value, credentials)),
        _ => false,
    }
}
