// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Task, generated_definitions,
    operations::{decode_task, definite_refusal, http_failure_kind, retry_delay, valid_id},
    provider_fields::ProviderFields,
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError, providerhttp,
};
use serde::{Deserialize, Serialize};
use std::{
    sync::Arc,
    time::{Duration, Instant},
};

/// Absolute replacements for the specified task fields. Omitted fields retain their previous values.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateTaskContentInput {
    /// Immutable Todoist task ID.
    pub task_id: String,
    /// Replacement title, which must contain a non-whitespace character.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub content: Option<String>,
    /// Replacement description, including an empty string to clear the field.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub description: Option<String>,
}
impl UpdateTaskContentInput {
    fn payload(&self) -> Option<Vec<u8>> {
        if !valid_id(&self.task_id)
            || (self.content.is_none() && self.description.is_none())
            || self
                .content
                .as_ref()
                .is_some_and(|value| value.trim().is_empty())
        {
            return None;
        }
        if self
            .content
            .as_ref()
            .map_or(0, String::len)
            .saturating_add(self.description.as_ref().map_or(0, String::len))
            > 1 << 20
        {
            return None;
        }
        let mut fields = serde_json::Map::new();
        if let Some(value) = &self.content {
            fields.insert("content".into(), value.clone().into());
        }
        if let Some(value) = &self.description {
            fields.insert("description".into(), value.clone().into());
        }
        // Go's encoder escapes HTML-sensitive and JavaScript line-separator characters before enforcing the byte limit.
        let wire = serde_json::to_string(&fields)
            .ok()?
            .replace('&', "\\u0026")
            .replace('<', "\\u003c")
            .replace('>', "\\u003e")
            .replace('\u{2028}', "\\u2028")
            .replace('\u{2029}', "\\u2029");
        (wire.len() <= 1 << 20).then(|| wire.into_bytes())
    }
    fn matches(&self, task: &Task) -> bool {
        self.content
            .as_ref()
            .is_none_or(|value| *value == task.content)
            && self
                .description
                .as_ref()
                .is_none_or(|value| *value == task.description)
    }
}
/// Replaces task fields and reads back an unconfirmed successful write within the same attempt.
pub struct UpdateTaskContentOperation(pub(crate) Arc<Client>);
impl Mutation for UpdateTaskContentOperation {
    type Input = UpdateTaskContentInput;
    type Output = Task;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateTask::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Task> {
        let failure =
            |kind, message: &str| Failure::new(kind, "todoist", "updateTaskContent", message);
        let reject = |branch, kind, message| {
            MutationAttempt::branch(
                branch,
                Task::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry = |kind, delay| {
            MutationAttempt::retry(
                failure(kind, "Todoist did not confirm the specified fields"),
                delay,
            )
        };
        let updated = |task| MutationAttempt::branch("updated", task, Receipt::default(), None);
        let Some(payload) = input.payload() else {
            return reject(
                "defect",
                FailureKind::Validation,
                "Invalid Todoist update fields or payload size",
            );
        };
        let start = Instant::now();
        let credentials = match self.0.resolve_credentials(call) {
            Ok(value) => value,
            Err(FailureKind::Authentication) => {
                return reject(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Todoist credentials",
                );
            }
            Err(kind) => return retry(kind, 0.0),
        };
        let path = format!("/tasks/{}", input.task_id);
        let response = match self.0.send_with_credentials(
            "POST",
            &path,
            Some(("application/json", payload)),
            &credentials,
            start + Duration::from_millis(17_500),
        ) {
            Ok(response) => response,
            Err(kind) => return retry(kind, 0.0),
        };
        let status = response.status();
        if !(200..300).contains(&status) {
            let kind = http_failure_kind(status);
            return match status {
                404 => reject("notFound", kind, "Todoist found no task with that ID"),
                status if definite_refusal(status) => {
                    reject("providerRejected", kind, "Todoist rejected the update")
                }
                _ => retry(kind, retry_delay(&response)),
            };
        }
        let token = credentials.api_token.reveal().as_bytes();
        let answer = self.0.decode_updated_task(response, &input.task_id, token);
        let unconfirmed_kind = match answer {
            Ok(task) if input.matches(&task) => return updated(task),
            Ok(_) => FailureKind::Protocol,
            Err(kind) => kind,
        };
        let confirmation = match self.0.send_with_credentials(
            "GET",
            &path,
            None,
            &credentials,
            start + Duration::from_secs(25),
        ) {
            Ok(response) => response,
            Err(kind) => return retry(kind, 0.0),
        };
        if !(200..300).contains(&confirmation.status()) {
            return retry(
                http_failure_kind(confirmation.status()),
                retry_delay(&confirmation),
            );
        }
        match self
            .0
            .decode_updated_task(confirmation, &input.task_id, token)
        {
            Ok(task) if input.matches(&task) => updated(task),
            Err(kind) => retry(kind, 0.0),
            _ => retry(unconfirmed_kind, 0.0),
        }
    }
}
impl Client {
    fn decode_updated_task(
        &self,
        mut response: providerhttp::ProviderHttpResponse,
        task_id: &str,
        token: &[u8],
    ) -> Result<Task, FailureKind> {
        let bytes = providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
            .map_err(|error| match error {
                providerhttp::ProviderHttpError::BodyTooLarge(_) => FailureKind::ResponseTooLarge,
                _ => FailureKind::Protocol,
            })?;

        if bytes.windows(token.len()).any(|window| window == token) {
            return Err(FailureKind::Protocol);
        }
        let wire: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(&bytes))
            .map_err(|_| FailureKind::Protocol)?;
        decode_task(&wire)
            .filter(|task| task.id == task_id)
            .ok_or(FailureKind::Protocol)
    }
}
/// Bind the updateTaskContent Mutation to its connection and typed Step branches.
pub fn new_update_task_content_step<I>(
    config: MutationStepConfig<I, UpdateTaskContentOperation>,
) -> Result<MutationStep<I, UpdateTaskContentOperation>, ValidationError> {
    if config.connection.provider != "todoist" {
        return Err(ValidationError::new("Todoist provider differs"));
    }
    MutationStep::new(config)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn clearing_a_description_preserves_an_omitted_title() {
        let input = UpdateTaskContentInput {
            task_id: "abc".into(),
            description: Some(String::new()),
            content: None,
        };
        assert_eq!(input.payload().unwrap(), br#"{"description":""}"#);
    }
    #[test]
    fn go_html_escaping_counts_toward_the_request_size_limit() {
        let mut input = UpdateTaskContentInput {
            task_id: "abc".into(),
            description: None,
            content: Some("<".repeat(174_760)),
        };
        assert!(input.payload().is_some());
        input.content.as_mut().unwrap().push('<');
        assert!(input.payload().is_none());
    }
}
