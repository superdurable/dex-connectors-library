// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Read the signed-in account’s To Do lists.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListTaskListsInput {}

/// Select the tasks in one To Do list.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListTasksInput {
    /// Graph list ID.
    pub list_id: String,
}

/// Select one To Do list by its Graph ID.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetTaskListInput {
    /// Graph list ID.
    pub list_id: String,
}

/// Select a task within a known list.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetTaskInput {
    /// Graph list ID.
    pub list_id: String,
    /// Graph task ID.
    pub task_id: String,
}

/// Select the linked resources on a task.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListLinkedResourcesInput {
    /// Graph list ID.
    pub list_id: String,
    /// Graph task ID.
    pub task_id: String,
}

/// Select one resource associated with a task.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetLinkedResourceInput {
    /// Graph list ID.
    pub list_id: String,
    /// Graph task ID.
    pub task_id: String,
    /// Graph linked-resource ID.
    pub resource_id: String,
}

/// Microsoft To Do list.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TaskList {
    /// Stable list ID.
    pub id: String,
    /// User-facing list name.
    pub display_name: String,
}

/// Microsoft To Do task.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Task {
    /// Stable task ID.
    pub id: String,
    /// Task title.
    pub title: String,
    /// The Graph status value.
    pub status: String,
}

/// A source item associated with a To Do task.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct LinkedResource {
    /// Stable linked-resource ID.
    pub id: String,
    /// Title of the source item.
    pub display_name: String,
    /// Name of the source application.
    pub application_name: String,
    /// Source application item ID.
    pub external_id: String,
    /// Link to the source item if provided.
    pub web_url: String,
}

/// All fetched lists within the collection limits.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TaskListsPage {
    /// Lists in provider order.
    pub lists: Vec<TaskList>,
}

/// All fetched tasks within the collection limits.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TasksPage {
    /// Tasks in provider order.
    pub tasks: Vec<Task>,
}

/// All fetched linked resources within the collection limits.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct LinkedResourcesPage {
    /// Resources in provider order.
    pub resources: Vec<LinkedResource>,
}
