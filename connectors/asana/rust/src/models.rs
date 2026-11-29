// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::Rfc3339NanoTimestamp;
use serde::{Deserialize, Serialize};

/// GetTaskInput identifies one task.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetTaskInput {
    /// TaskID is the task's gid, the number in its Asana URL, such as 1204567890123456.
    pub task_id: String,
}

/// ListTasksInput selects one page of tasks. Set exactly one of ProjectID and SectionID, and at most one of IsIncompleteOnly and CompletedSince.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListTasksInput {
    /// ProjectID lists the tasks of this project gid.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub project_id: String,
    /// SectionID lists the tasks of this section gid.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub section_id: String,
    /// IsIncompleteOnly lists only incomplete tasks.
    #[serde(skip_serializing_if = "is_false")]
    pub is_incomplete_only: bool,
    /// CompletedSince lists incomplete tasks plus tasks completed at or after this time.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub completed_since: Option<Rfc3339NanoTimestamp>,
    /// ModifiedSince lists only tasks that changed at or after this time. Asana counts assigning, renaming, completing, commenting on, or adding the task to a project as a change.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub modified_since: Option<Rfc3339NanoTimestamp>,
    /// PageSize is the number of tasks to request, 1 to 100; zero requests 50.
    #[serde(skip_serializing_if = "is_zero")]
    pub page_size: i64,
    /// Offset continues a previous list with the same filters; blank reads the first page. Asana expires offset tokens after some time.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub offset: String,
}

/// ListTasksOutput is one page of tasks in Asana's order.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListTasksOutput {
    /// Tasks lists the page's tasks without notes or custom field values.
    pub tasks: Vec<Task>,
    /// NextOffset continues the list; it is empty on the last page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_offset: String,
}

/// Task is the connector's view of one Asana task. Asana's own status vocabulary is the completed flag; section membership carries the workflow state, so moving a task between sections is its status change.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Task {
    /// ID is the task's Asana gid, a decimal string.
    pub id: String,
    /// Name is the task name.
    pub name: String,
    /// ResourceSubtype is default_task, milestone, approval, or another Asana task subtype.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub resource_subtype: String,
    /// IsCompleted reports a completed task.
    pub is_completed: bool,
    /// CompletedAt is when the task was completed, or nil while it is incomplete.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub completed_at: Option<Rfc3339NanoTimestamp>,
    /// Assignee is the assigned user, or nil for an unassigned task. Email addresses are never read.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub assignee: Option<UserReference>,
    /// DueOn is the due date as YYYY-MM-DD, or empty.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub due_on: String,
    /// DueAt is the due date and time, set only for a task with a due time.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub due_at: Option<Rfc3339NanoTimestamp>,
    /// StartOn is the start date as YYYY-MM-DD, or empty.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub start_on: String,
    /// Memberships lists up to 20 projects that hold the task and the section of each.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub memberships: Vec<TaskMembership>,
    /// Parent is the parent task of a subtask, or nil.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub parent: Option<TaskReference>,
    /// Workspace is the task's workspace, returned by getTask and updateTask only.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub workspace: Option<WorkspaceReference>,
    /// Notes is the plain-text description, returned by getTask and updateTask only, at most 65536 characters.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub notes: String,
    /// IsNotesTruncated reports that Notes stopped at 65536 characters.
    #[serde(skip_serializing_if = "is_false")]
    pub is_notes_truncated: bool,
    /// CustomFields lists up to 50 custom field values, returned by getTask and updateTask only.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub custom_fields: Vec<CustomFieldValue>,
    /// PermalinkURL is the task's Asana web URL.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub permalink_url: String,
    /// CreatedAt is when the task was created.
    pub created_at: Rfc3339NanoTimestamp,
    /// ModifiedAt is when the task, or an association such as a project or comment, last changed.
    pub modified_at: Rfc3339NanoTimestamp,
}

/// TaskMembership is one project that holds a task, with the task's section in it.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TaskMembership {
    /// Project is the project.
    pub project: ProjectReference,
    /// Section is the task's section in the project, or nil when Asana reports none.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub section: Option<SectionReference>,
}

/// UserReference identifies an Asana user by gid and display name.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UserReference {
    /// ID is the user's gid.
    pub id: String,
    /// Name is the user's display name.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub name: String,
}

/// ProjectReference identifies an Asana project.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ProjectReference {
    /// ID is the project's gid.
    pub id: String,
    /// Name is the project name.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub name: String,
}

/// SectionReference identifies a section of a project.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SectionReference {
    /// ID is the section's gid.
    pub id: String,
    /// Name is the section name, such as Approved.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub name: String,
}

/// WorkspaceReference identifies an Asana workspace or organization.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct WorkspaceReference {
    /// ID is the workspace's gid.
    pub id: String,
    /// Name is the workspace name.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub name: String,
}

/// TaskReference identifies another task, such as a parent.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TaskReference {
    /// ID is the task's gid.
    pub id: String,
    /// Name is the task name.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub name: String,
}

/// CustomFieldValue is one custom field's value on a task. DisplayValue is Asana's text rendering for every field type; the typed value is set for text, number, enum, and multi-enum fields.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CustomFieldValue {
    /// ID is the custom field's gid.
    pub id: String,
    /// Name is the custom field name.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub name: String,
    /// Type is Asana's resource_subtype, such as text, number, enum, multi_enum, date, or people.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub r#type: String,
    /// DisplayValue is the value as Asana displays it, or empty for an unset field.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub display_value: String,
    /// TextValue is a text field's value.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub text_value: Option<String>,
    /// NumberValue is a number field's value.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub number_value: Option<f64>,
    /// EnumOption is an enum field's selected option.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub enum_option: Option<EnumOptionReference>,
    /// MultiEnumOptions lists a multi-enum field's selected options.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub multi_enum_options: Vec<EnumOptionReference>,
}

/// EnumOptionReference identifies one option of an enum or multi-enum custom field.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct EnumOptionReference {
    /// ID is the enum option's gid.
    pub id: String,
    /// Name is the option name, such as High.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub name: String,
}

fn is_false(value: &bool) -> bool {
    !*value
}
fn is_zero(value: &i64) -> bool {
    *value == 0
}

/// One field replacement on a task. Supply exactly one typed value.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CustomFieldValueInput {
    /// Decimal custom field GID.
    pub custom_field_id: String,
    /// Replace a text value, including the empty string.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub text: Option<String>,
    /// Replace a numeric field with a finite value.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub number: Option<f64>,
    /// Select one enum option by its GID.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub enum_option_id: String,
    /// Replace up to fifty enum selections. An empty list clears all selections.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub multi_enum_option_ids: Option<Vec<String>>,
}

/// Absolute changes to one task. Supply at least one change or a target section.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateTaskInput {
    /// Decimal task GID.
    pub task_id: String,
    /// Complete or reopen the task. Omission preserves its state.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub is_completed: Option<bool>,
    /// Assign to a GID, email, or `me`. A blank value removes the assignment.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub assignee_id: Option<String>,
    /// Calendar due date in YYYY-MM-DD form. A blank value clears the date.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub due_on: Option<String>,
    /// Replace up to twenty custom field values.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub custom_fields: Vec<CustomFieldValueInput>,
    /// Move the task to the top of this section before changing fields.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub section_id: String,
}

/// Result of updating one Asana task.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateTaskOutput {
    /// GID of the requested task.
    pub task_id: String,
    /// Task returned after the changes, present on the updated branch.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub task: Option<Task>,
    /// Whether Asana confirmed a section move during the attempt.
    #[serde(skip_serializing_if = "is_false")]
    pub is_moved_to_section: bool,
}

/// CreateTaskInput describes one task. Set exactly one of ProjectID and WorkspaceID; SectionID requires ProjectID.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateTaskInput {
    /// Name is the one-line task name, at most 1024 characters.
    pub name: String,
    /// Notes is the plain-text description, at most 65536 characters; blank sends none.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub notes: String,
    /// ProjectID adds the task to this project gid; its workspace becomes the task's workspace.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub project_id: String,
    /// SectionID places the task in this section of ProjectID; blank uses the project's default section.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub section_id: String,
    /// WorkspaceID creates the task in this workspace gid without a project.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub workspace_id: String,
    /// AssigneeID assigns the task to me, a user gid, or the email address of a workspace member; blank leaves it unassigned.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub assignee_id: String,
    /// DueOn is the due date as YYYY-MM-DD; blank sends none.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub due_on: String,
    /// CustomFields sets up to 20 text, number, enum, or multi-enum custom field values.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub custom_fields: Vec<CustomFieldValueInput>,
}

/// CreateTaskOutput identifies the created task. On providerRejected and uncertain, TaskID is empty and the requested name and container are echoed so the application can reconcile.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateTaskOutput {
    /// TaskID is the new task's gid.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub task_id: String,
    /// Name echoes the requested name.
    pub name: String,
    /// ProjectID echoes the requested project.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub project_id: String,
    /// SectionID echoes the requested section.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub section_id: String,
    /// WorkspaceID echoes the requested workspace.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub workspace_id: String,
    /// PermalinkURL is the new task's Asana web URL.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub permalink_url: String,
    /// CreatedAt is when Asana created the task.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub created_at: Option<Rfc3339NanoTimestamp>,
}

/// AddCommentInput describes one comment on one task.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct AddCommentInput {
    /// TaskID is the task's gid.
    pub task_id: String,
    /// Text is the plain-text comment, at most 65536 characters; line breaks are kept and the text is never read as markup.
    pub text: String,
}

/// AddCommentOutput identifies the added comment. On notFound, providerRejected, and uncertain, CommentID is empty and TaskID echoes the request.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct AddCommentOutput {
    /// TaskID echoes the requested task.
    pub task_id: String,
    /// CommentID is the new comment story's gid.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub comment_id: String,
    /// Author is the user that wrote the comment, the connection's user.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub author: Option<UserReference>,
    /// CreatedAt is when Asana stored the comment.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub created_at: Option<Rfc3339NanoTimestamp>,
}
