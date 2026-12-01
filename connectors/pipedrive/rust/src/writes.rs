// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::generated_definitions::UpdateObject;
use crate::queries::{valid_custom_field_key, valid_object_type};
use crate::records::{envelope, record, valid_id};
use crate::transport::Rejection;
use crate::{CRMObject, Client};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::value::RawValue;
use std::{collections::BTreeMap, sync::Arc};

/// Standard or custom provider fields, preserving the full precision of JSON numbers.
pub type WriteFields = BTreeMap<String, Box<RawValue>>;

/// Sets absolute field values on one CRM record.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateObjectInput {
    /// Collection name: persons, organizations, or deals.
    pub object_type: String,
    /// Pipedrive record ID as a positive decimal string.
    pub object_id: String,
    /// Standard fields to set. JSON null clears a nullable field.
    pub fields: WriteFields,
    /// Custom fields to set, keyed by their 40-character provider key.
    pub custom_fields: WriteFields,
}

/// Updates named fields on one record. Retrying applies the same field values.
pub struct UpdateObjectOperation(Arc<Client>);

impl Client {
    /// Bind the record update operation.
    pub fn update_object(self: &Arc<Self>) -> UpdateObjectOperation {
        UpdateObjectOperation(self.clone())
    }
}

/// Bind the Pipedrive update to a Dex Step with the configured branch targets.
pub fn new_update_object_step<Input>(
    config: MutationStepConfig<Input, UpdateObjectOperation>,
) -> Result<MutationStep<Input, UpdateObjectOperation>, ValidationError> {
    if config.connection.provider != "pipedrive" {
        return Err(ValidationError::new(
            "Pipedrive connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

impl Mutation for UpdateObjectOperation {
    type Input = UpdateObjectInput;
    type Output = CRMObject;

    fn definition(&self) -> MutationDefinition {
        UpdateObject::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<CRMObject> {
        const OPERATION: &str = "updateObject";
        let local_defect = |message| {
            mutation_attempt(
                Rejection::branch("defect", FailureKind::Validation, message),
                OPERATION,
                Receipt::default(),
            )
        };
        if !valid_object_type(&input.object_type) || !valid_id(&input.object_id) {
            return local_defect("objectType and a positive decimal objectId are required");
        }
        if input.fields.is_empty() && input.custom_fields.is_empty() {
            return local_defect("at least one field or custom field value is required");
        }
        let body = match write_body(&input.fields, &input.custom_fields) {
            Ok(body) => body,
            Err(message) => return local_defect(message),
        };
        let path = format!("/api/v2/{}/{}", input.object_type, input.object_id);
        let exchange = match self.0.exchange(call, "PATCH", &path, Some(&body)) {
            Ok(exchange) => exchange,
            Err(Rejection::Branch("invalidResponse", kind, message)) => {
                return retry(OPERATION, kind, message, 0.0);
            }
            Err(error) => return mutation_attempt(error, OPERATION, Receipt::default()),
        };
        let receipt = exchange.receipt(&input.object_id);
        if let Some(error) = exchange.rejection(true) {
            return match error {
                Rejection::Branch(_, kind, message)
                    if !definite_write_refusal(exchange.status, kind) =>
                {
                    retry(OPERATION, kind, message, 0.0)
                }
                error => mutation_attempt(error, OPERATION, receipt),
            };
        }
        match envelope(&exchange.body)
            .and_then(|(data, _)| record(data, &input.object_type, false))
            .filter(|object| object.id == input.object_id)
        {
            Some(object) => MutationAttempt::branch("updated", object, receipt, None),
            None => retry(
                OPERATION,
                FailureKind::Protocol,
                "Pipedrive returned an invalid updated record",
                0.0,
            ),
        }
    }
}

pub(crate) fn write_body(
    fields: &WriteFields,
    custom_fields: &WriteFields,
) -> Result<Vec<u8>, &'static str> {
    validate_write_fields(fields, custom_fields)?;
    encode_write_body(fields, custom_fields, None)
}

pub(crate) fn validate_write_fields(
    fields: &WriteFields,
    custom_fields: &WriteFields,
) -> Result<(), &'static str> {
    if fields.len() + custom_fields.len() > 100 {
        return Err("at most 100 field values can be written");
    }
    if fields.keys().any(|field| !valid_standard_field(field)) {
        return Err("a written field name is invalid; put custom fields in customFields");
    }
    if custom_fields
        .keys()
        .any(|field| !valid_custom_field_key(field))
    {
        return Err("a custom field key must be 40 lowercase hexadecimal characters");
    }
    if fields
        .values()
        .chain(custom_fields.values())
        .any(|value| value.get().len() > 65536)
    {
        return Err("a field value exceeds 65536 bytes");
    }
    Ok(())
}

pub(crate) fn encode_write_body<'a>(
    fields: &'a WriteFields,
    custom_fields: &WriteFields,
    identity: Option<(&'a str, &'a RawValue)>,
) -> Result<Vec<u8>, &'static str> {
    let mut body: BTreeMap<&str, &RawValue> = fields
        .iter()
        .map(|(key, value)| (key.as_str(), value.as_ref()))
        .collect();
    if let Some((name, value)) = identity {
        body.insert(name, value);
    }
    let custom = if custom_fields.is_empty() {
        None
    } else {
        Some(
            serde_json::value::to_raw_value(custom_fields)
                .map_err(|_| "could not encode custom fields")?,
        )
    };
    if let Some(custom) = &custom {
        body.insert("custom_fields", custom);
    }
    serde_json::to_vec(&body).map_err(|_| "could not encode Pipedrive request")
}

fn valid_standard_field(field: &str) -> bool {
    let mut characters = field.bytes();
    !matches!(field, "id" | "custom_fields")
        && field.len() <= 64
        && characters.next().is_some_and(|c| c.is_ascii_lowercase())
        && characters.all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == b'_')
}

pub(crate) fn definite_write_refusal(status: u16, kind: FailureKind) -> bool {
    kind == FailureKind::QuotaExhausted
        || matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422)
}

pub(crate) fn retry<T>(
    operation: &str,
    kind: FailureKind,
    message: impl Into<String>,
    delay: f64,
) -> MutationAttempt<T> {
    MutationAttempt::retry(Failure::new(kind, "pipedrive", operation, message), delay)
}

pub(crate) fn mutation_attempt<T: Default>(
    rejection: Rejection,
    operation: &str,
    receipt: Receipt,
) -> MutationAttempt<T> {
    match rejection {
        Rejection::Branch(branch, kind, message) => MutationAttempt::branch(
            branch,
            T::default(),
            receipt,
            Some(Failure::new(kind, "pipedrive", operation, message)),
        ),
        Rejection::Retry(kind, message, delay) => retry(operation, kind, message, delay),
        Rejection::NotSent => retry(
            operation,
            FailureKind::Transport,
            "Pipedrive request was not sent",
            0.0,
        ),
    }
}
