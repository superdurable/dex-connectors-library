// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, generated_definitions,
    graph::{PROVIDER, ReadFailure},
    models::*,
};
use dex_connectors_sdk::{
    Call, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig, Receipt,
    ValidationError,
};
use percent_encoding::{AsciiSet, NON_ALPHANUMERIC, utf8_percent_encode};
use serde::de::DeserializeOwned;
use serde_json::Value;
use std::sync::Arc;

const LISTS: &str = "/me/todo/lists";
const SEGMENT: &AsciiSet = &NON_ALPHANUMERIC
    .remove(b'-')
    .remove(b'.')
    .remove(b'_')
    .remove(b'~')
    .remove(b'$')
    .remove(b'&')
    .remove(b'+')
    .remove(b':')
    .remove(b'=')
    .remove(b'@');

/// One typed Microsoft To Do Query. Use a client method to bind its provider connection.
pub struct ReadOperation<I, O> {
    client: Arc<Client>,
    definition: QueryDefinition,
    select: fn(&I) -> Result<String, ReadFailure>,
    read: fn(&Client, &Call<'_>, &str) -> Result<O, ReadFailure>,
    branch: &'static str,
}

impl<I: Send + Sync, O: Default + Clone + dex_connectors_sdk::dex_sdk::Value> Query
    for ReadOperation<I, O>
{
    type Input = I;
    type Output = O;

    fn definition(&self) -> QueryDefinition {
        self.definition.clone()
    }

    fn invoke(&self, call: &Call<'_>, input: &I) -> QueryAttempt<O> {
        match (self.select)(input).and_then(|path| (self.read)(&self.client, call, &path)) {
            Ok(output) => QueryAttempt::branch(self.branch, output, Receipt::default(), None),
            Err(failure) => failure.attempt(&self.definition.operation.operation_id),
        }
    }
}

impl Client {
    /// Bind the list_task_lists Query to this client.
    pub fn list_task_lists(self: &Arc<Self>) -> ListTaskListsOperation {
        ReadOperation {
            client: self.clone(),
            definition: generated_definitions::ListTaskLists::definition(),
            select: |_| Ok(LISTS.into()),
            read: |client, call, path| {
                Ok(TaskListsPage {
                    lists: client
                        .read_collection(call, path)?
                        .into_iter()
                        .map(decode_list)
                        .collect::<Result<_, _>>()?,
                })
            },
            branch: "listed",
        }
    }

    /// Bind the list_tasks Query to this client.
    pub fn list_tasks(self: &Arc<Self>) -> ListTasksOperation {
        ReadOperation {
            client: self.clone(),
            definition: generated_definitions::ListTasks::definition(),
            select: |input| Ok(format!("{}/tasks", list_path(&input.list_id)?)),
            read: |client, call, path| {
                Ok(TasksPage {
                    tasks: client
                        .read_collection(call, path)?
                        .into_iter()
                        .map(decode_task)
                        .collect::<Result<_, _>>()?,
                })
            },
            branch: "listed",
        }
    }

    /// Bind the get_task_list Query to this client.
    pub fn get_task_list(self: &Arc<Self>) -> GetTaskListOperation {
        ReadOperation {
            client: self.clone(),
            definition: generated_definitions::GetTaskList::definition(),
            select: |input| list_path(&input.list_id),
            read: |client, call, path| decode_list(client.read_one(call, path)?),
            branch: "retrieved",
        }
    }

    /// Bind the get_task Query to this client.
    pub fn get_task(self: &Arc<Self>) -> GetTaskOperation {
        ReadOperation {
            client: self.clone(),
            definition: generated_definitions::GetTask::definition(),
            select: |input| task_path(&input.list_id, &input.task_id),
            read: |client, call, path| decode_task(client.read_one(call, path)?),
            branch: "retrieved",
        }
    }

    /// Bind the list_linked_resources Query to this client.
    pub fn list_linked_resources(self: &Arc<Self>) -> ListLinkedResourcesOperation {
        ReadOperation {
            client: self.clone(),
            definition: generated_definitions::ListLinkedResources::definition(),
            select: |input| {
                Ok(format!(
                    "{}/linkedResources",
                    task_path(&input.list_id, &input.task_id)?
                ))
            },
            read: |client, call, path| {
                Ok(LinkedResourcesPage {
                    resources: client
                        .read_collection(call, path)?
                        .into_iter()
                        .map(decode_resource)
                        .collect::<Result<_, _>>()?,
                })
            },
            branch: "listed",
        }
    }

    /// Bind the get_linked_resource Query to this client.
    pub fn get_linked_resource(self: &Arc<Self>) -> GetLinkedResourceOperation {
        ReadOperation {
            client: self.clone(),
            definition: generated_definitions::GetLinkedResource::definition(),
            select: |input| {
                Ok(format!(
                    "{}/linkedResources/{}",
                    task_path(&input.list_id, &input.task_id)?,
                    segment(&input.resource_id)?
                ))
            },
            read: |client, call, path| decode_resource(client.read_one(call, path)?),
            branch: "retrieved",
        }
    }
}

/// Bound list_task_lists Query.
pub type ListTaskListsOperation = ReadOperation<ListTaskListsInput, TaskListsPage>;

/// Build a list_task_lists Step using the operation and application branch targets.
pub fn new_list_task_lists_step<I>(
    config: QueryStepConfig<I, ListTaskListsOperation>,
) -> Result<QueryStep<I, ListTaskListsOperation>, ValidationError> {
    new_step(config)
}

/// Bound list_tasks Query.
pub type ListTasksOperation = ReadOperation<ListTasksInput, TasksPage>;

/// Build a list_tasks Step using the operation and application branch targets.
pub fn new_list_tasks_step<I>(
    config: QueryStepConfig<I, ListTasksOperation>,
) -> Result<QueryStep<I, ListTasksOperation>, ValidationError> {
    new_step(config)
}

/// Bound get_task_list Query.
pub type GetTaskListOperation = ReadOperation<GetTaskListInput, TaskList>;

/// Build a get_task_list Step using the operation and application branch targets.
pub fn new_get_task_list_step<I>(
    config: QueryStepConfig<I, GetTaskListOperation>,
) -> Result<QueryStep<I, GetTaskListOperation>, ValidationError> {
    new_step(config)
}

/// Bound get_task Query.
pub type GetTaskOperation = ReadOperation<GetTaskInput, Task>;

/// Build a get_task Step using the operation and application branch targets.
pub fn new_get_task_step<I>(
    config: QueryStepConfig<I, GetTaskOperation>,
) -> Result<QueryStep<I, GetTaskOperation>, ValidationError> {
    new_step(config)
}

/// Bound list_linked_resources Query.
pub type ListLinkedResourcesOperation =
    ReadOperation<ListLinkedResourcesInput, LinkedResourcesPage>;

/// Build a list_linked_resources Step using the operation and application branch targets.
pub fn new_list_linked_resources_step<I>(
    config: QueryStepConfig<I, ListLinkedResourcesOperation>,
) -> Result<QueryStep<I, ListLinkedResourcesOperation>, ValidationError> {
    new_step(config)
}

/// Bound get_linked_resource Query.
pub type GetLinkedResourceOperation = ReadOperation<GetLinkedResourceInput, LinkedResource>;

/// Build a get_linked_resource Step using the operation and application branch targets.
pub fn new_get_linked_resource_step<I>(
    config: QueryStepConfig<I, GetLinkedResourceOperation>,
) -> Result<QueryStep<I, GetLinkedResourceOperation>, ValidationError> {
    new_step(config)
}

fn new_step<I, Q: Query>(
    config: QueryStepConfig<I, Q>,
) -> Result<QueryStep<I, Q>, ValidationError> {
    if config.connection.provider != PROVIDER {
        return Err(ValidationError::new(
            "Microsoft To Do requires a Microsoft connection",
        ));
    }
    QueryStep::new(config)
}

fn segment(id: &str) -> Result<String, ReadFailure> {
    if matches!(id.trim(), "" | "." | "..") || id.contains(['\r', '\n']) {
        return Err(ReadFailure::invalid_input());
    }
    Ok(utf8_percent_encode(id, SEGMENT).to_string())
}

fn list_path(id: &str) -> Result<String, ReadFailure> {
    Ok(format!("{LISTS}/{}", segment(id)?))
}

fn task_path(list: &str, task: &str) -> Result<String, ReadFailure> {
    Ok(format!("{}/tasks/{}", list_path(list)?, segment(task)?))
}

fn decode_list(value: Value) -> Result<TaskList, ReadFailure> {
    let list: TaskList = decode(value)?;
    if list.id.is_empty() || list.display_name.is_empty() {
        return Err(ReadFailure::malformed());
    }
    Ok(list)
}

fn decode_task(value: Value) -> Result<Task, ReadFailure> {
    let task: Task = decode(value)?;
    if task.id.is_empty() || task.title.is_empty() {
        return Err(ReadFailure::malformed());
    }
    Ok(task)
}

fn decode_resource(value: Value) -> Result<LinkedResource, ReadFailure> {
    let resource: LinkedResource = decode(value)?;
    if resource.id.is_empty() || resource.display_name.is_empty() {
        return Err(ReadFailure::malformed());
    }
    Ok(resource)
}

fn decode<T: DeserializeOwned>(mut value: Value) -> Result<T, ReadFailure> {
    let object = value.as_object_mut().ok_or_else(ReadFailure::malformed)?;
    for field in object.values_mut() {
        if field.is_null() {
            *field = Value::String(String::new());
        }
    }
    serde_json::from_value(value).map_err(|_| ReadFailure::malformed())
}
