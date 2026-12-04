// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, DispatchError, Exchange,
    generated_definitions::{DeleteFunction, UpdateFunctionDescription},
    queries::{FUNCTIONS, FunctionDetails, function, require_provider, string_field, valid_name},
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
    providerhttp::ProviderHttpError,
};
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::sync::Arc;

const UPDATE: &str = "updateFunctionDescription";
const DELETE: &str = "deleteFunction";

/// Set the complete description of a Lambda function.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateFunctionDescriptionInput {
    /// Unqualified Lambda function name.
    pub function_name: String,
    /// Replacement description, at most 256 UTF-8 bytes. Blank clears it.
    pub description: String,
}

/// Identify the complete function, including all versions and aliases, to delete.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DeleteFunctionInput {
    /// Unqualified Lambda function name.
    pub function_name: String,
}

/// Confirmation that Lambda accepted deletion or reported the function absent.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
pub struct FunctionWriteResult {
    /// The function is absent.
    pub applied: bool,
}

/// Set one function description through a bound client.
pub struct UpdateFunctionDescriptionOperation(pub(crate) Arc<Client>);

impl Mutation for UpdateFunctionDescriptionOperation {
    type Input = UpdateFunctionDescriptionInput;
    type Output = FunctionDetails;
    fn definition(&self) -> MutationDefinition {
        UpdateFunctionDescription::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        if !valid_name(&input.function_name) || input.description.len() > 256 {
            return branch(
                UPDATE,
                "defect",
                FailureKind::Validation,
                "Lambda function name or description is invalid",
            );
        }
        let path = format!("{FUNCTIONS}/{}/configuration", input.function_name);
        let exchange = self.0.send(
            call,
            "PUT",
            &path,
            Some(description_json(&input.description)),
        );
        let exchange = match classify_dispatch(call, UPDATE, exchange) {
            Ok(exchange) => exchange,
            Err(attempt) => return *attempt,
        };
        if exchange.status != 200 {
            if definitely_refused(call, &exchange) {
                return if exchange.status == 404 {
                    success("missing", FunctionDetails::default())
                } else {
                    rejected(UPDATE, exchange.status)
                };
            }
            return retry(
                UPDATE,
                FailureKind::Transport,
                "Lambda update outcome is unknown",
                0.0,
            );
        }
        let body = match exchange.body {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return retry(
                    UPDATE,
                    FailureKind::ResponseTooLarge,
                    "Lambda response exceeded the configured limit",
                    0.0,
                );
            }
            Err(_) => {
                return retry(
                    UPDATE,
                    FailureKind::Transport,
                    "Lambda response was interrupted",
                    0.0,
                );
            }
        };
        let details = serde_json::from_slice(&body)
            .ok()
            .and_then(|document| function(&document))
            .filter(|details| details.name == input.function_name);
        let Some(details) = details else {
            return retry(
                UPDATE,
                FailureKind::Protocol,
                "Lambda returned invalid function JSON",
                0.0,
            );
        };
        if exchange.credentials.includes_secret(&details.name)
            || exchange.credentials.includes_secret(&details.arn)
        {
            return invalid_credentials(call, UPDATE);
        }
        success("updated", details)
    }
}

/// Delete one complete function through a bound client.
pub struct DeleteFunctionOperation(pub(crate) Arc<Client>);

impl Mutation for DeleteFunctionOperation {
    type Input = DeleteFunctionInput;
    type Output = FunctionWriteResult;
    fn definition(&self) -> MutationDefinition {
        DeleteFunction::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        if !valid_name(&input.function_name) {
            return branch(
                DELETE,
                "defect",
                FailureKind::Validation,
                "Lambda function name is invalid",
            );
        }
        let path = format!("{FUNCTIONS}/{}", input.function_name);
        let exchange = self.0.send(call, "DELETE", &path, None);
        let exchange = match classify_dispatch(call, DELETE, exchange) {
            Ok(exchange) => exchange,
            Err(attempt) => return *attempt,
        };
        let refused = definitely_refused(call, &exchange);
        if exchange.status == 204 || (exchange.status == 404 && refused) {
            return success("deleted", FunctionWriteResult { applied: true });
        }
        if refused {
            return rejected(DELETE, exchange.status);
        }
        retry(
            DELETE,
            FailureKind::Transport,
            "Lambda deletion outcome is unknown",
            0.0,
        )
    }
}

/// Build the replacement Step with a named Lambda connection.
pub fn new_update_function_description_step<I>(
    config: MutationStepConfig<I, UpdateFunctionDescriptionOperation>,
) -> Result<MutationStep<I, UpdateFunctionDescriptionOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    MutationStep::new(config)
}

/// Build the deletion Step with a named Lambda connection.
pub fn new_delete_function_step<I>(
    config: MutationStepConfig<I, DeleteFunctionOperation>,
) -> Result<MutationStep<I, DeleteFunctionOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    MutationStep::new(config)
}

fn classify_dispatch<O: Default>(
    call: &Call<'_>,
    operation: &str,
    result: Result<Exchange, DispatchError>,
) -> Result<Exchange, Box<MutationAttempt<O>>> {
    let exchange = match result {
        Ok(exchange) => exchange,
        Err(DispatchError::Credential) => {
            return Err(Box::new(invalid_credentials(call, operation)));
        }
        Err(DispatchError::Request) => {
            return Err(Box::new(retry(
                operation,
                FailureKind::Transport,
                "Lambda request failed",
                0.0,
            )));
        }
    };
    if exchange.status == 429 || (exchange.status == 409 && operation == UPDATE) {
        return Err(Box::new(retry(
            operation,
            FailureKind::RateLimit,
            "Lambda rate limited the request or the function is busy",
            exchange.delay,
        )));
    }
    if exchange.status == 408 || exchange.status >= 500 {
        return Err(Box::new(retry(
            operation,
            FailureKind::Availability,
            "Lambda is temporarily unavailable",
            exchange.delay,
        )));
    }
    Ok(exchange)
}

fn invalid_credentials<O: Default>(call: &Call<'_>, operation: &str) -> MutationAttempt<O> {
    if call.attempt().unwrap_or(1) > 1 {
        retry(
            operation,
            FailureKind::Authentication,
            "Lambda credentials became unavailable after an earlier send",
            0.0,
        )
    } else {
        branch(
            operation,
            "defect",
            FailureKind::Authentication,
            "Lambda credentials are unavailable or invalid",
        )
    }
}

fn definitely_refused(call: &Call<'_>, exchange: &Exchange) -> bool {
    if call.attempt().unwrap_or(1) > 1
        || !matches!(
            exchange.status,
            400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422
        )
    {
        return false;
    }
    let Some(document) = exchange
        .body
        .as_ref()
        .ok()
        .and_then(|body| serde_json::from_slice::<Value>(body).ok())
    else {
        return false;
    };
    document.is_object()
        && string_field(&document, "message").is_some_and(|message| !message.is_empty())
        && string_field(&document, "FunctionArn") == Some("")
}

fn description_json(description: &str) -> Vec<u8> {
    // The SigV4 payload hash covers the same JSON bytes as Go's default encoder.
    serde_json::json!({"Description":description})
        .to_string()
        .replace('&', "\\u0026")
        .replace('<', "\\u003c")
        .replace('>', "\\u003e")
        .replace('\u{2028}', "\\u2028")
        .replace('\u{2029}', "\\u2029")
        .into_bytes()
}

fn success<O>(route: &str, value: O) -> MutationAttempt<O> {
    MutationAttempt::branch(route, value, Receipt::default(), None)
}
fn rejected<O: Default>(operation: &str, status: u16) -> MutationAttempt<O> {
    branch(
        operation,
        "providerRejected",
        FailureKind::ProviderRejection,
        &format!("Lambda rejected HTTP {status}"),
    )
}
fn branch<O: Default>(
    operation: &str,
    route: &str,
    kind: FailureKind,
    message: &str,
) -> MutationAttempt<O> {
    MutationAttempt::branch(
        route,
        O::default(),
        Receipt::default(),
        Some(Failure::new(kind, "amazon-lambda", operation, message)),
    )
}
fn retry<O>(operation: &str, kind: FailureKind, message: &str, seconds: f64) -> MutationAttempt<O> {
    MutationAttempt::retry(
        Failure::new(kind, "amazon-lambda", operation, message),
        seconds,
    )
}
