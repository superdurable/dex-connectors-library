// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{collections::BTreeSet, sync::Arc, time::SystemTime};
/// Read one task by its immutable ID.
pub struct GetTaskOperation(pub(crate) Arc<Client>);
impl Query for GetTaskOperation {
    type Input = GetTaskInput;
    type Output = Task;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetTask::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path = valid_id(&input.task_id).then(|| format!("/tasks/{}", input.task_id));
        self.0.query(call, "getTask", path, true, "found", |wire| {
            decode_task(wire).filter(|task| task.id == input.task_id)
        })
    }
}
/// Bind the getTask Query and its typed branch targets to a Todoist Step.
pub fn new_get_task_step<I>(
    config: QueryStepConfig<I, GetTaskOperation>,
) -> Result<QueryStep<I, GetTaskOperation>, ValidationError> {
    if config.connection.provider != "todoist" {
        return Err(ValidationError::new("Todoist provider differs"));
    }
    QueryStep::new(config)
}
/// Read one page of task summaries.
pub struct ListTasksOperation(pub(crate) Arc<Client>);
impl Query for ListTasksOperation {
    type Input = ListTasksInput;
    type Output = TaskPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListTasks::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path = list_path(input);
        self.0
            .query(call, "listTasks", path, false, "listed", |wire| {
                decode_page(wire, input)
            })
    }
}
/// Bind the listTasks Query and its typed branch targets to a Todoist Step.
pub fn new_list_tasks_step<I>(
    config: QueryStepConfig<I, ListTasksOperation>,
) -> Result<QueryStep<I, ListTasksOperation>, ValidationError> {
    if config.connection.provider != "todoist" {
        return Err(ValidationError::new("Todoist provider differs"));
    }
    QueryStep::new(config)
}
impl Client {
    fn query<O: Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        path: Option<String>,
        has_not_found: bool,
        success: &str,
        decode: impl FnOnce(&ProviderFields) -> Option<O>,
    ) -> QueryAttempt<O> {
        let failure = |kind, message| Failure::new(kind, "todoist", operation, message);
        let branch = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                O::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, delay| QueryAttempt::retry(failure(kind, "Todoist request failed"), delay);
        let Some(path) = path else {
            return branch(
                "defect",
                FailureKind::Validation,
                "Invalid Todoist query input",
            );
        };
        let (mut response, token) = match self.send(call, "GET", &path) {
            Ok(response) => response,
            Err(FailureKind::Authentication) => {
                return branch(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Todoist credentials",
                );
            }
            Err(kind) => return retry(kind, 0.0),
        };
        let status = response.status();
        let delay = retry_delay(&response);
        match status {
            429 => return retry(FailureKind::RateLimit, delay),
            408 | 500.. => return retry(FailureKind::Availability, delay),
            404 if has_not_found => {
                return branch(
                    "notFound",
                    FailureKind::NotFound,
                    "Todoist did not expose the task",
                );
            }
            200..=299 => {}
            _ => {
                return branch(
                    "providerRejected",
                    http_failure_kind(status),
                    "Todoist rejected the request",
                );
            }
        }
        let body = match providerhttp::read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return branch(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Todoist response exceeded the configured limit",
                );
            }
            Err(_) => return retry(FailureKind::Protocol, 0.0),
        };
        if body
            .windows(token.reveal().len())
            .any(|window| window == token.reveal().as_bytes())
        {
            return branch(
                "invalidResponse",
                FailureKind::Protocol,
                "Todoist returned credential material",
            );
        }
        let wire = serde_json::from_str::<ProviderFields>(&String::from_utf8_lossy(&body));
        match wire.ok().as_ref().and_then(decode) {
            Some(output) => QueryAttempt::branch(success, output, Receipt::default(), None),
            None => branch(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid Todoist task response",
            ),
        }
    }
}

pub(crate) fn definite_refusal(status: u16) -> bool {
    matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422)
}
pub(crate) fn retry_delay(response: &providerhttp::ProviderHttpResponse) -> f64 {
    if response.status() == 408 || response.status() == 429 || response.status() >= 500 {
        providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        )
    } else {
        0.0
    }
}

pub(crate) fn http_failure_kind(status: u16) -> FailureKind {
    match status {
        429 => FailureKind::RateLimit,
        408 | 500.. => FailureKind::Availability,
        400 | 422 => FailureKind::Validation,
        401 => FailureKind::Authentication,
        403 => FailureKind::Authorization,
        404 => FailureKind::NotFound,
        409 => FailureKind::Conflict,
        _ => FailureKind::ProviderRejection,
    }
}

fn valid_segment(value: &str) -> bool {
    !value.is_empty()
        && value
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b == b'-' || b == b'_')
}
pub(crate) fn valid_id(value: &str) -> bool {
    value.len() <= 128 && valid_segment(value)
}
fn valid_cursor(value: &str) -> bool {
    value.is_empty()
        || (value.len() <= 4096
            && value
                .split_once('.')
                .is_some_and(|(left, right)| valid_segment(left) && valid_segment(right)))
}
fn list_path(input: &ListTasksInput) -> Option<String> {
    if !(0..=200).contains(&input.limit)
        || !valid_cursor(&input.cursor)
        || (!input.project_id.is_empty() && !valid_id(&input.project_id))
    {
        return None;
    }
    let mut filters = vec![];
    if !input.cursor.is_empty() {
        filters.push(format!("cursor={}", input.cursor));
    }
    if input.limit != 0 {
        filters.push(format!("limit={}", input.limit));
    }
    if !input.project_id.is_empty() {
        filters.push(format!("project_id={}", input.project_id));
    }
    Some(if filters.is_empty() {
        "/tasks".into()
    } else {
        format!("/tasks?{}", filters.join("&"))
    })
}
pub(crate) fn decode_task(wire: &ProviderFields) -> Option<Task> {
    let task = Task {
        id: wire.value("id")?,
        project_id: wire.value("project_id")?,
        content: wire.value("content")?,
        description: wire.value("description")?,
        is_completed: wire.value("checked")?,
    };
    (valid_id(&task.id) && valid_id(&task.project_id)).then_some(task)
}
fn decode_page(wire: &ProviderFields, input: &ListTasksInput) -> Option<TaskPage> {
    let rows: Vec<ProviderFields> = wire.value("results")?;
    let limit = if input.limit == 0 {
        50
    } else {
        input.limit as usize
    };
    let next_cursor = wire
        .value::<Option<String>>("next_cursor")?
        .unwrap_or_default();
    if rows.len() > limit
        || !valid_cursor(&next_cursor)
        || (!next_cursor.is_empty() && next_cursor == input.cursor)
    {
        return None;
    }
    let tasks: Vec<_> = rows.iter().map(decode_task).collect::<Option<_>>()?;
    let mut ids = BTreeSet::new();
    if tasks.iter().any(|task| {
        !ids.insert(&task.id)
            || (!input.project_id.is_empty() && task.project_id != input.project_id)
    }) {
        return None;
    }
    Some(TaskPage { tasks, next_cursor })
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::{Value, json};

    fn page(items: Value, cursor: Value) -> ProviderFields {
        serde_json::from_value(json!({"results": items, "next_cursor": cursor})).unwrap()
    }

    #[test]
    fn page_requires_unique_tasks_in_the_requested_project_and_a_new_cursor() {
        let input = ListTasksInput {
            project_id: "inbox".into(),
            cursor: "page.one".into(),
            limit: 2,
        };
        let task =
            json!({"id":"one","project_id":"inbox","content":"","description":"","checked":false});
        assert!(decode_page(&page(json!([task]), Value::Null), &input).is_some());
        assert!(decode_page(&page(json!([task, task]), Value::Null), &input).is_none());
        assert!(decode_page(&page(json!([task]), json!("page.one")), &input).is_none());
        assert!(decode_page(&page(json!([task]), json!("page.two.extra")), &input).is_none());
        let mut other = task;
        other["project_id"] = json!("other");
        assert!(decode_page(&page(json!([other]), Value::Null), &input).is_none());
    }

    #[test]
    fn page_distinguishes_an_absent_cursor_from_a_null_cursor() {
        let input = ListTasksInput::default();
        let missing = serde_json::from_value(json!({"results": []})).unwrap();
        assert!(decode_page(&missing, &input).is_none());
        let empty = decode_page(&page(json!([]), Value::Null), &input).unwrap();
        assert_eq!(serde_json::to_value(empty).unwrap(), json!({"tasks":[]}));
    }
}
