// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::*;
use sdk::projectconfig::LoadedProject;

/// Basecamp 3 resource queries sharing the resource origin, transport and credential provider.
pub struct ResourceQueries {
    client: Arc<BasecampHttpClient>,
}
impl ResourceQueries {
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
    /// Bind the listProjects Query to this connection.
    pub fn list_projects(&self) -> ListProjectsOperation {
        ListProjectsOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the getProject Query to this connection.
    pub fn get_project(&self) -> GetProjectOperation {
        GetProjectOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the listTodos Query to this connection.
    pub fn list_todos(&self) -> ListTodosOperation {
        ListTodosOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the getTodo Query to this connection.
    pub fn get_todo(&self) -> GetTodoOperation {
        GetTodoOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the listPeople Query to this connection.
    pub fn list_people(&self) -> ListPeopleOperation {
        ListPeopleOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the listProjectPeople Query to this connection.
    pub fn list_project_people(&self) -> ListProjectPeopleOperation {
        ListProjectPeopleOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the getPerson Query to this connection.
    pub fn get_person(&self) -> GetPersonOperation {
        GetPersonOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the listTodoLists Query to this connection.
    pub fn list_todo_lists(&self) -> ListTodoListsOperation {
        ListTodoListsOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the getTodoList Query to this connection.
    pub fn get_todo_list(&self) -> GetTodoListOperation {
        GetTodoListOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the listMessages Query to this connection.
    pub fn list_messages(&self) -> ListMessagesOperation {
        ListMessagesOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the getMessage Query to this connection.
    pub fn get_message(&self) -> GetMessageOperation {
        GetMessageOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the listScheduleEntries Query to this connection.
    pub fn list_schedule_entries(&self) -> ListScheduleEntriesOperation {
        ListScheduleEntriesOperation {
            client: self.client.clone(),
        }
    }
    /// Bind the getScheduleEntry Query to this connection.
    pub fn get_schedule_entry(&self) -> GetScheduleEntryOperation {
        GetScheduleEntryOperation {
            client: self.client.clone(),
        }
    }
}

pub(super) fn valid_id(value: &str) -> bool {
    !value.is_empty()
        && value.len() <= 16
        && !value.starts_with('0')
        && value.bytes().all(|digit| digit.is_ascii_digit())
}

/// listProjects reads the Basecamp 3 resource API once per Execute attempt.
pub struct ListProjectsOperation {
    client: Arc<BasecampHttpClient>,
}
impl Query for ListProjectsOperation {
    type Input = ListProjectsInput;
    type Output = ProjectsPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListProjects::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &ListProjectsInput) -> QueryAttempt<ProjectsPage> {
        if !valid_id(&input.account_id) {
            return rejected(
                "listProjects",
                "defect",
                FailureKind::Validation,
                "Invalid Basecamp resource ID",
            );
        }
        self.client.read(
            call,
            "listProjects",
            &format!("/{}/projects.json", input.account_id),
            false,
            resource_json::list_projects,
        )
    }
}
/// Build the listProjects Query Step with the application’s input mapping and branch targets.
pub fn new_list_projects_step<I>(
    config: QueryStepConfig<I, ListProjectsOperation>,
) -> Result<QueryStep<I, ListProjectsOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

/// getProject reads the Basecamp 3 resource API once per Execute attempt.
pub struct GetProjectOperation {
    client: Arc<BasecampHttpClient>,
}
impl Query for GetProjectOperation {
    type Input = GetProjectInput;
    type Output = Project;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetProject::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &GetProjectInput) -> QueryAttempt<Project> {
        if !valid_id(&input.account_id) || !valid_id(&input.project_id) {
            return rejected(
                "getProject",
                "defect",
                FailureKind::Validation,
                "Invalid Basecamp resource ID",
            );
        }
        self.client.read(
            call,
            "getProject",
            &format!("/{}/projects/{}.json", input.account_id, input.project_id),
            true,
            |body| resource_json::get_project(body, &input.project_id),
        )
    }
}
/// Build the getProject Query Step with the application’s input mapping and branch targets.
pub fn new_get_project_step<I>(
    config: QueryStepConfig<I, GetProjectOperation>,
) -> Result<QueryStep<I, GetProjectOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

/// listTodos reads the Basecamp 3 resource API once per Execute attempt.
pub struct ListTodosOperation {
    client: Arc<BasecampHttpClient>,
}
impl Query for ListTodosOperation {
    type Input = ListTodosInput;
    type Output = TodosPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListTodos::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &ListTodosInput) -> QueryAttempt<TodosPage> {
        if !valid_id(&input.account_id) || !valid_id(&input.todo_list_id) {
            return rejected(
                "listTodos",
                "defect",
                FailureKind::Validation,
                "Invalid Basecamp resource ID",
            );
        }
        self.client.read(
            call,
            "listTodos",
            &format!(
                "/{}/todolists/{}/todos.json",
                input.account_id, input.todo_list_id
            ),
            false,
            resource_json::list_todos,
        )
    }
}
/// Build the listTodos Query Step with the application’s input mapping and branch targets.
pub fn new_list_todos_step<I>(
    config: QueryStepConfig<I, ListTodosOperation>,
) -> Result<QueryStep<I, ListTodosOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

/// getTodo reads the Basecamp 3 resource API once per Execute attempt.
pub struct GetTodoOperation {
    client: Arc<BasecampHttpClient>,
}
impl Query for GetTodoOperation {
    type Input = GetTodoInput;
    type Output = Todo;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetTodo::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &GetTodoInput) -> QueryAttempt<Todo> {
        if !valid_id(&input.account_id) || !valid_id(&input.todo_id) {
            return rejected(
                "getTodo",
                "defect",
                FailureKind::Validation,
                "Invalid Basecamp resource ID",
            );
        }
        self.client.read(
            call,
            "getTodo",
            &format!("/{}/todos/{}.json", input.account_id, input.todo_id),
            true,
            |body| resource_json::get_todo(body, &input.todo_id),
        )
    }
}
/// Build the getTodo Query Step with the application’s input mapping and branch targets.
pub fn new_get_todo_step<I>(
    config: QueryStepConfig<I, GetTodoOperation>,
) -> Result<QueryStep<I, GetTodoOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

/// listPeople reads the Basecamp 3 resource API once per Execute attempt.
pub struct ListPeopleOperation {
    client: Arc<BasecampHttpClient>,
}
impl Query for ListPeopleOperation {
    type Input = ListPeopleInput;
    type Output = PeoplePage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListPeople::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &ListPeopleInput) -> QueryAttempt<PeoplePage> {
        if !valid_id(&input.account_id) {
            return rejected(
                "listPeople",
                "defect",
                FailureKind::Validation,
                "Invalid Basecamp resource ID",
            );
        }
        self.client.read(
            call,
            "listPeople",
            &format!("/{}/people.json", input.account_id),
            false,
            resource_json::list_people,
        )
    }
}
/// Build the listPeople Query Step with the application’s input mapping and branch targets.
pub fn new_list_people_step<I>(
    config: QueryStepConfig<I, ListPeopleOperation>,
) -> Result<QueryStep<I, ListPeopleOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

/// listProjectPeople reads the Basecamp 3 resource API once per Execute attempt.
pub struct ListProjectPeopleOperation {
    client: Arc<BasecampHttpClient>,
}
impl Query for ListProjectPeopleOperation {
    type Input = ListProjectPeopleInput;
    type Output = PeoplePage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListProjectPeople::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &ListProjectPeopleInput) -> QueryAttempt<PeoplePage> {
        if !valid_id(&input.account_id) || !valid_id(&input.project_id) {
            return rejected(
                "listProjectPeople",
                "defect",
                FailureKind::Validation,
                "Invalid Basecamp resource ID",
            );
        }
        self.client.read(
            call,
            "listProjectPeople",
            &format!(
                "/{}/projects/{}/people.json",
                input.account_id, input.project_id
            ),
            false,
            resource_json::list_people,
        )
    }
}
/// Build the listProjectPeople Query Step with the application’s input mapping and branch targets.
pub fn new_list_project_people_step<I>(
    config: QueryStepConfig<I, ListProjectPeopleOperation>,
) -> Result<QueryStep<I, ListProjectPeopleOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

/// getPerson reads the Basecamp 3 resource API once per Execute attempt.
pub struct GetPersonOperation {
    client: Arc<BasecampHttpClient>,
}
impl Query for GetPersonOperation {
    type Input = GetPersonInput;
    type Output = Person;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetPerson::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &GetPersonInput) -> QueryAttempt<Person> {
        if !valid_id(&input.account_id) || !valid_id(&input.person_id) {
            return rejected(
                "getPerson",
                "defect",
                FailureKind::Validation,
                "Invalid Basecamp resource ID",
            );
        }
        self.client.read(
            call,
            "getPerson",
            &format!("/{}/people/{}.json", input.account_id, input.person_id),
            true,
            |body| resource_json::get_person(body, &input.person_id),
        )
    }
}
/// Build the getPerson Query Step with the application’s input mapping and branch targets.
pub fn new_get_person_step<I>(
    config: QueryStepConfig<I, GetPersonOperation>,
) -> Result<QueryStep<I, GetPersonOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

/// listTodoLists reads the Basecamp 3 resource API once per Execute attempt.
pub struct ListTodoListsOperation {
    client: Arc<BasecampHttpClient>,
}
impl Query for ListTodoListsOperation {
    type Input = ListTodoListsInput;
    type Output = TodoListsPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListTodoLists::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &ListTodoListsInput) -> QueryAttempt<TodoListsPage> {
        if !valid_id(&input.account_id) || !valid_id(&input.todo_set_id) {
            return rejected(
                "listTodoLists",
                "defect",
                FailureKind::Validation,
                "Invalid Basecamp resource ID",
            );
        }
        self.client.read(
            call,
            "listTodoLists",
            &format!(
                "/{}/todosets/{}/todolists.json",
                input.account_id, input.todo_set_id
            ),
            false,
            resource_json::list_todo_lists,
        )
    }
}
/// Build the listTodoLists Query Step with the application’s input mapping and branch targets.
pub fn new_list_todo_lists_step<I>(
    config: QueryStepConfig<I, ListTodoListsOperation>,
) -> Result<QueryStep<I, ListTodoListsOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

/// getTodoList reads the Basecamp 3 resource API once per Execute attempt.
pub struct GetTodoListOperation {
    client: Arc<BasecampHttpClient>,
}
impl Query for GetTodoListOperation {
    type Input = GetTodoListInput;
    type Output = TodoList;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetTodoList::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &GetTodoListInput) -> QueryAttempt<TodoList> {
        if !valid_id(&input.account_id) || !valid_id(&input.todo_list_id) {
            return rejected(
                "getTodoList",
                "defect",
                FailureKind::Validation,
                "Invalid Basecamp resource ID",
            );
        }
        self.client.read(
            call,
            "getTodoList",
            &format!(
                "/{}/todolists/{}.json",
                input.account_id, input.todo_list_id
            ),
            true,
            |body| resource_json::get_todo_list(body, &input.todo_list_id),
        )
    }
}
/// Build the getTodoList Query Step with the application’s input mapping and branch targets.
pub fn new_get_todo_list_step<I>(
    config: QueryStepConfig<I, GetTodoListOperation>,
) -> Result<QueryStep<I, GetTodoListOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

/// listMessages reads the Basecamp 3 resource API once per Execute attempt.
pub struct ListMessagesOperation {
    client: Arc<BasecampHttpClient>,
}
impl Query for ListMessagesOperation {
    type Input = ListMessagesInput;
    type Output = MessagesPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListMessages::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &ListMessagesInput) -> QueryAttempt<MessagesPage> {
        if !valid_id(&input.account_id) || !valid_id(&input.message_board_id) {
            return rejected(
                "listMessages",
                "defect",
                FailureKind::Validation,
                "Invalid Basecamp resource ID",
            );
        }
        self.client.read(
            call,
            "listMessages",
            &format!(
                "/{}/message_boards/{}/messages.json",
                input.account_id, input.message_board_id
            ),
            false,
            resource_json::list_messages,
        )
    }
}
/// Build the listMessages Query Step with the application’s input mapping and branch targets.
pub fn new_list_messages_step<I>(
    config: QueryStepConfig<I, ListMessagesOperation>,
) -> Result<QueryStep<I, ListMessagesOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

/// getMessage reads the Basecamp 3 resource API once per Execute attempt.
pub struct GetMessageOperation {
    client: Arc<BasecampHttpClient>,
}
impl Query for GetMessageOperation {
    type Input = GetMessageInput;
    type Output = Message;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetMessage::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &GetMessageInput) -> QueryAttempt<Message> {
        if !valid_id(&input.account_id) || !valid_id(&input.message_id) {
            return rejected(
                "getMessage",
                "defect",
                FailureKind::Validation,
                "Invalid Basecamp resource ID",
            );
        }
        self.client.read(
            call,
            "getMessage",
            &format!("/{}/messages/{}.json", input.account_id, input.message_id),
            true,
            |body| resource_json::get_message(body, &input.message_id),
        )
    }
}
/// Build the getMessage Query Step with the application’s input mapping and branch targets.
pub fn new_get_message_step<I>(
    config: QueryStepConfig<I, GetMessageOperation>,
) -> Result<QueryStep<I, GetMessageOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

/// listScheduleEntries reads the Basecamp 3 resource API once per Execute attempt.
pub struct ListScheduleEntriesOperation {
    client: Arc<BasecampHttpClient>,
}
impl Query for ListScheduleEntriesOperation {
    type Input = ListScheduleEntriesInput;
    type Output = ScheduleEntriesPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListScheduleEntries::definition()
    }
    fn invoke(
        &self,
        call: &Call<'_>,
        input: &ListScheduleEntriesInput,
    ) -> QueryAttempt<ScheduleEntriesPage> {
        if !valid_id(&input.account_id) || !valid_id(&input.schedule_id) {
            return rejected(
                "listScheduleEntries",
                "defect",
                FailureKind::Validation,
                "Invalid Basecamp resource ID",
            );
        }
        self.client.read(
            call,
            "listScheduleEntries",
            &format!(
                "/{}/schedules/{}/entries.json",
                input.account_id, input.schedule_id
            ),
            false,
            resource_json::list_schedule_entries,
        )
    }
}
/// Build the listScheduleEntries Query Step with the application’s input mapping and branch targets.
pub fn new_list_schedule_entries_step<I>(
    config: QueryStepConfig<I, ListScheduleEntriesOperation>,
) -> Result<QueryStep<I, ListScheduleEntriesOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

/// getScheduleEntry reads the Basecamp 3 resource API once per Execute attempt.
pub struct GetScheduleEntryOperation {
    client: Arc<BasecampHttpClient>,
}
impl Query for GetScheduleEntryOperation {
    type Input = GetScheduleEntryInput;
    type Output = ScheduleEntry;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetScheduleEntry::definition()
    }
    fn invoke(
        &self,
        call: &Call<'_>,
        input: &GetScheduleEntryInput,
    ) -> QueryAttempt<ScheduleEntry> {
        if !valid_id(&input.account_id) || !valid_id(&input.entry_id) {
            return rejected(
                "getScheduleEntry",
                "defect",
                FailureKind::Validation,
                "Invalid Basecamp resource ID",
            );
        }
        self.client.read(
            call,
            "getScheduleEntry",
            &format!(
                "/{}/schedule_entries/{}.json",
                input.account_id, input.entry_id
            ),
            true,
            |body| resource_json::get_schedule_entry(body, &input.entry_id),
        )
    }
}
/// Build the getScheduleEntry Query Step with the application’s input mapping and branch targets.
pub fn new_get_schedule_entry_step<I>(
    config: QueryStepConfig<I, GetScheduleEntryOperation>,
) -> Result<QueryStep<I, GetScheduleEntryOperation>, ValidationError> {
    if config.connection.provider != "basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
