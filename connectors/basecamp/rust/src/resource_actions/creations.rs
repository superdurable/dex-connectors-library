// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::*;

impl ResourceActions {
    /// Bind createProject with a persisted limit on possible sends.
    pub fn create_project(&self) -> CreateProjectOperation {
        CreateProjectOperation {
            client: self.client.clone(),
        }
    }

    /// Bind createTodoList with a persisted limit on possible sends.
    pub fn create_todo_list(&self) -> CreateTodoListOperation {
        CreateTodoListOperation {
            client: self.client.clone(),
        }
    }

    /// Bind createTodo with a persisted limit on possible sends.
    pub fn create_todo(&self) -> CreateTodoOperation {
        CreateTodoOperation {
            client: self.client.clone(),
        }
    }

    /// Bind createMessage with a persisted limit on possible sends.
    pub fn create_message(&self) -> CreateMessageOperation {
        CreateMessageOperation {
            client: self.client.clone(),
        }
    }

    /// Bind createScheduleEntry with a persisted limit on possible sends.
    pub fn create_schedule_entry(&self) -> CreateScheduleEntryOperation {
        CreateScheduleEntryOperation {
            client: self.client.clone(),
        }
    }

    /// Bind enrollPerson with a persisted limit on possible sends.
    pub fn enroll_person(&self) -> EnrollPersonOperation {
        EnrollPersonOperation {
            client: self.client.clone(),
        }
    }
}

fn create<O: Default>(
    client: &BasecampHttpClient,
    call: &Call<'_>,
    definition: MutationDefinition,
    path: &str,
    payload: serde_json::Value,
    branch: &str,
    decode: impl FnOnce(&[u8]) -> Option<O>,
) -> MutationAttempt<O> {
    use sdk::singledispatch::{DecisionKind, Fence};
    let operation = definition.operation.operation_id.as_str();
    let failure = |kind, message| Failure::new(kind, "basecamp", operation, message);
    let retry = |kind, message, delay| MutationAttempt::retry(failure(kind, message), delay);
    let failed = |branch, kind, message| {
        MutationAttempt::branch(
            branch,
            O::default(),
            Receipt::default(),
            Some(failure(kind, message)),
        )
    };
    let Ok(fence) = Fence::new_requiring_dispatch_checkpoint(
        call,
        definition.step_defaults.execute_method_timeout,
        call.max_sends(),
    ) else {
        return failed("defect", FailureKind::LocalDefect, "Invalid dispatch fence");
    };
    let decision = fence.decide();
    if decision.kind == DecisionKind::FailClosed {
        return retry(
            FailureKind::Transport,
            "Dispatch checkpoint could not be trusted",
            0.0,
        );
    }
    if decision.kind == DecisionKind::ReadBackRequired {
        return MutationAttempt::uncertain(
            O::default(),
            failure(
                FailureKind::Transport,
                "Basecamp creation could not be confirmed",
            ),
            Receipt::default(),
        );
    }
    let prior = decision.prior_send_upper_bound > 0;
    let response = fence.dispatch(|deadline| {
        client.exchange_before(
            call,
            "POST",
            path,
            Some(payload.to_string().into_bytes()),
            Some(deadline),
        )
    });
    let (status, body) = match response {
        Err(_) => {
            return retry(
                FailureKind::Availability,
                "Basecamp dispatch was deferred",
                0.0,
            );
        }
        Ok(Err(error)) if matches!(error.status, 429 | 503) => {
            if fence.record_can_resend().is_err() {
                return retry(
                    FailureKind::Availability,
                    "Basecamp resend checkpoint is unavailable",
                    0.0,
                );
            }
            return retry(error.kind, error.message, error.delay);
        }
        Ok(Err(error)) if error.kind == FailureKind::Authentication && !prior => {
            return failed("defect", error.kind, error.message);
        }
        Ok(Err(error)) => {
            return retry(
                FailureKind::Transport,
                "Basecamp creation outcome is unknown",
                error.delay,
            );
        }
        Ok(Ok(reply)) => reply,
    };
    if status != 201 {
        if !prior && definite_refusal(status, &body) && fence.record_can_resend().is_ok() {
            return failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Basecamp rejected creation",
            );
        }
        return retry(
            FailureKind::Transport,
            "Basecamp creation outcome is unknown",
            0.0,
        );
    }
    match decode(&body) {
        Some(value) => MutationAttempt::branch(branch, value, Receipt::default(), None),
        None => retry(
            FailureKind::Protocol,
            "Invalid Basecamp creation acknowledgement",
            0.0,
        ),
    }
}
fn valid_enrollment_address(value: &str) -> bool {
    fn atom(value: &str) -> bool {
        !value.is_empty()
            && !value.starts_with('.')
            && !value.ends_with('.')
            && !value.contains("..")
            && value
                .chars()
                .all(|ch| ch > ' ' && ch != '\x7f' && !r#"()<>[]:;@,\""#.contains(ch))
    }
    let Some((local, domain)) = value.split_once('@') else {
        return false;
    };
    if !atom(local) {
        return false;
    }
    match domain.strip_prefix('[').and_then(|v| v.strip_suffix(']')) {
        Some(ip) => ip.parse::<std::net::IpAddr>().is_ok(),
        None => atom(domain),
    }
}

/// createProject performs a bounded Basecamp creation through the configured resource API.
pub struct CreateProjectOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for CreateProjectOperation {
    type Input = CreateProjectInput;
    type Output = Project;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateProject::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &CreateProjectInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &CreateProjectInput) -> MutationAttempt<Project> {
        let account = &input.account_id;
        if !valid_id(account) {
            return invalid("createProject");
        }
        let path = format!("/{account}/projects.json");
        if !valid_text(&input.name, &input.description, 10000) {
            return invalid("createProject");
        }
        let mut payload = serde_json::json!({"name":input.name});
        if !input.description.is_empty() {
            payload["description"] = input.description.clone().into();
        }
        create(
            &self.client,
            call,
            self.definition(),
            &path,
            payload,
            "created",
            |reply| {
                let value = resource_json::get_project(reply, "")?;
                (value.name == input.name).then_some(value)
            },
        )
    }
}
/// Configure the createProject Mutation Step, its connection and branch targets.
pub fn new_create_project_step<I>(
    config: MutationStepConfig<I, CreateProjectOperation>,
) -> Result<MutationStep<I, CreateProjectOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// createTodoList performs a bounded Basecamp creation through the configured resource API.
pub struct CreateTodoListOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for CreateTodoListOperation {
    type Input = CreateTodoListInput;
    type Output = TodoList;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateTodoList::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &CreateTodoListInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &CreateTodoListInput) -> MutationAttempt<TodoList> {
        let account = &input.account_id;
        let resource = &input.todo_set_id;
        if !valid_id(account) || !valid_id(resource) {
            return invalid("createTodoList");
        }
        let path = format!("/{account}/todosets/{resource}/todolists.json");
        if !valid_text(&input.name, &input.description, 10000) {
            return invalid("createTodoList");
        }
        let mut payload = serde_json::json!({"name":input.name});
        if !input.description.is_empty() {
            payload["description"] = input.description.clone().into();
        }
        create(
            &self.client,
            call,
            self.definition(),
            &path,
            payload,
            "created",
            |reply| {
                let value = resource_json::get_todo_list(reply, "")?;
                (value.name == input.name).then_some(value)
            },
        )
    }
}
/// Configure the createTodoList Mutation Step, its connection and branch targets.
pub fn new_create_todo_list_step<I>(
    config: MutationStepConfig<I, CreateTodoListOperation>,
) -> Result<MutationStep<I, CreateTodoListOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// createTodo performs a bounded Basecamp creation through the configured resource API.
pub struct CreateTodoOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for CreateTodoOperation {
    type Input = CreateTodoInput;
    type Output = Todo;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateTodo::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &CreateTodoInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &CreateTodoInput) -> MutationAttempt<Todo> {
        let account = &input.account_id;
        let resource = &input.todo_list_id;
        if !valid_id(account) || !valid_id(resource) {
            return invalid("createTodo");
        }
        let path = format!("/{account}/todolists/{resource}/todos.json");
        if !valid_text(&input.content, &input.description, 10000) {
            return invalid("createTodo");
        }
        let mut payload = serde_json::json!({"content":input.content});
        if !input.description.is_empty() {
            payload["description"] = input.description.clone().into();
        }
        for (key, date) in [("due_on", &input.due_on), ("starts_on", &input.starts_on)] {
            if !date.is_empty() {
                if resource_json::instant(date, true).is_none() {
                    return invalid("createTodo");
                }
                payload[key] = date.clone().into();
            }
        }
        for (key, people) in [
            ("assignee_ids", &input.assignee_ids),
            (
                "completion_subscriber_ids",
                &input.completion_subscriber_ids,
            ),
        ] {
            let Some(ids) = people_ids(people.as_deref().unwrap_or_default()) else {
                return invalid("createTodo");
            };
            payload[key] = ids.into();
        }
        create(
            &self.client,
            call,
            self.definition(),
            &path,
            payload,
            "created",
            |reply| {
                let value = resource_json::get_todo(reply, "")?;
                (value.content == input.content).then_some(value)
            },
        )
    }
}
/// Configure the createTodo Mutation Step, its connection and branch targets.
pub fn new_create_todo_step<I>(
    config: MutationStepConfig<I, CreateTodoOperation>,
) -> Result<MutationStep<I, CreateTodoOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// createMessage performs a bounded Basecamp creation through the configured resource API.
pub struct CreateMessageOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for CreateMessageOperation {
    type Input = CreateMessageInput;
    type Output = Message;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateMessage::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &CreateMessageInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &CreateMessageInput) -> MutationAttempt<Message> {
        let account = &input.account_id;
        let resource = &input.message_board_id;
        if !valid_id(account) || !valid_id(resource) {
            return invalid("createMessage");
        }
        let path = format!("/{account}/message_boards/{resource}/messages.json");
        if !valid_text(&input.subject, &input.content, 100000) {
            return invalid("createMessage");
        }
        let mut payload = serde_json::json!({"subject":input.subject});
        if !input.content.is_empty() {
            payload["content"] = input.content.clone().into();
        }
        let status = if input.publish { "active" } else { "drafted" };
        payload["status"] = status.into();
        if let Some(people) = &input.subscriber_ids {
            let Some(ids) = people_ids(people) else {
                return invalid("createMessage");
            };
            payload["subscriptions"] = ids.into();
        }
        create(
            &self.client,
            call,
            self.definition(),
            &path,
            payload,
            "created",
            |reply| {
                let value = resource_json::get_message(reply, "")?;
                (value.subject == input.subject && value.status == status).then_some(value)
            },
        )
    }
}
/// Configure the createMessage Mutation Step, its connection and branch targets.
pub fn new_create_message_step<I>(
    config: MutationStepConfig<I, CreateMessageOperation>,
) -> Result<MutationStep<I, CreateMessageOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// createScheduleEntry performs a bounded Basecamp creation through the configured resource API.
pub struct CreateScheduleEntryOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for CreateScheduleEntryOperation {
    type Input = CreateScheduleEntryInput;
    type Output = ScheduleEntry;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateScheduleEntry::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &CreateScheduleEntryInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(
        &self,
        call: &Call<'_>,
        input: &CreateScheduleEntryInput,
    ) -> MutationAttempt<ScheduleEntry> {
        let account = &input.account_id;
        let resource = &input.schedule_id;
        if !valid_id(account) || !valid_id(resource) {
            return invalid("createScheduleEntry");
        }
        let path = format!("/{account}/schedules/{resource}/entries.json");
        if !valid_text(&input.summary, &input.description, 100000) {
            return invalid("createScheduleEntry");
        }
        let mut payload = serde_json::json!({"summary":input.summary});
        if !input.description.is_empty() {
            payload["description"] = input.description.clone().into();
        }
        let interval = resource_json::instant(&input.starts_at, input.all_day)
            .zip(resource_json::instant(&input.ends_at, input.all_day));
        if !interval.is_some_and(|(start, end)| start <= end) {
            return invalid("createScheduleEntry");
        }
        payload["starts_at"] = input.starts_at.clone().into();
        payload["ends_at"] = input.ends_at.clone().into();
        payload["all_day"] = input.all_day.into();
        payload["status"] = if input.draft { "drafted" } else { "active" }.into();
        if let Some(people) = &input.participant_ids {
            let Some(ids) = people_ids(people) else {
                return invalid("createScheduleEntry");
            };
            payload["participant_ids"] = ids.into();
        }
        create(
            &self.client,
            call,
            self.definition(),
            &path,
            payload,
            "created",
            |reply| {
                let value = resource_json::get_schedule_entry(reply, "")?;
                (value.summary == input.summary).then_some(value)
            },
        )
    }
}
/// Configure the createScheduleEntry Mutation Step, its connection and branch targets.
pub fn new_create_schedule_entry_step<I>(
    config: MutationStepConfig<I, CreateScheduleEntryOperation>,
) -> Result<MutationStep<I, CreateScheduleEntryOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// enrollPerson performs a bounded Basecamp creation through the configured resource API.
pub struct EnrollPersonOperation {
    client: Arc<BasecampHttpClient>,
}
impl Mutation for EnrollPersonOperation {
    type Input = EnrollPersonInput;
    type Output = EnrollmentResult;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::EnrollPerson::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &EnrollPersonInput) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }
    fn invoke(
        &self,
        call: &Call<'_>,
        input: &EnrollPersonInput,
    ) -> MutationAttempt<EnrollmentResult> {
        let account = &input.account_id;
        if !valid_id(account) {
            return invalid("enrollPerson");
        }
        let path = format!("/{account}/account/enrollments/people.json");
        if !valid_text(&input.name, "", 0) || !valid_enrollment_address(&input.email_address) {
            return invalid("enrollPerson");
        }
        let mut payload =
            serde_json::json!({"people":[{"name":input.name,"email_address":input.email_address}]});
        if let Some(people) = input.project_ids.as_deref().filter(|p| !p.is_empty()) {
            let Some(ids) = people_ids(people) else {
                return invalid("enrollPerson");
            };
            payload["project_ids"] = ids.into();
        }
        if let Some(notify) = input.notify {
            payload["notify"] = notify.into();
        }
        create(
            &self.client,
            call,
            self.definition(),
            &path,
            payload,
            "enrolled",
            |reply| resource_json::enrollment(reply, &input.name),
        )
    }
}
/// Configure the enrollPerson Mutation Step, its connection and branch targets.
pub fn new_enroll_person_step<I>(
    config: MutationStepConfig<I, EnrollPersonOperation>,
) -> Result<MutationStep<I, EnrollPersonOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
