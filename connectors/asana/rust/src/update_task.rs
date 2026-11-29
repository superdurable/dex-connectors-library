// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, CustomFieldValueInput, UpdateTaskInput, UpdateTaskOutput, generated_definitions,
    operations::{encode_query, terminal_credential},
    provider_fields::ProviderFields,
    task::{detail_fields, task_detail, valid_gid},
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, Rfc3339NanoTimestamp,
    ValidationError, providerhttp,
};
use serde_json::{Map, Value, json};
use std::{
    collections::BTreeMap,
    sync::Arc,
    time::{Duration, Instant, SystemTime},
};

/// Move a task or set its fields to absolute values. Dex can safely repeat the entire update.
pub struct UpdateTaskOperation(pub(crate) Arc<Client>);

impl Mutation for UpdateTaskOperation {
    type Input = UpdateTaskInput;
    type Output = UpdateTaskOutput;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateTask::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &UpdateTaskInput) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(
        &self,
        call: &Call<'_>,
        input: &UpdateTaskInput,
    ) -> MutationAttempt<UpdateTaskOutput> {
        let mut output = UpdateTaskOutput {
            task_id: input.task_id.trim().to_owned(),
            ..Default::default()
        };
        let section = input.section_id.trim();
        let Some(fields) = update_fields(input) else {
            return MutationAttempt::branch(
                "defect",
                output,
                Receipt::default(),
                Some(failure(
                    FailureKind::Validation,
                    "Invalid Asana task update",
                )),
            );
        };
        let deadline = Instant::now() + Duration::from_secs(25);
        let token = match self.0.credentials.resolve(call) {
            Ok(token)
                if !token.reveal().is_empty()
                    && providerhttp::is_header_safe_credential(token.reveal()) =>
            {
                token
            }
            Err(error) if !terminal_credential(&error) => {
                return MutationAttempt::retry(
                    failure(
                        FailureKind::Availability,
                        "Asana credentials are temporarily unavailable",
                    ),
                    0.0,
                );
            }
            _ => {
                return MutationAttempt::branch(
                    "defect",
                    output,
                    Receipt::default(),
                    Some(failure(
                        FailureKind::Authentication,
                        "Asana credential is unavailable or unsafe",
                    )),
                );
            }
        };
        let receipt = Receipt {
            call_id: call.id.clone(),
            idempotency_key: call.idempotency_key.clone(),
            provider: "asana".into(),
            provider_object_id: output.task_id.clone(),
            observed_at: Rfc3339NanoTimestamp::now_utc(),
            ..Default::default()
        };
        if !section.is_empty() {
            let path = format!("/sections/{section}/addTask");
            if let Err(outcome) = self.0.exchange_update(
                "POST",
                &path,
                Some(json!({"data":{"task":output.task_id}})),
                token.reveal(),
                deadline,
            ) {
                return outcome.attempt(output, receipt);
            }
            output.is_moved_to_section = true;
        }
        let query = encode_query(BTreeMap::from([("opt_fields", detail_fields())]));
        let path = format!("/tasks/{}?{query}", output.task_id);
        let is_read_back = fields.is_empty();
        let response = if is_read_back {
            self.0
                .exchange_update("GET", &path, None, token.reveal(), deadline)
        } else {
            self.0.exchange_update(
                "PUT",
                &path,
                Some(json!({"data":fields})),
                token.reveal(),
                deadline,
            )
        };
        let body = match response {
            Ok(body) => body,
            Err(outcome) => return outcome.attempt(output, receipt),
        };
        let task = serde_json::from_str::<ProviderFields>(&String::from_utf8_lossy(&body))
            .ok()
            .as_ref()
            .and_then(task_detail);
        match task {
            Some(task) if is_read_back || task.id == output.task_id => {
                output.task = Some(task);
                MutationAttempt::branch("updated", output, receipt, None)
            }
            _ => MutationAttempt::retry(
                failure(
                    FailureKind::Protocol,
                    "Asana returned an invalid task after the update",
                ),
                0.0,
            ),
        }
    }
}

/// Bind the updateTask Mutation to a named Asana connection and its branch targets.
pub fn new_update_task_step<I>(
    config: MutationStepConfig<I, UpdateTaskOperation>,
) -> Result<MutationStep<I, UpdateTaskOperation>, ValidationError> {
    if config.connection.provider != "asana" {
        return Err(ValidationError::new("Asana connection provider differs"));
    }
    MutationStep::new(config)
}

enum UpdateFailure {
    Retry(FailureKind, f64),
    Branch(&'static str, FailureKind),
}

impl UpdateFailure {
    fn attempt(
        self,
        output: UpdateTaskOutput,
        receipt: Receipt,
    ) -> MutationAttempt<UpdateTaskOutput> {
        match self {
            Self::Retry(kind, delay) => {
                MutationAttempt::retry(failure(kind, "Asana task update must be retried"), delay)
            }
            Self::Branch(branch, kind) => MutationAttempt::branch(
                branch,
                output,
                receipt,
                Some(failure(kind, "Asana rejected the task update")),
            ),
        }
    }
}

impl Client {
    fn exchange_update(
        &self,
        method: &str,
        path: &str,
        body: Option<Value>,
        token: &str,
        deadline: Instant,
    ) -> Result<Vec<u8>, UpdateFailure> {
        use UpdateFailure::{Branch, Retry};
        let mut request =
            providerhttp::ProviderHttpRequest::new(method, format!("{}{path}", self.endpoint))
                .header("Accept", "application/json")
                .header("Authorization", format!("Bearer {token}"));
        if let Some(body) = body {
            request = request
                .header("Content-Type", "application/json")
                .body(body.to_string().into_bytes());
        }
        let mut response = self
            .http
            .send_traced_before(&request, deadline)
            .map_err(|_| Retry(FailureKind::Transport, 0.0))?;
        let status = response.status();
        let success = (200..300).contains(&status);
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let limit = if success {
            self.max_response_bytes
        } else {
            providerhttp::MAX_ERROR_BODY_BYTES
        };
        let body = providerhttp::read_bounded_body(&mut response, limit);
        if success {
            let bytes = body.map_err(|error| match error {
                providerhttp::ProviderHttpError::BodyTooLarge(_) => {
                    Retry(FailureKind::ResponseTooLarge, 0.0)
                }
                _ => Retry(FailureKind::Transport, 0.0),
            })?;
            if bytes
                .windows(token.len())
                .any(|part| part == token.as_bytes())
            {
                return Err(Retry(FailureKind::Protocol, 0.0));
            }
            return Ok(bytes);
        }
        if status == 429 {
            return Err(Retry(FailureKind::RateLimit, delay));
        }
        if method != "GET" && body.is_err() {
            return Err(Retry(FailureKind::Availability, delay));
        }
        if status == 404 {
            return Err(Branch("notFound", FailureKind::NotFound));
        }
        let refused = if method == "GET" {
            (400..500).contains(&status) && status != 408
        } else {
            matches!(status, 400 | 401 | 403 | 411 | 413 | 414 | 415 | 422)
        };
        if refused {
            let kind = match status {
                400 => FailureKind::Validation,
                401 => FailureKind::Authentication,
                402 | 403 => FailureKind::Authorization,
                409 => FailureKind::Conflict,
                _ => FailureKind::ProviderRejection,
            };
            return Err(Branch("providerRejected", kind));
        }
        if method == "GET" && status < 500 && status != 408 {
            return Err(Retry(FailureKind::Protocol, 0.0));
        }
        Err(Retry(FailureKind::Availability, delay))
    }
}

fn update_fields(input: &UpdateTaskInput) -> Option<Map<String, Value>> {
    let section = input.section_id.trim();
    if !valid_gid(input.task_id.trim())
        || (!section.is_empty() && !valid_gid(section))
        || input.custom_fields.len() > 20
    {
        return None;
    }
    let mut fields = Map::new();
    if let Some(completed) = input.is_completed {
        fields.insert("completed".into(), json!(completed));
    }
    if let Some(value) = &input.assignee_id {
        let id = value.trim();
        if !id.is_empty() && id != "me" && !valid_gid(id) && !valid_email(id) {
            return None;
        }
        fields.insert(
            "assignee".into(),
            if id.is_empty() {
                Value::Null
            } else {
                json!(id)
            },
        );
    }
    if let Some(value) = &input.due_on {
        let date = value.trim();
        if !date.is_empty() {
            Rfc3339NanoTimestamp::from_wire(&format!("{date}T00:00:00Z")).ok()?;
        }
        fields.insert(
            "due_on".into(),
            if date.is_empty() {
                Value::Null
            } else {
                json!(date)
            },
        );
    }
    if !input.custom_fields.is_empty() {
        let mut values = Map::new();
        for custom in &input.custom_fields {
            let id = custom.custom_field_id.trim();
            if !valid_gid(id) || values.contains_key(id) {
                return None;
            }
            values.insert(id.into(), custom_value(custom)?);
        }
        fields.insert("custom_fields".into(), Value::Object(values));
    }
    (!section.is_empty() || !fields.is_empty()).then_some(fields)
}

fn valid_email(email: &str) -> bool {
    let Some((local, domain)) = email.split_once('@') else {
        return false;
    };
    email.len() <= 254
        && !local.is_empty()
        && !domain.contains('@')
        && !email
            .bytes()
            .any(|c| matches!(c, b' ' | b'\t' | b'\n' | b'\r' | 0x0c))
        && domain
            .match_indices('.')
            .any(|(index, _)| index > 0 && index + 1 < domain.len())
}

fn custom_value(field: &CustomFieldValueInput) -> Option<Value> {
    match (
        &field.text,
        field.number,
        field.enum_option_id.trim(),
        &field.multi_enum_option_ids,
    ) {
        (Some(text), None, "", None)
            if text.chars().count() <= 65536
                && !text
                    .chars()
                    .any(|c| (c < ' ' && !matches!(c, '\t' | '\r' | '\n')) || c == '\u{7f}') =>
        {
            Some(json!(text))
        }
        (None, Some(number), "", None) if number.is_finite() => Some(json!(number)),
        (None, None, id, None) if valid_gid(id) => Some(json!(id)),
        (None, None, "", Some(options)) if options.len() <= 50 => {
            let options = options.iter().map(|s| s.trim()).collect::<Vec<_>>();
            options
                .iter()
                .all(|id| valid_gid(id))
                .then(|| json!(options))
        }
        _ => None,
    }
}

fn failure(kind: FailureKind, message: &str) -> Failure {
    Failure::new(kind, "asana", "updateTask", message)
}
