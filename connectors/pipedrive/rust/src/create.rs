// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::generated_definitions::CreateObject;
use crate::queries::valid_object_type;
use crate::records::{envelope, record, valid_id};
use crate::transport::Rejection;
use crate::writes::{WriteFields, definite_write_refusal, mutation_attempt, retry, write_body};
use crate::{CRMObject, Client};
use dex_connectors_sdk::singledispatch::{DecisionKind, Fence};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;

/// Creates a person, organization, or deal from named field values.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateObjectInput {
    /// Collection name: persons, organizations, or deals.
    pub object_type: String,
    /// Standard fields. Include title for a deal, or name for a person or organization.
    pub fields: WriteFields,
    /// Custom fields, keyed by their 40-character provider key.
    pub custom_fields: WriteFields,
}

/// Creates a record using a checkpoint to limit possible duplicate writes.
pub struct CreateObjectOperation(Arc<Client>);

impl Client {
    /// Bind the bounded record creation operation.
    pub fn create_object(self: &Arc<Self>) -> CreateObjectOperation {
        CreateObjectOperation(self.clone())
    }
}

/// Bind the Pipedrive creation to a Dex Step with the configured branch targets.
pub fn new_create_object_step<Input>(
    config: MutationStepConfig<Input, CreateObjectOperation>,
) -> Result<MutationStep<Input, CreateObjectOperation>, ValidationError> {
    if config.connection.provider != "pipedrive" {
        return Err(ValidationError::new(
            "Pipedrive connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

const OPERATION: &str = "createObject";

impl Mutation for CreateObjectOperation {
    type Input = CreateObjectInput;
    type Output = CRMObject;

    fn definition(&self) -> MutationDefinition {
        CreateObject::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &CreateObjectInput) -> MutationAttempt<CRMObject> {
        let fence = match Fence::new(
            call,
            self.definition().step_defaults.execute_method_timeout,
            call.max_sends(),
        ) {
            Ok(fence) => fence,
            Err(_) => {
                return fail(
                    "defect",
                    FailureKind::LocalDefect,
                    "single-dispatch fence could not be built",
                    Receipt::default(),
                );
            }
        };
        let decision = fence.decide();
        if decision.kind == DecisionKind::FailClosed {
            return checkpoint_retry();
        }
        let earlier = decision.prior_send_upper_bound > 0;
        if matches!(
            decision.kind,
            DecisionKind::ReadBackRequired | DecisionKind::ReadBackThenResendAllowed
        ) {
            if let Some(saved) = decision
                .marker
                .as_ref()
                .filter(|marker| marker.call_id == call.id && !marker.provider_id.is_empty())
            {
                return self.read_back(call, &input.object_type, &saved.provider_id);
            }
            if decision.kind == DecisionKind::ReadBackRequired {
                return uncertain(
                    FailureKind::Transport,
                    "Earlier creates reached the send cap and cannot be confirmed",
                    Receipt::default(),
                );
            }
        }
        let body = match create_body(input) {
            Ok(body) => body,
            Err(message) => {
                return fail(
                    "defect",
                    FailureKind::Validation,
                    message,
                    Receipt::default(),
                );
            }
        };
        let credentials = match self.0.resolve(call) {
            Ok(credentials) => credentials,
            Err(error) => {
                if !earlier && fence.record_not_sent().is_err() {
                    return checkpoint_retry();
                }
                return match error {
                    Rejection::Branch(_, kind, message) if earlier => {
                        uncertain(kind, message, Receipt::default())
                    }
                    error => mutation_attempt(error, OPERATION, Receipt::default()),
                };
            }
        };
        let can_resend = decision.prior_send_upper_bound + 1 < call.max_sends();
        let path = format!("/api/v2/{}", input.object_type);
        let deadline = std::time::Instant::now() + std::time::Duration::from_secs(25);
        let exchange = match fence.dispatch(|fence_deadline| {
            self.0.exchange_once(
                &credentials,
                "POST",
                &path,
                Some(&body),
                fence_deadline.min(deadline),
            )
        }) {
            Err(_) => return checkpoint_retry(),
            Ok(Err(Rejection::NotSent)) => {
                return retry_after_refusal(
                    &fence,
                    FailureKind::Transport,
                    "Pipedrive create was not sent",
                    0.0,
                );
            }
            Ok(Err(Rejection::Retry(kind, message, delay))) => {
                return unknown(can_resend, kind, message, Receipt::default(), delay);
            }
            Ok(Err(Rejection::Branch(_, kind, message))) if earlier => {
                return uncertain(kind, message, Receipt::default());
            }
            Ok(Err(error)) => return mutation_attempt(error, OPERATION, Receipt::default()),
            Ok(Ok(exchange)) => exchange,
        };
        let receipt = exchange.receipt("");
        if exchange.status == 401 && self.0.renew(call, &credentials).is_some() {
            return retry_after_refusal(
                &fence,
                FailureKind::Authentication,
                "Pipedrive OAuth token was renewed",
                0.0,
            );
        }
        let accepted = (200..300).contains(&exchange.status);
        if let Some(error) = exchange.rejection(false) {
            return match error {
                Rejection::Retry(kind, message, delay)
                    if kind == FailureKind::RateLimit || exchange.status == 503 =>
                {
                    retry_after_refusal(&fence, kind, message, delay)
                }
                Rejection::Retry(kind, message, _) if accepted => uncertain(kind, message, receipt),
                Rejection::Retry(kind, message, delay) => {
                    unknown(can_resend, kind, message, receipt, delay)
                }
                Rejection::Branch(_, kind, message) if accepted => {
                    uncertain(kind, message, receipt)
                }
                Rejection::Branch(_, kind, message)
                    if definite_write_refusal(exchange.status, kind) =>
                {
                    if earlier {
                        uncertain(kind, message, receipt)
                    } else if fence.record_can_resend().is_err() {
                        checkpoint_retry()
                    } else {
                        fail("providerRejected", kind, message, receipt)
                    }
                }
                Rejection::Branch(_, kind, message) => {
                    unknown(can_resend, kind, message, receipt, 0.0)
                }
                Rejection::NotSent => retry_after_refusal(
                    &fence,
                    FailureKind::Transport,
                    "Pipedrive create was not sent",
                    0.0,
                ),
            };
        }
        let Some(object) =
            envelope(&exchange.body).and_then(|(data, _)| record(data, &input.object_type, false))
        else {
            return uncertain(
                FailureKind::Protocol,
                "Pipedrive accepted the create but returned an invalid record",
                receipt,
            );
        };
        // The response confirms creation even if the optional checkpoint fails.
        let _ = fence.record_provider_id(&object.id);
        let receipt = exchange.receipt(&object.id);
        MutationAttempt::branch("created", object, receipt, None)
    }
}

impl CreateObjectOperation {
    fn read_back(
        &self,
        call: &Call<'_>,
        object_type: &str,
        id: &str,
    ) -> MutationAttempt<CRMObject> {
        if !valid_object_type(object_type) || !valid_id(id) {
            return uncertain(
                FailureKind::Protocol,
                "The saved record cannot be read back",
                Receipt::default(),
            );
        }
        let path = format!("/api/v2/{object_type}/{id}");
        let exchange = match self.0.get(call, &path) {
            Ok(exchange) => exchange,
            Err(Rejection::Branch(_, kind, message)) => {
                return uncertain(kind, message, Receipt::default());
            }
            Err(error) => return mutation_attempt(error, OPERATION, Receipt::default()),
        };
        let receipt = exchange.receipt(id);
        if let Some(error) = exchange.rejection(true) {
            return match error {
                Rejection::Branch(_, kind, message) => uncertain(kind, message, receipt),
                error => mutation_attempt(error, OPERATION, receipt),
            };
        }
        match envelope(&exchange.body)
            .and_then(|(data, _)| record(data, object_type, false))
            .filter(|object| object.id == id)
        {
            Some(object) => MutationAttempt::branch("created", object, receipt, None),
            None => uncertain(
                FailureKind::Protocol,
                "Pipedrive returned an invalid record during read-back",
                receipt,
            ),
        }
    }
}

fn create_body(input: &CreateObjectInput) -> Result<Vec<u8>, &'static str> {
    if !valid_object_type(&input.object_type) {
        return Err("objectType must be persons, organizations, or deals");
    }
    let name = if input.object_type == "deals" {
        "title"
    } else {
        "name"
    };
    if !input
        .fields
        .get(name)
        .and_then(|value| serde_json::from_str::<String>(value.get()).ok())
        .is_some_and(|text| !text.trim().is_empty())
    {
        return Err("record title or name must be a nonblank string");
    }
    write_body(&input.fields, &input.custom_fields)
}

fn checkpoint_retry() -> MutationAttempt<CRMObject> {
    retry(
        OPERATION,
        FailureKind::Availability,
        "The dispatch checkpoint could not authorize a send or retry",
        0.0,
    )
}

fn retry_after_refusal(
    fence: &Fence<'_>,
    kind: FailureKind,
    message: impl Into<String>,
    delay: f64,
) -> MutationAttempt<CRMObject> {
    if fence.record_can_resend().is_err() {
        return checkpoint_retry();
    }
    retry(OPERATION, kind, message, delay)
}

fn unknown(
    can_resend: bool,
    kind: FailureKind,
    message: impl Into<String>,
    receipt: Receipt,
    delay: f64,
) -> MutationAttempt<CRMObject> {
    if can_resend {
        retry(OPERATION, kind, message, delay)
    } else {
        uncertain(kind, message, receipt)
    }
}

fn fail(
    branch: &'static str,
    kind: FailureKind,
    message: impl Into<String>,
    receipt: Receipt,
) -> MutationAttempt<CRMObject> {
    mutation_attempt(Rejection::branch(branch, kind, message), OPERATION, receipt)
}

fn uncertain(
    kind: FailureKind,
    message: impl Into<String>,
    receipt: Receipt,
) -> MutationAttempt<CRMObject> {
    MutationAttempt::uncertain(
        CRMObject::default(),
        Failure::new(kind, "pipedrive", OPERATION, message),
        receipt,
    )
}
