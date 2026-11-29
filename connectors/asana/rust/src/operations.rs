// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields, task::*};
use dex_connectors_sdk::{
    self as sdk, Call, CredentialError, Failure, FailureKind, Query, QueryAttempt, QueryDefinition,
    QueryStep, QueryStepConfig, Receipt, Rfc3339NanoTimestamp, ValidationError,
    projectconfig::ProjectConfigError, providerhttp,
};
use std::{collections::BTreeMap, sync::Arc, time::SystemTime};

/// Read a task with its notes, workspace and custom fields.
pub struct GetTaskOperation(pub(crate) Arc<Client>);
impl Query for GetTaskOperation {
    type Input = GetTaskInput;
    type Output = Task;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetTask::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let id = input.task_id.trim();
        let path = valid_gid(id).then(|| {
            format!(
                "/tasks/{id}?{}",
                encode_query(BTreeMap::from([("opt_fields", detail_fields())]))
            )
        });
        self.0
            .read_task_resource(call, "getTask", "found", id, path, task_detail)
    }
}
/// Bind the getTask query to the configured Asana connection and branch targets.
pub fn new_get_task_step<I>(
    config: QueryStepConfig<I, GetTaskOperation>,
) -> Result<QueryStep<I, GetTaskOperation>, ValidationError> {
    if config.connection.provider != "asana" {
        return Err(ValidationError::new("Asana connection provider differs"));
    }
    QueryStep::new(config)
}

/// Read one page of tasks in a project or section.
pub struct ListTasksOperation(pub(crate) Arc<Client>);
impl Query for ListTasksOperation {
    type Input = ListTasksInput;
    type Output = ListTasksOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListTasks::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0
            .read_task_resource(call, "listTasks", "listed", "", list_path(input), task_page)
    }
}
/// Bind the listTasks query to the configured Asana connection and branch targets.
pub fn new_list_tasks_step<I>(
    config: QueryStepConfig<I, ListTasksOperation>,
) -> Result<QueryStep<I, ListTasksOperation>, ValidationError> {
    if config.connection.provider != "asana" {
        return Err(ValidationError::new("Asana connection provider differs"));
    }
    QueryStep::new(config)
}

fn list_path(input: &ListTasksInput) -> Option<String> {
    let (project, section) = (input.project_id.trim(), input.section_id.trim());
    let selector = match (project, section) {
        (id, "") if valid_gid(id) => ("project", id),
        ("", id) if valid_gid(id) => ("section", id),
        _ => return None,
    };
    let limit = match input.page_size {
        0 => 50,
        1..=100 => input.page_size,
        _ => return None,
    };
    let mut query = BTreeMap::from([
        (selector.0, selector.1.to_owned()),
        ("limit", limit.to_string()),
        ("opt_fields", SUMMARY_FIELDS.to_owned()),
    ]);
    match (&input.completed_since, input.is_incomplete_only) {
        (Some(_), true) => return None,
        (Some(time), false) => {
            query.insert("completed_since", whole_seconds(time));
        }
        (None, true) => {
            query.insert("completed_since", "now".into());
        }
        _ => (),
    }
    if let Some(time) = &input.modified_since {
        query.insert("modified_since", whole_seconds(time));
    }
    let offset = input.offset.trim();
    if !valid_offset(offset) {
        return None;
    }
    if !offset.is_empty() {
        query.insert("offset", offset.to_owned());
    }
    Some(format!("/tasks?{}", encode_query(query)))
}

fn whole_seconds(value: &Rfc3339NanoTimestamp) -> String {
    let utc = value.to_utc();
    match utc.as_wire_str().split_once('.') {
        Some((seconds, _)) => format!("{seconds}Z"),
        None => utc.to_string(),
    }
}

pub(super) fn encode_query(fields: BTreeMap<&str, String>) -> String {
    form_urlencoded::Serializer::new(String::new())
        .extend_pairs(fields)
        .finish()
        .replace('*', "%2A")
        .replace("%7E", "~")
}

impl Client {
    fn read_task_resource<O: Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        success: &str,
        object_id: &str,
        path: Option<String>,
        decode: fn(&ProviderFields) -> Option<O>,
    ) -> QueryAttempt<O> {
        let failure = |kind, message| Failure::new(kind, "asana", operation, message);
        let failed = |branch, kind, message, receipt| {
            QueryAttempt::branch(branch, O::default(), receipt, Some(failure(kind, message)))
        };
        let retry = |kind, delay| {
            QueryAttempt::retry(failure(kind, "Asana task read must be retried"), delay)
        };
        let Some(path) = path else {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid Asana task selector or page filter",
                Receipt::default(),
            );
        };
        let token = match self.credentials.resolve(call) {
            Ok(token)
                if !token.reveal().is_empty()
                    && providerhttp::is_header_safe_credential(token.reveal()) =>
            {
                token
            }
            Err(error) if !terminal_credential(&error) => {
                return retry(FailureKind::Availability, 0.0);
            }
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Asana credential unavailable or unsafe",
                    Receipt::default(),
                );
            }
        };
        let request =
            providerhttp::ProviderHttpRequest::new("GET", format!("{}{path}", self.endpoint))
                .header("Authorization", format!("Bearer {}", token.reveal()))
                .header("Accept", "application/json");
        let mut response = match self.http.send_traced(&request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Transport, 0.0),
        };
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let receipt = Receipt {
            call_id: call.id.clone(),
            idempotency_key: call.idempotency_key.clone(),
            provider: "asana".into(),
            provider_object_id: object_id.into(),
            observed_at: Rfc3339NanoTimestamp::now_utc(),
            ..Receipt::default()
        };
        match status {
            200..=299 => (),
            404 => {
                return failed(
                    "notFound",
                    FailureKind::NotFound,
                    "Asana task or project is missing or inaccessible",
                    receipt,
                );
            }
            429 => return retry(FailureKind::RateLimit, delay),
            408 | 500.. => return retry(FailureKind::Availability, delay),
            400..=499 => {
                let kind = match status {
                    400 => FailureKind::Validation,
                    401 => FailureKind::Authentication,
                    402 | 403 => FailureKind::Authorization,
                    409 => FailureKind::Conflict,
                    _ => FailureKind::ProviderRejection,
                };
                return failed(
                    "providerRejected",
                    kind,
                    "Asana rejected the task read",
                    receipt,
                );
            }
            _ => {
                return failed(
                    "invalidResponse",
                    FailureKind::Protocol,
                    "Unexpected Asana HTTP status",
                    receipt,
                );
            }
        }
        let bytes = match providerhttp::read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Asana response exceeds the configured limit",
                    receipt,
                );
            }
            Err(_) => return retry(FailureKind::Transport, 0.0),
        };
        if !bytes
            .windows(token.reveal().len())
            .any(|part| part == token.reveal().as_bytes())
            && let Some(output) =
                serde_json::from_str::<ProviderFields>(&String::from_utf8_lossy(&bytes))
                    .ok()
                    .as_ref()
                    .and_then(decode)
        {
            return QueryAttempt::branch(success, output, receipt, None);
        }
        failed(
            "invalidResponse",
            FailureKind::Protocol,
            "Invalid Asana task response",
            receipt,
        )
    }
}

pub(super) fn terminal_credential(error: &CredentialError) -> bool {
    if sdk::is_reauthorization_required(error.as_ref()) {
        return true;
    }
    let mut cause = Some(error.as_ref() as &(dyn std::error::Error + 'static));
    for _ in 0..32 {
        let Some(current) = cause else {
            break;
        };
        match current.downcast_ref::<ProjectConfigError>() {
            Some(
                ProjectConfigError::ObjectNotFound
                | ProjectConfigError::BrokerRejected(_)
                | ProjectConfigError::ConnectionNotSelected,
            ) => return true,
            Some(ProjectConfigError::Invalid(reason))
                if matches!(
                    reason.as_str(),
                    "project credential decoding failed"
                        | "shared project credential decoding failed"
                ) =>
            {
                return true;
            }
            _ => cause = current.source(),
        }
    }
    false
}
