// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::resource_queries::valid_id;
use super::*;
use sdk::projectconfig::LoadedProject;
use sdk::{
    CallId, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition, MutationStep,
    MutationStepConfig,
};
use serde_json::value::RawValue;
use std::collections::BTreeMap;

mod creations;
pub use creations::*;

/// Basecamp 3 resource mutations sharing the resource origin, transport and credential provider.
pub struct ResourceActions {
    client: Arc<BasecampHttpClient>,
}
impl ResourceActions {
    /// Resolve the resource API settings and credentials from the named Dex Web connection.
    pub fn from_project(
        project: &LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        Ok(Self {
            client: Arc::new(BasecampHttpClient::from_project(
                project,
                connection_name,
                true,
            )?),
        })
    }
    /// Use the configured API origin, bounded response size and network policy.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        Ok(Self {
            client: Arc::new(BasecampHttpClient::new(config, credentials, true)?),
        })
    }
    /// Bind a resource API origin, caller-provided transport and positive response byte limit.
    pub fn with_base_url(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        api_base_url: &str,
    ) -> Result<Self, ValidationError> {
        Ok(Self {
            client: Arc::new(BasecampHttpClient::with_base_url(
                credentials,
                http,
                max_response_bytes,
                api_base_url,
            )?),
        })
    }
    /// Bind the archiveProject Mutation to this connection.
    pub fn archive_project(&self) -> ArchiveProjectOperation {
        ArchiveProjectOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the unarchiveProject Mutation to this connection.
    pub fn unarchive_project(&self) -> UnarchiveProjectOperation {
        UnarchiveProjectOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the trashProject Mutation to this connection.
    pub fn trash_project(&self) -> TrashProjectOperation {
        TrashProjectOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the pinMessage Mutation to this connection.
    pub fn pin_message(&self) -> PinMessageOperation {
        PinMessageOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the unpinMessage Mutation to this connection.
    pub fn unpin_message(&self) -> UnpinMessageOperation {
        UnpinMessageOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the trashMessage Mutation to this connection.
    pub fn trash_message(&self) -> TrashMessageOperation {
        TrashMessageOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the completeTodo Mutation to this connection.
    pub fn complete_todo(&self) -> CompleteTodoOperation {
        CompleteTodoOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the uncompleteTodo Mutation to this connection.
    pub fn uncomplete_todo(&self) -> UncompleteTodoOperation {
        UncompleteTodoOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the trashTodo Mutation to this connection.
    pub fn trash_todo(&self) -> TrashTodoOperation {
        TrashTodoOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the trashTodoList Mutation to this connection.
    pub fn trash_todo_list(&self) -> TrashTodoListOperation {
        TrashTodoListOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the trashScheduleEntry Mutation to this connection.
    pub fn trash_schedule_entry(&self) -> TrashScheduleEntryOperation {
        TrashScheduleEntryOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the repositionTodo Mutation to this connection.
    pub fn reposition_todo(&self) -> RepositionTodoOperation {
        RepositionTodoOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the repositionTodoList Mutation to this connection.
    pub fn reposition_todo_list(&self) -> RepositionTodoListOperation {
        RepositionTodoListOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the updateProject Mutation to the configured Basecamp resource API.
    pub fn update_project(&self) -> UpdateProjectOperation {
        UpdateProjectOperation {
            client: self.client.clone(),
        }
    }

    /// Bind the updateTodoList Mutation to the configured Basecamp resource API.
    pub fn update_todo_list(&self) -> UpdateTodoListOperation {
        UpdateTodoListOperation {
            client: self.client.clone(),
        }
    }

    /// Bind the updateMessage Mutation to the configured Basecamp resource API.
    pub fn update_message(&self) -> UpdateMessageOperation {
        UpdateMessageOperation {
            client: self.client.clone(),
        }
    }

    /// Bind the publishMessage Mutation to the configured Basecamp resource API.
    pub fn publish_message(&self) -> PublishMessageOperation {
        PublishMessageOperation {
            client: self.client.clone(),
        }
    }

    /// Bind the grantProjectAccess Mutation to the configured Basecamp resource API.
    pub fn grant_project_access(&self) -> GrantProjectAccessOperation {
        GrantProjectAccessOperation {
            client: self.client.clone(),
        }
    }

    /// Bind the revokeProjectAccess Mutation to the configured Basecamp resource API.
    pub fn revoke_project_access(&self) -> RevokeProjectAccessOperation {
        RevokeProjectAccessOperation {
            client: self.client.clone(),
        }
    }

    /// Bind the updateTodo Mutation to the configured Basecamp resource API.
    pub fn update_todo(&self) -> UpdateTodoOperation {
        UpdateTodoOperation {
            client: self.client.clone(),
        }
    }

    /// Bind the updateScheduleEntry Mutation to the configured Basecamp resource API.
    pub fn update_schedule_entry(&self) -> UpdateScheduleEntryOperation {
        UpdateScheduleEntryOperation {
            client: self.client.clone(),
        }
    }
}

fn write<O: Default>(
    client: &BasecampHttpClient,
    call: &Call<'_>,
    operation: &str,
    method: &str,
    path: String,
    payload: Option<Vec<u8>>,
    success: (&str, O),
) -> MutationAttempt<O> {
    run_write(
        client,
        call,
        operation,
        WriteRequest {
            method,
            path,
            payload,
        },
        (204, success.0),
        |body| body.is_empty().then_some(success.1),
    )
}
struct WriteRequest<'a> {
    method: &'a str,
    path: String,
    payload: Option<Vec<u8>>,
}
fn run_write<O: Default>(
    client: &BasecampHttpClient,
    call: &Call<'_>,
    operation: &str,
    request: WriteRequest<'_>,
    success: (u16, &str),
    decode: impl FnOnce(&[u8]) -> Option<O>,
) -> MutationAttempt<O> {
    let repeated = call.attempt().unwrap_or(1) > 1;
    let retry = |kind, message, delay| {
        MutationAttempt::retry(Failure::new(kind, "basecamp", operation, message), delay)
    };
    let failed = |branch, kind, message| {
        MutationAttempt::branch(
            branch,
            O::default(),
            Receipt::default(),
            Some(Failure::new(kind, "basecamp", operation, message)),
        )
    };
    let (status, body) = match client.exchange(call, request.method, &request.path, request.payload)
    {
        Ok(response) => response,
        Err(e) if e.kind == FailureKind::Authentication => {
            if repeated {
                return retry(
                    FailureKind::Transport,
                    "An earlier Basecamp write remains unconfirmed",
                    0.0,
                );
            }
            return failed("defect", e.kind, e.message);
        }
        Err(e) => return retry(e.kind, e.message, e.delay),
    };
    if status != success.0 {
        if repeated || !definite_refusal(status, &body) {
            return retry(
                FailureKind::Transport,
                "Basecamp write outcome is unknown",
                0.0,
            );
        }
        if status == 404 {
            return failed(
                "notFound",
                FailureKind::NotFound,
                "Basecamp resource does not exist",
            );
        }
        return failed(
            "providerRejected",
            FailureKind::ProviderRejection,
            "Basecamp rejected the write",
        );
    }
    if status == 200 && contradictory(&body) {
        return retry(
            FailureKind::Protocol,
            "Basecamp write response is contradictory",
            0.0,
        );
    }
    match decode(&body) {
        Some(result) => MutationAttempt::branch(success.1, result, Receipt::default(), None),
        None => retry(
            FailureKind::Protocol,
            "Basecamp did not confirm the change",
            0.0,
        ),
    }
}
fn contradictory(body: &[u8]) -> bool {
    let wire = resource_json::provider_json(body);
    let Ok(fields) = serde_json::from_str::<BTreeMap<String, &RawValue>>(&wire) else {
        return false;
    };
    fields
        .get("success")
        .is_some_and(|raw| raw.get() == "false")
        || ["error", "errors"].iter().any(|name| {
            fields
                .get(*name)
                .is_some_and(|raw| !matches!(raw.get(), "null" | "[]" | "{}"))
        })
}
fn definite_refusal(status: u16, body: &[u8]) -> bool {
    if !matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422) {
        return false;
    }
    let wire = resource_json::provider_json(body);
    let Ok(fields) = serde_json::from_str::<BTreeMap<String, &RawValue>>(&wire) else {
        return false;
    };
    let field = |name: &str| fields.get(name).map(|raw| raw.get());
    let present = |value: Option<&str>| !matches!(value, None | Some("null" | "[]" | "{}"));
    field("success") != Some("true")
        && !["data", "result", "results"]
            .iter()
            .any(|name| present(field(name)))
        && ["code", "message", "error", "errors", "errorInfo"]
            .iter()
            .any(|name| present(field(name)) && field(name) != Some(r#""""#))
}

fn invalid<O: Default>(operation: &str) -> MutationAttempt<O> {
    MutationAttempt::branch(
        "defect",
        O::default(),
        Receipt::default(),
        Some(Failure::new(
            FailureKind::Validation,
            "basecamp",
            operation,
            "Invalid Basecamp resource selection",
        )),
    )
}

/// archiveProject applies an absolute Basecamp resource change.
pub struct ArchiveProjectOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for ArchiveProjectOperation {
    type Input = GetProjectInput;
    type Output = ProjectActionResult;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::ArchiveProject::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &GetProjectInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(
        &self,
        call: &Call<'_>,
        input: &GetProjectInput,
    ) -> MutationAttempt<ProjectActionResult> {
        if !valid_id(&input.account_id) || !valid_id(&input.project_id) {
            return invalid("archiveProject");
        }
        write(
            &self.client,
            call,
            "archiveProject",
            "PUT",
            format!(
                "/{}/projects/{}/status/archived.json",
                input.account_id, input.project_id
            ),
            None,
            (
                "archived",
                ProjectActionResult {
                    project_id: input.project_id.clone(),
                    status: "archived".into(),
                },
            ),
        )
    }
}
/// Configure the archiveProject Mutation Step and its application branch targets.
pub fn new_archive_project_step<I>(
    config: MutationStepConfig<I, ArchiveProjectOperation>,
) -> Result<MutationStep<I, ArchiveProjectOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// unarchiveProject applies an absolute Basecamp resource change.
pub struct UnarchiveProjectOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for UnarchiveProjectOperation {
    type Input = GetProjectInput;
    type Output = ProjectActionResult;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UnarchiveProject::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &GetProjectInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(
        &self,
        call: &Call<'_>,
        input: &GetProjectInput,
    ) -> MutationAttempt<ProjectActionResult> {
        if !valid_id(&input.account_id) || !valid_id(&input.project_id) {
            return invalid("unarchiveProject");
        }
        write(
            &self.client,
            call,
            "unarchiveProject",
            "PUT",
            format!(
                "/{}/projects/{}/status/active.json",
                input.account_id, input.project_id
            ),
            None,
            (
                "active",
                ProjectActionResult {
                    project_id: input.project_id.clone(),
                    status: "active".into(),
                },
            ),
        )
    }
}
/// Configure the unarchiveProject Mutation Step and its application branch targets.
pub fn new_unarchive_project_step<I>(
    config: MutationStepConfig<I, UnarchiveProjectOperation>,
) -> Result<MutationStep<I, UnarchiveProjectOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// trashProject applies an absolute Basecamp resource change.
pub struct TrashProjectOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for TrashProjectOperation {
    type Input = GetProjectInput;
    type Output = ProjectActionResult;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::TrashProject::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &GetProjectInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(
        &self,
        call: &Call<'_>,
        input: &GetProjectInput,
    ) -> MutationAttempt<ProjectActionResult> {
        if !valid_id(&input.account_id) || !valid_id(&input.project_id) {
            return invalid("trashProject");
        }
        write(
            &self.client,
            call,
            "trashProject",
            "DELETE",
            format!("/{}/projects/{}.json", input.account_id, input.project_id),
            None,
            (
                "trashed",
                ProjectActionResult {
                    project_id: input.project_id.clone(),
                    status: "trashed".into(),
                },
            ),
        )
    }
}
/// Configure the trashProject Mutation Step and its application branch targets.
pub fn new_trash_project_step<I>(
    config: MutationStepConfig<I, TrashProjectOperation>,
) -> Result<MutationStep<I, TrashProjectOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// pinMessage applies an absolute Basecamp resource change.
pub struct PinMessageOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for PinMessageOperation {
    type Input = GetMessageInput;
    type Output = MessageActionResult;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::PinMessage::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &GetMessageInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(
        &self,
        call: &Call<'_>,
        input: &GetMessageInput,
    ) -> MutationAttempt<MessageActionResult> {
        if !valid_id(&input.account_id) || !valid_id(&input.message_id) {
            return invalid("pinMessage");
        }
        write(
            &self.client,
            call,
            "pinMessage",
            "POST",
            format!(
                "/{}/recordings/{}/pin.json",
                input.account_id, input.message_id
            ),
            None,
            (
                "pinned",
                MessageActionResult {
                    message_id: input.message_id.clone(),
                    status: "pinned".into(),
                },
            ),
        )
    }
}
/// Configure the pinMessage Mutation Step and its application branch targets.
pub fn new_pin_message_step<I>(
    config: MutationStepConfig<I, PinMessageOperation>,
) -> Result<MutationStep<I, PinMessageOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// unpinMessage applies an absolute Basecamp resource change.
pub struct UnpinMessageOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for UnpinMessageOperation {
    type Input = GetMessageInput;
    type Output = MessageActionResult;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UnpinMessage::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &GetMessageInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(
        &self,
        call: &Call<'_>,
        input: &GetMessageInput,
    ) -> MutationAttempt<MessageActionResult> {
        if !valid_id(&input.account_id) || !valid_id(&input.message_id) {
            return invalid("unpinMessage");
        }
        write(
            &self.client,
            call,
            "unpinMessage",
            "DELETE",
            format!(
                "/{}/recordings/{}/pin.json",
                input.account_id, input.message_id
            ),
            None,
            (
                "unpinned",
                MessageActionResult {
                    message_id: input.message_id.clone(),
                    status: "unpinned".into(),
                },
            ),
        )
    }
}
/// Configure the unpinMessage Mutation Step and its application branch targets.
pub fn new_unpin_message_step<I>(
    config: MutationStepConfig<I, UnpinMessageOperation>,
) -> Result<MutationStep<I, UnpinMessageOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// trashMessage applies an absolute Basecamp resource change.
pub struct TrashMessageOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for TrashMessageOperation {
    type Input = GetMessageInput;
    type Output = MessageActionResult;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::TrashMessage::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &GetMessageInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(
        &self,
        call: &Call<'_>,
        input: &GetMessageInput,
    ) -> MutationAttempt<MessageActionResult> {
        if !valid_id(&input.account_id) || !valid_id(&input.message_id) {
            return invalid("trashMessage");
        }
        write(
            &self.client,
            call,
            "trashMessage",
            "PUT",
            format!(
                "/{}/recordings/{}/status/trashed.json",
                input.account_id, input.message_id
            ),
            None,
            (
                "trashed",
                MessageActionResult {
                    message_id: input.message_id.clone(),
                    status: "trashed".into(),
                },
            ),
        )
    }
}
/// Configure the trashMessage Mutation Step and its application branch targets.
pub fn new_trash_message_step<I>(
    config: MutationStepConfig<I, TrashMessageOperation>,
) -> Result<MutationStep<I, TrashMessageOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// completeTodo applies an absolute Basecamp resource change.
pub struct CompleteTodoOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for CompleteTodoOperation {
    type Input = GetTodoInput;
    type Output = TodoActionResult;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CompleteTodo::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &GetTodoInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &GetTodoInput) -> MutationAttempt<TodoActionResult> {
        if !valid_id(&input.account_id) || !valid_id(&input.todo_id) {
            return invalid("completeTodo");
        }
        write(
            &self.client,
            call,
            "completeTodo",
            "POST",
            format!(
                "/{}/todos/{}/completion.json",
                input.account_id, input.todo_id
            ),
            None,
            (
                "completed",
                TodoActionResult {
                    todo_id: input.todo_id.clone(),
                    status: "completed".into(),
                },
            ),
        )
    }
}
/// Configure the completeTodo Mutation Step and its application branch targets.
pub fn new_complete_todo_step<I>(
    config: MutationStepConfig<I, CompleteTodoOperation>,
) -> Result<MutationStep<I, CompleteTodoOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// uncompleteTodo applies an absolute Basecamp resource change.
pub struct UncompleteTodoOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for UncompleteTodoOperation {
    type Input = GetTodoInput;
    type Output = TodoActionResult;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UncompleteTodo::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &GetTodoInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &GetTodoInput) -> MutationAttempt<TodoActionResult> {
        if !valid_id(&input.account_id) || !valid_id(&input.todo_id) {
            return invalid("uncompleteTodo");
        }
        write(
            &self.client,
            call,
            "uncompleteTodo",
            "DELETE",
            format!(
                "/{}/todos/{}/completion.json",
                input.account_id, input.todo_id
            ),
            None,
            (
                "active",
                TodoActionResult {
                    todo_id: input.todo_id.clone(),
                    status: "active".into(),
                },
            ),
        )
    }
}
/// Configure the uncompleteTodo Mutation Step and its application branch targets.
pub fn new_uncomplete_todo_step<I>(
    config: MutationStepConfig<I, UncompleteTodoOperation>,
) -> Result<MutationStep<I, UncompleteTodoOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// trashTodo applies an absolute Basecamp resource change.
pub struct TrashTodoOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for TrashTodoOperation {
    type Input = GetTodoInput;
    type Output = TodoActionResult;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::TrashTodo::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &GetTodoInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &GetTodoInput) -> MutationAttempt<TodoActionResult> {
        if !valid_id(&input.account_id) || !valid_id(&input.todo_id) {
            return invalid("trashTodo");
        }
        write(
            &self.client,
            call,
            "trashTodo",
            "PUT",
            format!(
                "/{}/recordings/{}/status/trashed.json",
                input.account_id, input.todo_id
            ),
            None,
            (
                "trashed",
                TodoActionResult {
                    todo_id: input.todo_id.clone(),
                    status: "trashed".into(),
                },
            ),
        )
    }
}
/// Configure the trashTodo Mutation Step and its application branch targets.
pub fn new_trash_todo_step<I>(
    config: MutationStepConfig<I, TrashTodoOperation>,
) -> Result<MutationStep<I, TrashTodoOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// trashTodoList applies an absolute Basecamp resource change.
pub struct TrashTodoListOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for TrashTodoListOperation {
    type Input = GetTodoListInput;
    type Output = TodoListActionResult;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::TrashTodoList::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &GetTodoListInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(
        &self,
        call: &Call<'_>,
        input: &GetTodoListInput,
    ) -> MutationAttempt<TodoListActionResult> {
        if !valid_id(&input.account_id) || !valid_id(&input.todo_list_id) {
            return invalid("trashTodoList");
        }
        write(
            &self.client,
            call,
            "trashTodoList",
            "PUT",
            format!(
                "/{}/recordings/{}/status/trashed.json",
                input.account_id, input.todo_list_id
            ),
            None,
            (
                "trashed",
                TodoListActionResult {
                    todo_list_id: input.todo_list_id.clone(),
                    status: "trashed".into(),
                },
            ),
        )
    }
}
/// Configure the trashTodoList Mutation Step and its application branch targets.
pub fn new_trash_todo_list_step<I>(
    config: MutationStepConfig<I, TrashTodoListOperation>,
) -> Result<MutationStep<I, TrashTodoListOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// trashScheduleEntry applies an absolute Basecamp resource change.
pub struct TrashScheduleEntryOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for TrashScheduleEntryOperation {
    type Input = GetScheduleEntryInput;
    type Output = ScheduleEntryActionResult;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::TrashScheduleEntry::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &GetScheduleEntryInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(
        &self,
        call: &Call<'_>,
        input: &GetScheduleEntryInput,
    ) -> MutationAttempt<ScheduleEntryActionResult> {
        if !valid_id(&input.account_id) || !valid_id(&input.entry_id) {
            return invalid("trashScheduleEntry");
        }
        write(
            &self.client,
            call,
            "trashScheduleEntry",
            "PUT",
            format!(
                "/{}/recordings/{}/status/trashed.json",
                input.account_id, input.entry_id
            ),
            None,
            (
                "trashed",
                ScheduleEntryActionResult {
                    entry_id: input.entry_id.clone(),
                    status: "trashed".into(),
                },
            ),
        )
    }
}
/// Configure the trashScheduleEntry Mutation Step and its application branch targets.
pub fn new_trash_schedule_entry_step<I>(
    config: MutationStepConfig<I, TrashScheduleEntryOperation>,
) -> Result<MutationStep<I, TrashScheduleEntryOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// repositionTodo applies an absolute Basecamp resource change.
pub struct RepositionTodoOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for RepositionTodoOperation {
    type Input = RepositionTodoInput;
    type Output = TodoActionResult;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::RepositionTodo::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &RepositionTodoInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(
        &self,
        call: &Call<'_>,
        input: &RepositionTodoInput,
    ) -> MutationAttempt<TodoActionResult> {
        if !valid_id(&input.account_id)
            || !valid_id(&input.todo_id)
            || input.position < 1
            || (!input.parent_id.is_empty() && !valid_id(&input.parent_id))
        {
            return invalid("repositionTodo");
        }
        let mut payload = serde_json::json!({"position":input.position});
        if !input.parent_id.is_empty() {
            let Ok(id) = input.parent_id.parse::<i64>() else {
                return invalid("repositionTodo");
            };
            payload["parent_id"] = id.into();
        }
        write(
            &self.client,
            call,
            "repositionTodo",
            "PUT",
            format!(
                "/{}/todos/{}/position.json",
                input.account_id, input.todo_id
            ),
            Some(payload.to_string().into_bytes()),
            (
                "repositioned",
                TodoActionResult {
                    todo_id: input.todo_id.clone(),
                    status: "repositioned".into(),
                },
            ),
        )
    }
}
/// Configure the repositionTodo Mutation Step and its application branch targets.
pub fn new_reposition_todo_step<I>(
    config: MutationStepConfig<I, RepositionTodoOperation>,
) -> Result<MutationStep<I, RepositionTodoOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// repositionTodoList applies an absolute Basecamp resource change.
pub struct RepositionTodoListOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for RepositionTodoListOperation {
    type Input = RepositionTodoListInput;
    type Output = TodoListActionResult;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::RepositionTodoList::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &RepositionTodoListInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(
        &self,
        call: &Call<'_>,
        input: &RepositionTodoListInput,
    ) -> MutationAttempt<TodoListActionResult> {
        if !valid_id(&input.account_id) || !valid_id(&input.todo_list_id) || input.position < 1 {
            return invalid("repositionTodoList");
        }
        let payload = serde_json::json!({"position":input.position});
        write(
            &self.client,
            call,
            "repositionTodoList",
            "PUT",
            format!(
                "/{}/todosets/todolists/{}/position.json",
                input.account_id, input.todo_list_id
            ),
            Some(payload.to_string().into_bytes()),
            (
                "repositioned",
                TodoListActionResult {
                    todo_list_id: input.todo_list_id.clone(),
                    status: "repositioned".into(),
                },
            ),
        )
    }
}
/// Configure the repositionTodoList Mutation Step and its application branch targets.
pub fn new_reposition_todo_list_step<I>(
    config: MutationStepConfig<I, RepositionTodoListOperation>,
) -> Result<MutationStep<I, RepositionTodoListOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

fn valid_text(title: &str, detail: &str, detail_limit: usize) -> bool {
    !title.trim().is_empty() && title.len() <= 512 && detail.len() <= detail_limit
}
fn people_ids(values: &[String]) -> Option<Vec<i64>> {
    values
        .iter()
        .map(|value| {
            if !valid_id(value) {
                return None;
            }
            value.parse().ok()
        })
        .collect()
}

/// updateProject applies the selected resource replacement through the Basecamp API.
pub struct UpdateProjectOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for UpdateProjectOperation {
    type Input = UpdateProjectInput;
    type Output = Project;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateProject::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &UpdateProjectInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &UpdateProjectInput) -> MutationAttempt<Project> {
        let account = &input.account_id;
        let id = &input.project_id;
        if !valid_id(account) || !valid_id(id) {
            return invalid("updateProject");
        }
        let path = format!("/{account}/projects/{id}.json");
        if !valid_text(&input.name, &input.description, 10000) {
            return invalid("updateProject");
        }
        let payload = serde_json::json!({"name":input.name,"description":input.description});
        run_write(
            &self.client,
            call,
            "updateProject",
            WriteRequest {
                method: "PUT",
                path,
                payload: Some(payload.to_string().into_bytes()),
            },
            (200, "updated"),
            |body| {
                let value = resource_json::get_project(body, id)?;
                (value.name == input.name).then_some(value)
            },
        )
    }
}
/// Configure the updateProject Mutation Step, its connection and branch targets.
pub fn new_update_project_step<I>(
    config: MutationStepConfig<I, UpdateProjectOperation>,
) -> Result<MutationStep<I, UpdateProjectOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// updateTodoList applies the selected resource replacement through the Basecamp API.
pub struct UpdateTodoListOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for UpdateTodoListOperation {
    type Input = UpdateTodoListInput;
    type Output = TodoList;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateTodoList::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &UpdateTodoListInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &UpdateTodoListInput) -> MutationAttempt<TodoList> {
        let account = &input.account_id;
        let id = &input.todo_list_id;
        if !valid_id(account) || !valid_id(id) {
            return invalid("updateTodoList");
        }
        let path = format!("/{account}/todolists/{id}.json");
        if !valid_text(&input.name, &input.description, 10000) {
            return invalid("updateTodoList");
        }
        let mut payload = serde_json::json!({"name":input.name});
        if !input.description.is_empty() {
            payload["description"] = input.description.clone().into();
        }
        run_write(
            &self.client,
            call,
            "updateTodoList",
            WriteRequest {
                method: "PUT",
                path,
                payload: Some(payload.to_string().into_bytes()),
            },
            (200, "updated"),
            |body| {
                let value = resource_json::get_todo_list(body, id)?;
                (value.name == input.name).then_some(value)
            },
        )
    }
}
/// Configure the updateTodoList Mutation Step, its connection and branch targets.
pub fn new_update_todo_list_step<I>(
    config: MutationStepConfig<I, UpdateTodoListOperation>,
) -> Result<MutationStep<I, UpdateTodoListOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// updateMessage applies the selected resource replacement through the Basecamp API.
pub struct UpdateMessageOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for UpdateMessageOperation {
    type Input = UpdateMessageInput;
    type Output = Message;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateMessage::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &UpdateMessageInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &UpdateMessageInput) -> MutationAttempt<Message> {
        let account = &input.account_id;
        let id = &input.message_id;
        if !valid_id(account) || !valid_id(id) {
            return invalid("updateMessage");
        }
        let path = format!("/{account}/messages/{id}.json");
        if !valid_text(&input.subject, &input.content, 100000) {
            return invalid("updateMessage");
        }
        let payload = serde_json::json!({"subject":input.subject,"content":input.content});
        run_write(
            &self.client,
            call,
            "updateMessage",
            WriteRequest {
                method: "PUT",
                path,
                payload: Some(payload.to_string().into_bytes()),
            },
            (200, "updated"),
            |body| {
                let value = resource_json::get_message(body, id)?;
                (value.subject == input.subject).then_some(value)
            },
        )
    }
}
/// Configure the updateMessage Mutation Step, its connection and branch targets.
pub fn new_update_message_step<I>(
    config: MutationStepConfig<I, UpdateMessageOperation>,
) -> Result<MutationStep<I, UpdateMessageOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// publishMessage applies the selected resource replacement through the Basecamp API.
pub struct PublishMessageOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for PublishMessageOperation {
    type Input = GetMessageInput;
    type Output = Message;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::PublishMessage::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &GetMessageInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &GetMessageInput) -> MutationAttempt<Message> {
        let account = &input.account_id;
        let id = &input.message_id;
        if !valid_id(account) || !valid_id(id) {
            return invalid("publishMessage");
        }
        let path = format!("/{account}/messages/{id}.json");
        let payload = serde_json::json!({"status":"active"});
        run_write(
            &self.client,
            call,
            "publishMessage",
            WriteRequest {
                method: "PUT",
                path,
                payload: Some(payload.to_string().into_bytes()),
            },
            (200, "published"),
            |body| {
                let value = resource_json::get_message(body, id)?;
                (value.status == "active").then_some(value)
            },
        )
    }
}
/// Configure the publishMessage Mutation Step, its connection and branch targets.
pub fn new_publish_message_step<I>(
    config: MutationStepConfig<I, PublishMessageOperation>,
) -> Result<MutationStep<I, PublishMessageOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// grantProjectAccess applies the selected resource replacement through the Basecamp API.
pub struct GrantProjectAccessOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for GrantProjectAccessOperation {
    type Input = ProjectPersonAccessInput;
    type Output = ProjectPersonAccessResult;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::GrantProjectAccess::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &ProjectPersonAccessInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(
        &self,
        call: &Call<'_>,
        input: &ProjectPersonAccessInput,
    ) -> MutationAttempt<ProjectPersonAccessResult> {
        let account = &input.account_id;
        let id = &input.project_id;
        if !valid_id(account) || !valid_id(id) {
            return invalid("grantProjectAccess");
        }
        let path = format!("/{account}/projects/{id}/people/users.json");
        if !valid_id(&input.person_id) {
            return invalid("grantProjectAccess");
        }
        let Ok(person) = input.person_id.parse::<i64>() else {
            return invalid("grantProjectAccess");
        };
        let payload = serde_json::json!({"grant":[person]});
        run_write(
            &self.client,
            call,
            "grantProjectAccess",
            WriteRequest {
                method: "PUT",
                path,
                payload: Some(payload.to_string().into_bytes()),
            },
            (200, "granted"),
            |_| {
                Some(ProjectPersonAccessResult {
                    project_id: id.clone(),
                    person_id: input.person_id.clone(),
                    access: "granted".into(),
                })
            },
        )
    }
}
/// Configure the grantProjectAccess Mutation Step, its connection and branch targets.
pub fn new_grant_project_access_step<I>(
    config: MutationStepConfig<I, GrantProjectAccessOperation>,
) -> Result<MutationStep<I, GrantProjectAccessOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// revokeProjectAccess applies the selected resource replacement through the Basecamp API.
pub struct RevokeProjectAccessOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for RevokeProjectAccessOperation {
    type Input = ProjectPersonAccessInput;
    type Output = ProjectPersonAccessResult;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::RevokeProjectAccess::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &ProjectPersonAccessInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(
        &self,
        call: &Call<'_>,
        input: &ProjectPersonAccessInput,
    ) -> MutationAttempt<ProjectPersonAccessResult> {
        let account = &input.account_id;
        let id = &input.project_id;
        if !valid_id(account) || !valid_id(id) {
            return invalid("revokeProjectAccess");
        }
        let path = format!("/{account}/projects/{id}/people/users.json");
        if !valid_id(&input.person_id) {
            return invalid("revokeProjectAccess");
        }
        let Ok(person) = input.person_id.parse::<i64>() else {
            return invalid("revokeProjectAccess");
        };
        let payload = serde_json::json!({"revoke":[person]});
        run_write(
            &self.client,
            call,
            "revokeProjectAccess",
            WriteRequest {
                method: "PUT",
                path,
                payload: Some(payload.to_string().into_bytes()),
            },
            (200, "revoked"),
            |_| {
                Some(ProjectPersonAccessResult {
                    project_id: id.clone(),
                    person_id: input.person_id.clone(),
                    access: "revoked".into(),
                })
            },
        )
    }
}
/// Configure the revokeProjectAccess Mutation Step, its connection and branch targets.
pub fn new_revoke_project_access_step<I>(
    config: MutationStepConfig<I, RevokeProjectAccessOperation>,
) -> Result<MutationStep<I, RevokeProjectAccessOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// updateTodo applies the selected resource replacement through the Basecamp API.
pub struct UpdateTodoOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for UpdateTodoOperation {
    type Input = UpdateTodoInput;
    type Output = Todo;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateTodo::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &UpdateTodoInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &UpdateTodoInput) -> MutationAttempt<Todo> {
        let account = &input.account_id;
        let id = &input.todo_id;
        if !valid_id(account) || !valid_id(id) {
            return invalid("updateTodo");
        }
        let path = format!("/{account}/todos/{id}.json");
        if !valid_text(&input.content, &input.description, 10000) {
            return invalid("updateTodo");
        }
        let mut payload = serde_json::json!({"content":input.content});
        if !input.description.is_empty() {
            payload["description"] = input.description.clone().into();
        }
        for (name, date) in [("starts_on", &input.starts_on), ("due_on", &input.due_on)] {
            if !date.is_empty() {
                if resource_json::instant(date, true).is_none() {
                    return invalid("updateTodo");
                }
                payload[name] = date.clone().into();
            }
        }
        for (name, people) in [
            ("assignee_ids", &input.assignee_ids),
            (
                "completion_subscriber_ids",
                &input.completion_subscriber_ids,
            ),
        ] {
            let Some(ids) = people.as_deref().and_then(people_ids) else {
                return invalid("updateTodo");
            };
            payload[name] = ids.into();
        }
        run_write(
            &self.client,
            call,
            "updateTodo",
            WriteRequest {
                method: "PUT",
                path,
                payload: Some(payload.to_string().into_bytes()),
            },
            (200, "updated"),
            |body| {
                let value = resource_json::get_todo(body, id)?;
                (value.content == input.content).then_some(value)
            },
        )
    }
}
/// Configure the updateTodo Mutation Step, its connection and branch targets.
pub fn new_update_todo_step<I>(
    config: MutationStepConfig<I, UpdateTodoOperation>,
) -> Result<MutationStep<I, UpdateTodoOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// updateScheduleEntry applies the selected resource replacement through the Basecamp API.
pub struct UpdateScheduleEntryOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for UpdateScheduleEntryOperation {
    type Input = UpdateScheduleEntryInput;
    type Output = ScheduleEntry;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateScheduleEntry::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &UpdateScheduleEntryInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(
        &self,
        call: &Call<'_>,
        input: &UpdateScheduleEntryInput,
    ) -> MutationAttempt<ScheduleEntry> {
        let account = &input.account_id;
        let id = &input.entry_id;
        if !valid_id(account) || !valid_id(id) {
            return invalid("updateScheduleEntry");
        }
        let path = format!("/{account}/schedule_entries/{id}.json");
        if !valid_text(&input.summary, &input.description, 100000) {
            return invalid("updateScheduleEntry");
        }
        let mut payload = serde_json::json!({"summary":input.summary});
        if !input.description.is_empty() {
            payload["description"] = input.description.clone().into();
        }
        let interval = resource_json::instant(&input.starts_at, input.all_day)
            .zip(resource_json::instant(&input.ends_at, input.all_day));
        if !matches!(input.status.as_str(), "active" | "drafted")
            || !interval.is_some_and(|(start, end)| start <= end)
        {
            return invalid("updateScheduleEntry");
        }
        payload["starts_at"] = input.starts_at.clone().into();
        payload["ends_at"] = input.ends_at.clone().into();
        payload["all_day"] = input.all_day.into();
        payload["status"] = input.status.clone().into();
        if let Some(people) = &input.participant_ids {
            let Some(ids) = people_ids(people) else {
                return invalid("updateScheduleEntry");
            };
            payload["participant_ids"] = ids.into();
        }
        run_write(
            &self.client,
            call,
            "updateScheduleEntry",
            WriteRequest {
                method: "PUT",
                path,
                payload: Some(payload.to_string().into_bytes()),
            },
            (200, "updated"),
            |body| {
                let value = resource_json::get_schedule_entry(body, id)?;
                (value.summary == input.summary).then_some(value)
            },
        )
    }
}
/// Configure the updateScheduleEntry Mutation Step, its connection and branch targets.
pub fn new_update_schedule_entry_step<I>(
    config: MutationStepConfig<I, UpdateScheduleEntryOperation>,
) -> Result<MutationStep<I, UpdateScheduleEntryOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
