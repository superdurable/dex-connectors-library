// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client,
    coql::{is_api_name, is_record_id, parse_record_time},
    generated_definitions::{UpdateRecord, UpsertRecord},
    transport::{ErrorSummary, PROVIDER, Response, error_object, failure, rejected},
};
use dex_connectors_sdk::{
    Call, CallId, FailureKind, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition,
    MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::{collections::BTreeMap, sync::Arc};

/// Create or update a record by the specified duplicate-check fields.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpsertRecordInput {
    /// Zoho CRM module API name, such as Contacts.
    pub module: String,
    /// One to three distinct field API names, each with a nonempty value in fields.
    pub duplicate_check_fields: Vec<String>,
    /// One to 200 fields by API name. An explicit null clears a field. The record ID is reserved.
    pub fields: BTreeMap<String, Value>,
    /// Automations to run: workflow, approval, or blueprint. Empty retains the provider default.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub triggers: Vec<String>,
    /// Disable automations. The triggers list must be empty when this is set.
    #[serde(skip_serializing_if = "is_false")]
    pub should_skip_automation: bool,
}

/// Set absolute field values on an existing record, leaving other fields unchanged.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateRecordInput {
    /// Zoho CRM module API name, such as Deals.
    pub module: String,
    /// Numeric Zoho CRM record ID.
    pub record_id: String,
    /// One to 200 fields by API name. An explicit null clears a field. The record ID is reserved.
    pub fields: BTreeMap<String, Value>,
    /// Automations to run: workflow, approval, or blueprint. Empty retains the provider default.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub triggers: Vec<String>,
    /// Disable automations. The triggers list must be empty when this is set.
    #[serde(skip_serializing_if = "is_false")]
    pub should_skip_automation: bool,
}

fn is_false(value: &bool) -> bool {
    !value
}

/// The result of a Zoho CRM upsert.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpsertRecordOutput {
    /// Zoho CRM module API name.
    pub module: String,
    /// Confirmed record ID.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub id: String,
    /// Whether the answering request inserted the record. An earlier attempt may have inserted it.
    #[serde(skip_serializing_if = "is_false")]
    pub is_created: bool,
    /// The duplicate-check field that matched, when returned.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub duplicate_field: String,
    /// RFC 3339 creation time, when returned.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub created_at: String,
    /// RFC 3339 modification time, when returned.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub modified_at: String,
    /// Machine-readable provider errors for a rejected write.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub provider_errors: Vec<ProviderError>,
}

/// The result of a Zoho CRM update.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateRecordOutput {
    /// Zoho CRM module API name.
    pub module: String,
    /// Confirmed record ID.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub id: String,
    /// RFC 3339 modification time, when returned.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub modified_at: String,
    /// Machine-readable provider errors for a rejected write.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub provider_errors: Vec<ProviderError>,
}

/// One machine-readable Zoho CRM error with no provider message text.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ProviderError {
    /// Zoho CRM error code.
    pub code: String,
    /// Field API name, when supplied.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub field: String,
    /// ID of the conflicting record, when supplied.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub duplicate_record_id: String,
}

impl Client {
    /// Bind an upsert that converges on the record matching the selected duplicate-check fields.
    pub fn upsert_record(self: &Arc<Self>) -> UpsertRecordOperation {
        UpsertRecordOperation(self.clone())
    }

    /// Bind an absolute field update for one record.
    pub fn update_record(self: &Arc<Self>) -> UpdateRecordOperation {
        UpdateRecordOperation(self.clone())
    }
}

/// A repeat-safe upsert. The provider can run the selected automations on every send.
pub struct UpsertRecordOperation(Arc<Client>);

impl Mutation for UpsertRecordOperation {
    type Input = UpsertRecordInput;
    type Output = UpsertRecordOutput;

    fn definition(&self) -> MutationDefinition {
        UpsertRecord::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        if !valid_write_fields(&input.module, &input.fields)
            || !valid_duplicate_fields(&input.duplicate_check_fields, &input.fields)
        {
            return invalid_input("upsertRecord");
        }
        let Ok(trigger) = render_triggers(&input.triggers, input.should_skip_automation) else {
            return invalid_input("upsertRecord");
        };
        let payload = WritePayload {
            data: [&input.fields],
            duplicate_check_fields: Some(&input.duplicate_check_fields),
            trigger,
        };
        let response = self.0.exchange_with_duplicate_retry(
            call,
            "POST",
            &format!("/{}/upsert", input.module),
            Some(payload.encode().as_bytes()),
            true,
        );
        finish_write(call, response, None, |outcome| {
            let mut output = UpsertRecordOutput {
                module: input.module.clone(),
                ..Default::default()
            };
            match outcome {
                Ok(record) => {
                    output.id = record.id;
                    output.is_created = record.action == "insert";
                    output.duplicate_field = record.duplicate_field;
                    output.created_at = record.created_at;
                    output.modified_at = record.modified_at;
                }
                Err(provider_errors) => output.provider_errors = provider_errors,
            }
            output
        })
    }
}

/// A repeat-safe update. A repeat can overwrite concurrent changes to the supplied fields.
pub struct UpdateRecordOperation(Arc<Client>);

impl Mutation for UpdateRecordOperation {
    type Input = UpdateRecordInput;
    type Output = UpdateRecordOutput;

    fn definition(&self) -> MutationDefinition {
        UpdateRecord::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        if !is_record_id(&input.record_id) || !valid_write_fields(&input.module, &input.fields) {
            return invalid_input("updateRecord");
        }
        let Ok(trigger) = render_triggers(&input.triggers, input.should_skip_automation) else {
            return invalid_input("updateRecord");
        };
        let payload = WritePayload {
            data: [&input.fields],
            duplicate_check_fields: None,
            trigger,
        };
        let response = self.0.exchange(
            call,
            "PUT",
            &format!("/{}/{}", input.module, input.record_id),
            Some(payload.encode().as_bytes()),
        );
        finish_write(call, response, Some(&input.record_id), |outcome| {
            let mut output = UpdateRecordOutput {
                module: input.module.clone(),
                ..Default::default()
            };
            match outcome {
                Ok(record) => {
                    output.id = record.id;
                    output.modified_at = record.modified_at;
                }
                Err(provider_errors) => output.provider_errors = provider_errors,
            }
            output
        })
    }
}

/// Build an upsert Step for a named Zoho CRM connection.
pub fn new_upsert_record_step<I>(
    config: MutationStepConfig<I, UpsertRecordOperation>,
) -> Result<MutationStep<I, UpsertRecordOperation>, ValidationError> {
    if config.connection.provider != PROVIDER {
        return Err(ValidationError::new("Zoho CRM connection provider differs"));
    }
    MutationStep::new(config)
}

/// Build an absolute update Step for a named Zoho CRM connection.
pub fn new_update_record_step<I>(
    config: MutationStepConfig<I, UpdateRecordOperation>,
) -> Result<MutationStep<I, UpdateRecordOperation>, ValidationError> {
    if config.connection.provider != PROVIDER {
        return Err(ValidationError::new("Zoho CRM connection provider differs"));
    }
    MutationStep::new(config)
}

#[derive(Serialize)]
struct WritePayload<'a> {
    data: [&'a BTreeMap<String, Value>; 1],
    #[serde(skip_serializing_if = "Option::is_none")]
    duplicate_check_fields: Option<&'a [String]>,
    #[serde(skip_serializing_if = "Option::is_none")]
    trigger: Option<&'a [String]>,
}

impl WritePayload<'_> {
    fn encode(&self) -> String {
        serde_json::to_string(self).expect("Zoho CRM payload contains only JSON values")
    }
}

fn valid_write_fields(module: &str, fields: &BTreeMap<String, Value>) -> bool {
    is_api_name(module)
        && (1..=200).contains(&fields.len())
        && fields
            .keys()
            .all(|name| is_api_name(name) && !name.eq_ignore_ascii_case("id"))
}

fn valid_duplicate_fields(names: &[String], fields: &BTreeMap<String, Value>) -> bool {
    (1..=3).contains(&names.len())
        && names.iter().enumerate().all(|(index, name)| {
            is_api_name(name)
                && !names[..index].contains(name)
                && fields.get(name).is_some_and(|value| match value {
                    Value::Null => false,
                    Value::String(text) => !text.trim().is_empty(),
                    Value::Array(items) => !items.is_empty(),
                    Value::Object(items) => !items.is_empty(),
                    _ => true,
                })
        })
}

fn render_triggers(triggers: &[String], skip: bool) -> Result<Option<&[String]>, ValidationError> {
    if !skip && triggers.is_empty() {
        return Ok(None);
    }
    if (skip && !triggers.is_empty())
        || triggers.iter().enumerate().any(|(index, trigger)| {
            !matches!(trigger.as_str(), "workflow" | "approval" | "blueprint")
                || triggers[..index].contains(trigger)
        })
    {
        return Err(ValidationError::new("Invalid Zoho CRM automations"));
    }
    Ok(Some(triggers))
}

fn invalid_input<O: Default>(operation: &str) -> MutationAttempt<O> {
    MutationAttempt::branch(
        "defect",
        O::default(),
        Receipt::default(),
        Some(failure(
            operation,
            FailureKind::Validation,
            "Invalid Zoho CRM write input",
        )),
    )
}

fn finish_write<O: Default>(
    call: &Call<'_>,
    response: Response,
    record_id: Option<&str>,
    project: impl FnOnce(Result<WrittenRecord, Vec<ProviderError>>) -> O,
) -> MutationAttempt<O> {
    let operation = if record_id.is_some() {
        "updateRecord"
    } else {
        "upsertRecord"
    };
    let retry = |kind, delay| {
        MutationAttempt::retry(
            failure(operation, kind, "Zoho CRM write outcome is unconfirmed"),
            delay,
        )
    };
    let (summary, kind) = match response.failure {
        Some(kind) if matches!(response.route, "" | "invalidResponse") => {
            return retry(kind, response.retry_after);
        }
        Some(kind) if response.status == 0 => {
            return MutationAttempt::branch(
                response.route,
                O::default(),
                Receipt::default(),
                Some(failure(
                    operation,
                    kind,
                    "Zoho CRM connection is unavailable",
                )),
            );
        }
        Some(kind) => (&response.error, kind),
        None => {
            return match decode_write(&response.body) {
                Some(Ok(record)) if record_id.is_none_or(|id| id == record.id) => {
                    let receipt = response.receipt(call, &record.id);
                    let branch = if record_id.is_some() {
                        "updated"
                    } else {
                        "upserted"
                    };
                    MutationAttempt::branch(branch, project(Ok(record)), receipt, None)
                }
                Some(Err(summary)) => {
                    let kind = rejected(response.status, &summary);
                    reject_write(
                        call, &response, record_id, operation, &summary, kind, project,
                    )
                }
                _ => retry(FailureKind::Protocol, 0.0),
            };
        }
    };
    if !matches!(
        response.status,
        400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422
    ) {
        return retry(FailureKind::Availability, response.retry_after);
    }
    reject_write(
        call, &response, record_id, operation, summary, kind, project,
    )
}

fn reject_write<O>(
    call: &Call<'_>,
    response: &Response,
    record_id: Option<&str>,
    operation: &str,
    summary: &ErrorSummary,
    kind: FailureKind,
    project: impl FnOnce(Result<WrittenRecord, Vec<ProviderError>>) -> O,
) -> MutationAttempt<O> {
    let branch = match summary.code.as_str() {
        "DUPLICATE_DATA" => "conflict",
        _ if record_id.is_some() && summary.is_invalid_record_id() => "notFound",
        "OAUTH_SCOPE_MISMATCH"
        | "NO_PERMISSION"
        | "AUTHORIZATION_FAILED"
        | "INVALID_MODULE"
        | "NOT_SUPPORTED"
        | "INVALID_URL_PATTERN"
        | "INVALID_REQUEST_METHOD" => "providerRejected",
        _ if response.status >= 300 && !matches!(response.status, 400 | 422) => "providerRejected",
        _ => "recordRejected",
    };
    let errors = if summary.code.is_empty() {
        Vec::new()
    } else {
        vec![ProviderError {
            code: summary.code.clone(),
            field: summary.field.clone(),
            duplicate_record_id: summary.duplicate_record_id.clone(),
        }]
    };
    MutationAttempt::branch(
        branch,
        project(Err(errors)),
        response.receipt(call, record_id.unwrap_or_default()),
        Some(failure(operation, kind, "Zoho CRM refused the write")),
    )
}

struct WrittenRecord {
    action: String,
    id: String,
    duplicate_field: String,
    created_at: String,
    modified_at: String,
}

fn decode_write(body: &[u8]) -> Option<Result<WrittenRecord, ErrorSummary>> {
    let document: Value = serde_json::from_slice(body).ok()?;
    let [record] = document["data"].as_array()?.as_slice() else {
        return None;
    };
    if record["status"] == "error" {
        return Some(Err(error_object(record).unwrap_or_default()));
    }
    if record["code"] != "SUCCESS" {
        return None;
    }
    let details = &record["details"];
    let id = details["id"].as_str().filter(|id| is_record_id(id))?;
    let action = optional_text(&record["action"])?;
    let created_time = optional_text(&details["Created_Time"])?;
    let modified_time = optional_text(&details["Modified_Time"])?;
    let duplicate_field = record["duplicate_field"]
        .as_str()
        .filter(|name| is_api_name(name));
    Some(Ok(WrittenRecord {
        action: action.into(),
        id: id.into(),
        duplicate_field: duplicate_field.unwrap_or_default().into(),
        created_at: format_write_time(created_time),
        modified_at: format_write_time(modified_time),
    }))
}

fn optional_text(value: &Value) -> Option<&str> {
    if value.is_null() {
        Some("")
    } else {
        value.as_str()
    }
}

fn format_write_time(value: &str) -> String {
    parse_record_time(value).map_or_else(String::new, |time| {
        let mut formatted = time.format("%Y-%m-%dT%H:%M:%S%.f").to_string();
        if formatted.contains('.') {
            formatted.truncate(formatted.trim_end_matches('0').len());
        }
        if time.offset().local_minus_utc() == 0 {
            formatted.push('Z');
        } else {
            formatted.push_str(&time.format("%:z").to_string());
        }
        formatted
    })
}
