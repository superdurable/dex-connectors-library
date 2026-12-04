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

/// RepositionTodoInput sets one to-do's absolute position and optional new parent.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct RepositionTodoInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// TodoID comes from getTodo or listTodos.
    pub todo_id: String,
    /// Position is one or greater.
    pub position: i64,
    /// ParentID is a to-do list or to-do set ID in the same project; blank retains the parent.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub parent_id: String,
}

/// RepositionTodoListInput sets a list's one-based position.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct RepositionTodoListInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// TodoListID comes from listTodoLists.
    pub todo_list_id: String,
    /// Position counts incomplete lists and starts at one.
    pub position: i64,
}

/// ProjectActionResult identifies the project and its requested status.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ProjectActionResult {
    /// ProjectID is the selected project.
    pub project_id: String,
    /// Status is archived, active, or trashed.
    pub status: String,
}

/// MessageActionResult identifies a message and applied state change.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct MessageActionResult {
    /// MessageID is the selected message.
    pub message_id: String,
    /// Status names the applied action.
    pub status: String,
}

/// TodoActionResult identifies the to-do and requested state change.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TodoActionResult {
    /// TodoID is the selected to-do.
    pub todo_id: String,
    /// Status names the applied action.
    pub status: String,
}

/// TodoListActionResult identifies the list and applied action.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TodoListActionResult {
    /// TodoListID is the selected to-do list.
    pub todo_list_id: String,
    /// Status names the applied action.
    pub status: String,
}

/// ScheduleEntryActionResult identifies the entry and applied action.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ScheduleEntryActionResult {
    /// EntryID is the selected entry.
    pub entry_id: String,
    /// Status names the applied action.
    pub status: String,
}

/// UpdateProjectInput replaces the selected project's name and description.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateProjectInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// ProjectID comes from listProjects.
    pub project_id: String,
    /// Name is the non-blank replacement name.
    pub name: String,
    /// Description replaces the existing description; blank clears it.
    pub description: String,
}

/// UpdateTodoListInput replaces the title and description.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateTodoListInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// TodoListID comes from listTodoLists.
    pub todo_list_id: String,
    /// Name is the non-blank replacement title.
    pub name: String,
    /// Description is replacement rich text; blank clears it.
    pub description: String,
}

/// UpdateMessageInput replaces a message's subject and content.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateMessageInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// MessageID comes from listMessages.
    pub message_id: String,
    /// Subject is the non-blank replacement title.
    pub subject: String,
    /// Content is replacement rich text; blank clears it.
    pub content: String,
}

/// ProjectPersonAccessInput identifies an existing person and project.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ProjectPersonAccessInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// ProjectID comes from listProjects.
    pub project_id: String,
    /// PersonID comes from listPeople.
    pub person_id: String,
}

/// Passing empty lists clears assignments and subscribers.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateTodoInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// TodoID comes from getTodo or listTodos.
    pub todo_id: String,
    /// Content is the replacement title.
    pub content: String,
    /// Description is replacement rich text; blank clears it.
    pub description: String,
    /// DueOn is an optional YYYY-MM-DD date; blank clears it.
    pub due_on: String,
    /// StartsOn is an optional YYYY-MM-DD date; blank clears it.
    pub starts_on: String,
    /// AssigneeIDs is the complete person ID list; an empty list clears it.
    pub assignee_ids: Option<Vec<String>>,
    /// CompletionSubscriberIDs is the complete notification list; empty clears it.
    pub completion_subscriber_ids: Option<Vec<String>>,
}

/// UpdateScheduleEntryInput replaces the selected entry's core fields.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateScheduleEntryInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// EntryID comes from listScheduleEntries.
    pub entry_id: String,
    /// Summary is the non-blank replacement title.
    pub summary: String,
    /// Description is replacement rich text; blank clears it.
    pub description: String,
    /// StartsAt is RFC3339, or YYYY-MM-DD when AllDay is true.
    pub starts_at: String,
    /// EndsAt is RFC3339, or YYYY-MM-DD when AllDay is true.
    pub ends_at: String,
    /// AllDay treats StartsAt and EndsAt as calendar dates.
    pub all_day: bool,
    /// Status preserves active or drafted publication state.
    pub status: String,
    /// ParticipantIDs replaces the participant list when provided; nil preserves it.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub participant_ids: Option<Vec<String>>,
}

/// ProjectPersonAccessResult identifies the requested membership state.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ProjectPersonAccessResult {
    /// ProjectID is the selected project.
    pub project_id: String,
    /// PersonID is the selected person.
    pub person_id: String,
    /// Access is granted or revoked.
    pub access: String,
}

/// CreateProjectInput supplies the account, project name, and description.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateProjectInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// Name is the non-blank project name.
    pub name: String,
    /// Description is optional project context.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
}

/// CreateTodoListInput supplies a to-do set and initial title.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateTodoListInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// TodoSetID comes from getProject.
    pub todo_set_id: String,
    /// Name is the non-blank list title.
    pub name: String,
    /// Description is optional rich text.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
}

/// CreateTodoInput supplies a to-do list and its initial fields.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateTodoInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// TodoListID comes from the project's to-do set.
    pub todo_list_id: String,
    /// Content is a non-blank to-do title.
    pub content: String,
    /// Description is optional rich text.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// DueOn is an optional YYYY-MM-DD due date.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub due_on: String,
    /// StartsOn is an optional YYYY-MM-DD start date.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub starts_on: String,
    /// AssigneeIDs are Basecamp person IDs.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub assignee_ids: Option<Vec<String>>,
    /// CompletionSubscriberIDs are people notified on completion.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub completion_subscriber_ids: Option<Vec<String>>,
}

/// CreateMessageInput supplies a message board and initial content.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateMessageInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// MessageBoardID comes from getProject.
    pub message_board_id: String,
    /// Subject is a non-blank title.
    pub subject: String,
    /// Content is optional rich text.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub content: String,
    /// Publish posts immediately when true; false saves a draft without notifying.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub publish: bool,
    /// SubscriberIDs are notified on publication; nil uses Basecamp's all-project default.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub subscriber_ids: Option<Vec<String>>,
}

/// CreateScheduleEntryInput supplies a calendar and interval.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateScheduleEntryInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// ScheduleID comes from getProject.
    pub schedule_id: String,
    /// Summary is the non-blank entry title.
    pub summary: String,
    /// Description is optional rich text.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// StartsAt is RFC3339, or YYYY-MM-DD when AllDay is true.
    pub starts_at: String,
    /// EndsAt is RFC3339, or YYYY-MM-DD when AllDay is true.
    pub ends_at: String,
    /// AllDay treats StartsAt and EndsAt as calendar dates.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub all_day: bool,
    /// Draft creates without publishing when true.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub draft: bool,
    /// ParticipantIDs are Basecamp person IDs.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub participant_ids: Option<Vec<String>>,
}

/// EnrollPersonInput invites or re-enrolls a person by email.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct EnrollPersonInput {
    /// AccountID comes from listAccounts.
    pub account_id: String,
    /// Name is the person's non-blank display name.
    pub name: String,
    /// EmailAddress is a deliverable email address; it is not a credential.
    pub email_address: String,
    /// ProjectIDs optionally grant visible projects during enrollment.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub project_ids: Option<Vec<String>>,
    /// Notify controls invitation email; nil uses Basecamp's true default.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub notify: Option<bool>,
}

/// EnrollmentResult identifies the enrolled person and provider disposition.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct EnrollmentResult {
    /// Person is the enrolled or existing account person.
    pub person: Person,
    /// Status is created or existing.
    pub status: String,
}
