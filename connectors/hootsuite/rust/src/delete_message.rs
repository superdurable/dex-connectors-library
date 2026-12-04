// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, DispatchError,
    generated_definitions::DeleteMessage,
    queries::{numeric_message_id, require_provider},
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::sync::Arc;

const OPERATION: &str = "deleteMessage";

/// Identify an outbound message by its decimal Hootsuite ID.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeleteMessageInput {
    /// Decimal message ID returned by scheduling or listing.
    pub id: String,
}

/// Confirmation that the message was deleted or already absent.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
pub struct DeletedMessage {
    /// Message ID.
    pub id: String,
}

/// Delete one message using a bound Hootsuite connection.
pub struct DeleteMessageOperation(pub(crate) Arc<Client>);

impl Mutation for DeleteMessageOperation {
    type Input = DeleteMessageInput;
    type Output = DeletedMessage;
    fn definition(&self) -> MutationDefinition {
        DeleteMessage::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let failure = |kind, message: &str| Failure::new(kind, "hootsuite", OPERATION, message);
        let branch = |route, kind, message| {
            MutationAttempt::branch(
                route,
                DeletedMessage::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry = |kind, message, delay| MutationAttempt::retry(failure(kind, message), delay);
        if !numeric_message_id(&input.id) {
            return branch(
                "defect",
                FailureKind::Validation,
                "Hootsuite message ID must be decimal",
            );
        }
        let response = match self
            .0
            .send(call, "DELETE", &format!("/v1/messages/{}", input.id))
        {
            Ok(response) => response,
            Err(DispatchError::Credential) => {
                return branch(
                    "defect",
                    FailureKind::Authentication,
                    "Hootsuite connection credentials are unavailable or invalid",
                );
            }
            Err(DispatchError::Request) => {
                return retry(FailureKind::Transport, "Hootsuite request failed", 0.0);
            }
        };
        let status = response.status;
        if status == 429 {
            return retry(
                FailureKind::RateLimit,
                "Hootsuite rate limited the request",
                response.delay,
            );
        }
        if status == 408 || status >= 500 {
            return retry(
                FailureKind::Availability,
                "Hootsuite is temporarily unavailable",
                response.delay,
            );
        }
        let Ok(body) = response.body else {
            return retry(
                FailureKind::Transport,
                "Hootsuite deletion response is incomplete",
                0.0,
            );
        };
        let document = serde_json::from_slice::<Value>(&body).ok();
        if status == 200 {
            let valid = document
                .as_ref()
                .and_then(Value::as_object)
                .is_some_and(|fields| {
                    fields.len() == 1 && fields.get("data").is_some_and(Value::is_object)
                });
            if !valid {
                return retry(
                    FailureKind::Protocol,
                    "Hootsuite deletion response is invalid",
                    0.0,
                );
            }
        } else {
            let refusal = definite_refusal_status(status)
                && document
                    .as_ref()
                    .and_then(Value::as_object)
                    .is_some_and(|fields| {
                        fields.len() == 1
                            && fields.get("errors").and_then(Value::as_array).is_some_and(
                                |errors| {
                                    errors
                                        .first()
                                        .and_then(|error| error.get("code"))
                                        .and_then(Value::as_i64)
                                        .is_some_and(|code| code != 0)
                                        && errors.iter().all(|error| {
                                            error.is_null()
                                                || error.as_object().is_some_and(|error| {
                                                    error.get("code").is_none_or(|value| {
                                                        value.is_null() || value.is_i64()
                                                    })
                                                })
                                        })
                                },
                            )
                    });
            if !refusal {
                return retry(
                    FailureKind::Availability,
                    "Hootsuite deletion outcome is unknown",
                    response.delay,
                );
            }
            if status != 404 {
                return MutationAttempt::branch(
                    "providerRejected",
                    DeletedMessage::default(),
                    Receipt::default(),
                    Some(failure(
                        FailureKind::ProviderRejection,
                        &format!("Hootsuite rejected HTTP {status}"),
                    )),
                );
            }
        }
        MutationAttempt::branch(
            "deleted",
            DeletedMessage {
                id: input.id.clone(),
            },
            Receipt::default(),
            None,
        )
    }
}

/// Build the deletion Step using a named Hootsuite connection.
pub fn new_delete_message_step<I>(
    config: MutationStepConfig<I, DeleteMessageOperation>,
) -> Result<MutationStep<I, DeleteMessageOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    MutationStep::new(config)
}

pub(crate) fn definite_refusal_status(status: u16) -> bool {
    matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422)
}
