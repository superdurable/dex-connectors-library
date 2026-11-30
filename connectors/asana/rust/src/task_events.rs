// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, TaskReference, UserReference, provider_fields::ProviderFields, task::valid_gid,
};
use dex_connectors_sdk::{
    ConnectionRef, Rfc3339NanoTimestamp, ValidationError, go_json, pollingtrigger, providerhttp,
    trigger::{TriggerEvent, TriggerRef},
};
use serde::{Deserialize, Serialize};
use serde_json::value::RawValue;
use sha2::{Digest, Sha256};
use std::{
    collections::HashMap,
    sync::Arc,
    time::{Duration, SystemTime},
};

const EVENT_FIELDS: &str = concat!(
    "action,created_at,user.name,resource.name,resource.resource_type,resource.resource_subtype,",
    "parent.name,parent.resource_type,change.field,change.action,change.new_value,change.added_value,change.removed_value"
);

/// Project selected in Dex Web for one taskChanged binding.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TaskChangedTriggerConfiguration {
    /// Optional workspace gid retained by the project picker.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub workspace_id: String,
    /// Required decimal gid of the project to watch.
    pub project_id: String,
    /// Display name saved by the picker.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub project_name: String,
}
impl TaskChangedTriggerConfiguration {
    /// Checks the project gid and optional workspace gid before polling.
    pub fn validate(&self) -> Result<(), ValidationError> {
        if !valid_gid(&self.project_id)
            || (!self.workspace_id.is_empty() && !valid_gid(&self.workspace_id))
        {
            return Err(ValidationError::new(
                "taskChanged requires a project gid and an optional workspace gid of 1 to 64 digits",
            ));
        }
        Ok(())
    }
}

/// Asana action that produced one task event.
#[derive(Clone, Copy, Debug, Deserialize, PartialEq, Serialize)]
#[serde(rename_all = "lowercase")]
pub enum TaskChangeAction {
    /// Added to the watched project, section or parent task.
    Added,
    /// A task field changed.
    Changed,
    /// Removed from the project, section or parent task.
    Removed,
    /// Moved to the trash.
    Deleted,
    /// Restored from the trash.
    Undeleted,
}

/// Project, section or parent task associated with a change.
#[derive(Clone, Debug, Deserialize, PartialEq, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct EventParentReference {
    /// Asana gid of the parent.
    pub id: String,
    /// Asana resource type.
    pub resource_type: String,
    /// Display name when returned.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub name: String,
}

/// One compact Asana task change. A Flow can read the task with getTask for its current fields.
#[derive(Clone, Debug, Deserialize, PartialEq, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct TaskChangedEvent {
    /// Gid of the watched project.
    pub project_id: String,
    /// Provider action.
    pub action: TaskChangeAction,
    /// Changed task or subtask.
    pub task: TaskReference,
    /// Asana task subtype, if supplied.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub task_subtype: String,
    /// Changed task field, when reported.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub changed_field: String,
    /// Operation on the changed field.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub change_action: String,
    /// Container of an added or removed task.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub parent: Option<EventParentReference>,
    /// User responsible, absent for automated changes.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub user: Option<UserReference>,
    /// Original Asana event timestamp.
    pub occurred_at: String,
}

pub(super) struct TaskEventFetcher {
    pub client: Arc<Client>,
    pub connection: ConnectionRef,
    pub project_id: String,
}
#[derive(Debug)]
pub(super) enum FetchError {
    InvalidCursor,
    RateLimited(Duration),
    Failed,
}
pub(super) struct TaskEventPage {
    pub token: String,
    pub events: Vec<TriggerEvent<TaskChangedEvent>>,
    pub more: bool,
}
#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
struct Position<'a> {
    project_id: &'a str,
    sync: &'a str,
}

impl TaskEventFetcher {
    pub fn fetch(&self, token: Option<&str>) -> Result<TaskEventPage, FetchError> {
        let requested_sync = match token {
            Some(token) => {
                let cursor: ProviderFields =
                    serde_json::from_str(token).map_err(|_| FetchError::InvalidCursor)?;
                let sync: String = cursor.read("sync").ok_or(FetchError::InvalidCursor)?;
                if sync.is_empty()
                    || cursor.read::<String>("projectid").as_ref() != Some(&self.project_id)
                {
                    return Err(FetchError::InvalidCursor);
                }
                Some(sync)
            }
            None => None,
        };
        let call = pollingtrigger::new_trigger_credential_call(
            &self.connection,
            &TriggerRef::new("asana", "taskChanged"),
        )
        .map_err(|_| FetchError::Failed)?;
        let credential = self
            .client
            .credentials
            .resolve(&call)
            .map_err(|_| FetchError::Failed)?;
        let secret = credential.reveal();
        if secret.is_empty() || !providerhttp::is_header_safe_credential(secret) {
            return Err(FetchError::Failed);
        }
        let mut query = form_urlencoded::Serializer::new(String::new());
        query
            .append_pair("opt_fields", EVENT_FIELDS)
            .append_pair("resource", &self.project_id);
        if let Some(sync) = &requested_sync {
            query.append_pair("sync", sync);
        }
        let request = providerhttp::ProviderHttpRequest::new(
            "GET",
            format!("{}/events?{}", self.client.endpoint, query.finish()),
        )
        .header("Authorization", format!("Bearer {secret}"))
        .header("Accept", "application/json");
        let mut response = self
            .client
            .http
            .send_traced(&request)
            .map_err(|_| FetchError::Failed)?;
        let status = response.status();
        if status == 429 {
            return Err(FetchError::RateLimited(Duration::from_secs_f64(
                providerhttp::parse_retry_after(
                    response.headers().get("Retry-After").unwrap_or(""),
                    SystemTime::now(),
                ),
            )));
        }
        let bound = match status {
            200..=299 => self.client.max_response_bytes,
            412 => providerhttp::MAX_ERROR_BODY_BYTES,
            _ => return Err(FetchError::Failed),
        };
        let body = providerhttp::read_bounded_body(&mut response, bound)
            .map_err(|_| FetchError::Failed)?;
        if body
            .windows(secret.len())
            .any(|window| window == secret.as_bytes())
        {
            return Err(FetchError::Failed);
        }
        let document: ProviderFields =
            serde_json::from_slice(&body).map_err(|_| FetchError::Failed)?;
        let sync: String = document.read("sync").ok_or(FetchError::Failed)?;
        if sync.is_empty() || sync.contains(secret) {
            return Err(FetchError::Failed);
        }
        let has_more: bool = document.read("has_more").ok_or(FetchError::Failed)?;
        let rows: Vec<Option<ProviderFields>> = document.read("data").ok_or(FetchError::Failed)?;
        if token.is_some() && status != 412 && rows.len() > 100 {
            return Err(FetchError::Failed);
        }
        let rows = rows
            .into_iter()
            .flatten()
            .map(AsanaEvent::decode)
            .collect::<Result<Vec<_>, _>>()?;
        if status == 412 && token.is_some() {
            return Err(FetchError::InvalidCursor);
        }
        let token = String::from_utf8(
            go_json::to_go_json_vec(&Position {
                project_id: &self.project_id,
                sync: &sync,
            })
            .map_err(|_| FetchError::Failed)?,
        )
        .map_err(|_| FetchError::Failed)?;
        let mut page = TaskEventPage {
            token,
            events: vec![],
            more: false,
        };
        if let Some(requested_sync) = requested_sync {
            page.more = has_more;
            let now = Rfc3339NanoTimestamp::now_utc();
            let mut occurrences = HashMap::new();
            for row in rows {
                if let Some((identity, payload)) =
                    row.task_event(&self.project_id, &requested_sync)?
                {
                    let count = occurrences.entry(identity.clone()).or_insert(0usize);
                    *count += 1;
                    let numbered = if *count == 1 {
                        identity
                    } else {
                        format!("{identity}\0{count}")
                    };
                    let digest = Sha256::digest(numbered.as_bytes());
                    let id = format!(
                        "asana-{:032x}",
                        u128::from_be_bytes(digest[..16].try_into().expect("SHA-256 prefix"))
                    );
                    let occurred_at = Rfc3339NanoTimestamp::from_wire(payload.occurred_at.trim())
                        .map(|t| t.to_utc())
                        .unwrap_or_else(|_| now.clone());
                    // Check decoded fields too: a provider may JSON-escape a credential in a task name.
                    if payload.fields_contain(secret) {
                        return Err(FetchError::Failed);
                    }
                    page.events.push(TriggerEvent {
                        id,
                        occurred_at,
                        payload,
                    });
                }
            }
        }
        Ok(page)
    }
}
struct AsanaSubject {
    gid: String,
    name: String,
    resource_type: String,
    resource_subtype: String,
}
impl AsanaSubject {
    fn decode(fields: ProviderFields) -> Result<Self, FetchError> {
        Ok(Self {
            gid: fields.read("gid").ok_or(FetchError::Failed)?,
            name: fields.read("name").ok_or(FetchError::Failed)?,
            resource_type: fields.read("resource_type").ok_or(FetchError::Failed)?,
            resource_subtype: fields.read("resource_subtype").ok_or(FetchError::Failed)?,
        })
    }
}
struct AsanaChange {
    field: String,
    action: String,
    value_identities: [String; 3],
}
impl AsanaChange {
    fn decode(fields: ProviderFields) -> Result<Self, FetchError> {
        Ok(Self {
            field: fields.read("field").ok_or(FetchError::Failed)?,
            action: fields.read("action").ok_or(FetchError::Failed)?,
            value_identities: ["new_value", "added_value", "removed_value"]
                .map(|key| change_value_identity(fields.0.get(key).map(Box::as_ref))),
        })
    }
}
struct AsanaEvent {
    action: String,
    created_at: String,
    user: UserReference,
    resource: AsanaSubject,
    parent: AsanaSubject,
    change: Option<AsanaChange>,
}
impl AsanaEvent {
    fn decode(row: ProviderFields) -> Result<Self, FetchError> {
        let user: ProviderFields = row.read("user").ok_or(FetchError::Failed)?;
        Ok(Self {
            action: row.read("action").ok_or(FetchError::Failed)?,
            created_at: row.read("created_at").ok_or(FetchError::Failed)?,
            user: UserReference {
                id: user.read("gid").ok_or(FetchError::Failed)?,
                name: user.read("name").ok_or(FetchError::Failed)?,
            },
            resource: AsanaSubject::decode(row.read("resource").ok_or(FetchError::Failed)?)?,
            parent: AsanaSubject::decode(row.read("parent").ok_or(FetchError::Failed)?)?,
            change: row
                .read::<Option<ProviderFields>>("change")
                .ok_or(FetchError::Failed)?
                .map(AsanaChange::decode)
                .transpose()?,
        })
    }
    fn task_event(
        self,
        project_id: &str,
        requested_sync: &str,
    ) -> Result<Option<(String, TaskChangedEvent)>, FetchError> {
        if self.resource.resource_type != "task" {
            return Ok(None);
        }
        if !valid_gid(&self.resource.gid) {
            return Err(FetchError::Failed);
        }
        let action = match self.action.as_str() {
            "added" => TaskChangeAction::Added,
            "changed" => TaskChangeAction::Changed,
            "removed" => TaskChangeAction::Removed,
            "deleted" => TaskChangeAction::Deleted,
            "undeleted" => TaskChangeAction::Undeleted,
            _ => return Err(FetchError::Failed),
        };
        let mut identity = [
            requested_sync,
            project_id,
            &self.resource.gid,
            &self.action,
            &self.created_at,
            &self.user.id,
            &self.parent.gid,
        ]
        .join("\0");
        let (mut changed_field, mut change_action) = (String::new(), String::new());
        if let Some(change) = self.change {
            for component in [&change.field, &change.action]
                .into_iter()
                .chain(change.value_identities.iter())
            {
                identity.push('\0');
                identity.push_str(component);
            }
            if action == TaskChangeAction::Changed {
                changed_field = change.field;
                change_action = change.action;
            }
        }
        let parent = valid_gid(&self.parent.gid).then_some(EventParentReference {
            id: self.parent.gid,
            resource_type: self.parent.resource_type,
            name: self.parent.name,
        });
        let user = valid_gid(&self.user.id).then_some(self.user);
        Ok(Some((
            identity,
            TaskChangedEvent {
                project_id: project_id.into(),
                action,
                task: TaskReference {
                    id: self.resource.gid,
                    name: self.resource.name,
                },
                task_subtype: self.resource.resource_subtype,
                changed_field,
                change_action,
                parent,
                user,
                occurred_at: self.created_at,
            },
        )))
    }
}
impl TaskChangedEvent {
    fn fields_contain(&self, secret: &str) -> bool {
        [
            &self.project_id,
            &self.task.id,
            &self.task.name,
            &self.task_subtype,
            &self.changed_field,
            &self.change_action,
            &self.occurred_at,
        ]
        .iter()
        .any(|s| s.contains(secret))
            || self
                .user
                .as_ref()
                .is_some_and(|u| u.id.contains(secret) || u.name.contains(secret))
            || self.parent.as_ref().is_some_and(|p| {
                p.id.contains(secret) || p.name.contains(secret) || p.resource_type.contains(secret)
            })
    }
}

fn change_value_identity(raw: Option<&RawValue>) -> String {
    let Some(raw) = raw else { return String::new() };
    if let Ok(fields) = serde_json::from_str::<ProviderFields>(raw.get())
        && let Some(gid) = fields.read::<String>("gid")
        && !gid.is_empty()
    {
        return format!("gid:{gid}");
    }
    // Go json.Compact preserves numeric lexemes, duplicate members and escapes in these identities.
    let mut compact = String::new();
    let (mut quoted, mut escaped) = (false, false);
    for ch in raw.get().chars() {
        if quoted || !matches!(ch, ' ' | '\t' | '\n' | '\r') {
            compact.push(ch);
        }
        if escaped {
            escaped = false;
        } else if quoted && ch == '\\' {
            escaped = true;
        } else if ch == '"' {
            quoted = !quoted;
        }
    }
    compact
}

#[cfg(test)]
#[path = "task_events_tests.rs"]
mod tests;
