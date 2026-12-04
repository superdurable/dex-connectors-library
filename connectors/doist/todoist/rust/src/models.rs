// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// GetTaskInput identifies an active, non-completed task.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct GetTaskInput {
    /// TaskID is Todoist's opaque string task ID, not a task URL.
    #[serde(rename = "taskId")]
    pub task_id: String,
}

/// Task is a bounded projection of Todoist's API v1 task response. Provider text is untrusted.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct Task {
    /// ID is the opaque task ID.
    #[serde(rename = "id")]
    pub id: String,
    /// ProjectID identifies the task's project.
    #[serde(rename = "projectId")]
    pub project_id: String,
    /// Content is the task title.
    #[serde(rename = "content")]
    pub content: String,
    /// Description is the task description, possibly empty.
    #[serde(rename = "description")]
    pub description: String,
    /// IsCompleted reports Todoist's checked field.
    #[serde(rename = "isCompleted")]
    pub is_completed: bool,
}

/// ListTasksInput selects one page; retain identical filters when following NextCursor.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct ListTasksInput {
    /// ProjectID limits results to one project. Empty lists active tasks across projects.
    #[serde(rename = "projectId", skip_serializing_if = "String::is_empty")]
    pub project_id: String,
    /// Cursor is the previous page's opaque NextCursor. Empty starts the first page.
    #[serde(rename = "cursor", skip_serializing_if = "String::is_empty")]
    pub cursor: String,
    /// Limit is the page size, 1 through 200. Zero uses Todoist's default of 50.
    #[serde(rename = "limit", skip_serializing_if = "is_zero")]
    pub limit: i64,
}

/// TaskPage contains active tasks and a continuation cursor; it is not a consistent snapshot.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct TaskPage {
    /// Tasks contains this page, possibly empty.
    #[serde(rename = "tasks")]
    pub tasks: Vec<Task>,
    /// NextCursor is empty when there is no next page.
    #[serde(rename = "nextCursor", skip_serializing_if = "String::is_empty")]
    pub next_cursor: String,
}

fn is_zero(value: &i64) -> bool {
    *value == 0
}
