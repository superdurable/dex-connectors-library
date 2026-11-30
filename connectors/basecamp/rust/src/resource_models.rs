// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// ListProjectsInput identifies the Basecamp account.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListProjectsInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
}

/// GetProjectInput identifies one project in an account.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetProjectInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// ProjectID comes from listProjects.
    pub project_id: String,
}

/// ListTodosInput identifies a to-do list in an account.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListTodosInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// TodoListID comes from the project's to-do set.
    pub todo_list_id: String,
}

/// GetTodoInput identifies one to-do in an account.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetTodoInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// TodoID comes from a to-do list or another Basecamp result.
    pub todo_id: String,
}

/// ListPeopleInput selects one account's people.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListPeopleInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
}

/// ListProjectPeopleInput selects one project's active people.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListProjectPeopleInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// ProjectID comes from listProjects.
    pub project_id: String,
}

/// GetPersonInput identifies one person.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetPersonInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// PersonID comes from listPeople or project membership.
    pub person_id: String,
}

/// ListTodoListsInput identifies a to-do set.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListTodoListsInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// TodoSetID comes from getProject or the project dock.
    pub todo_set_id: String,
}

/// GetTodoListInput identifies one to-do list.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetTodoListInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// TodoListID comes from listTodoLists or a Basecamp URL.
    pub todo_list_id: String,
}

/// ListMessagesInput identifies one message board.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListMessagesInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// MessageBoardID comes from getProject's dock.
    pub message_board_id: String,
}

/// GetMessageInput identifies one message.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetMessageInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// MessageID comes from listMessages or a Basecamp URL.
    pub message_id: String,
}

/// ListScheduleEntriesInput identifies one project calendar.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListScheduleEntriesInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// ScheduleID comes from getProject's dock.
    pub schedule_id: String,
}

/// GetScheduleEntryInput identifies one calendar entry.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetScheduleEntryInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// EntryID comes from listScheduleEntries or a Basecamp URL.
    pub entry_id: String,
}

/// Project contains a Basecamp project identity and name.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Project {
    /// ID is the numeric project ID.
    pub id: String,
    /// Name is the current project name.
    pub name: String,
    /// TodoSetID identifies the project's to-do set from its dock, when present.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub todo_set_id: String,
    /// MessageBoardID identifies the project's message board from its dock, when present.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub message_board_id: String,
    /// ScheduleID identifies the project's calendar from its dock, when present.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub schedule_id: String,
}

/// ProjectsPage contains one provider page of active projects.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ProjectsPage {
    /// Projects are the visible projects on this page.
    pub projects: Vec<Project>,
}

/// Todo contains a Basecamp to-do identity and completion state.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Todo {
    /// ID is the numeric to-do ID.
    pub id: String,
    /// Content is the to-do title.
    pub content: String,
    /// Completed reports whether the to-do is complete.
    pub completed: bool,
    /// Description is provider rich text for the to-do.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// DueOn is the optional ISO date due date.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub due_on: String,
    /// StartsOn is the optional ISO start date.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub starts_on: String,
    /// AssigneeIDs are the people assigned to this to-do.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub assignee_ids: Vec<String>,
    /// CompletionSubscriberIDs are people notified at completion.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub completion_subscriber_ids: Vec<String>,
}

/// TodosPage contains one provider page of pending to-dos.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TodosPage {
    /// Todos are the visible to-dos on this page.
    pub todos: Vec<Todo>,
}

/// Person contains a Basecamp person identity and visible profile fields.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Person {
    /// ID is the numeric person ID.
    pub id: String,
    /// Name is the person's display name.
    pub name: String,
    /// EmailAddress may be redacted by Basecamp for non-admin callers.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub email_address: String,
}

/// PeoplePage contains one provider page of people.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct PeoplePage {
    /// People are visible to the authorized identity.
    pub people: Vec<Person>,
}

/// TodoList contains one Basecamp to-do list identity and display fields.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TodoList {
    /// ID is the numeric to-do list ID.
    pub id: String,
    /// Name is the to-do list title.
    pub name: String,
    /// Description is optional rich text.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
}

/// TodoListsPage contains one provider page of to-do lists.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TodoListsPage {
    /// TodoLists are the visible lists on this page.
    pub todo_lists: Vec<TodoList>,
}

/// Message contains one Basecamp message identity and display content.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Message {
    /// ID is the numeric message ID.
    pub id: String,
    /// Subject is the message title.
    pub subject: String,
    /// Content is provider rich text.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub content: String,
    /// Status is drafted or active.
    pub status: String,
}

/// MessagesPage contains one provider page of messages.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct MessagesPage {
    /// Messages are active posts on this page.
    pub messages: Vec<Message>,
}

/// ScheduleEntry contains one Basecamp calendar entry.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ScheduleEntry {
    /// ID is the numeric entry ID.
    pub id: String,
    /// Summary is the entry title.
    pub summary: String,
    /// Description is optional rich text.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// StartsAt is an ISO 8601 date-time or all-day date.
    pub starts_at: String,
    /// EndsAt is an ISO 8601 date-time or all-day date.
    pub ends_at: String,
    /// AllDay reports whether only dates carry meaning.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub all_day: bool,
    /// Status is active or drafted.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub status: String,
}

/// ScheduleEntriesPage contains one provider page of calendar entries.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ScheduleEntriesPage {
    /// Entries are visible calendar entries on this page.
    pub entries: Vec<ScheduleEntry>,
}
