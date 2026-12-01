// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Issue, IssueChangedTrigger,
    client::{ReadError, Session},
    issue::{NUMERIC_ID, PROJECT_KEY, STANDARD_FIELDS, jira_time},
    issue_change_cursor::{IssueChangeCursor, IssueVersion, LOOKBACK_MS, recent_versions},
    quote_jql_string,
};
use dex_connectors_sdk::{
    Call, ConnectionRef, FailureKind, Rfc3339NanoTimestamp, ValidationError,
    pollingtrigger::new_trigger_credential_call,
    trigger::{TriggerContext, TriggerEvent},
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{
    collections::HashSet,
    sync::{
        Arc,
        atomic::{AtomicI64, Ordering},
    },
    time::{Duration, SystemTime},
};

const MAXIMUM_SEED_PAGES: usize = 10;
const MAXIMUM_CHANGES_PER_PAGE: usize = 500;
const MINUTE_MS: i64 = 60_000;

/// Select the project for issueChanged. A blank ID and key watch every browsable project.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase", deny_unknown_fields)]
pub struct IssueChangedTriggerConfiguration {
    /// Stable numeric project ID saved by the picker. Takes precedence over the project key.
    #[serde(
        skip_serializing_if = "String::is_empty",
        deserialize_with = "optional_project_field"
    )]
    pub project_id: String,
    /// Uppercase project key when the ID is blank.
    #[serde(
        skip_serializing_if = "String::is_empty",
        deserialize_with = "optional_project_field"
    )]
    pub project_key: String,
    /// Picker-provided display name. It does not affect polling.
    #[serde(
        skip_serializing_if = "String::is_empty",
        deserialize_with = "optional_project_field"
    )]
    pub project_name: String,
}

/// Issue change inferred from the creation and update timestamps supplied by Jira.
#[derive(Clone, Copy, Debug, Deserialize, Eq, PartialEq, Serialize)]
#[serde(rename_all = "camelCase")]
pub enum IssueChangeKind {
    /// A creation timestamp within one second of the updated timestamp.
    Created,
    /// Any other change that moved the issue's updated timestamp.
    Updated,
}

/// One issue version observed through enhanced JQL search.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct IssueChangedEvent {
    /// Jira Cloud site UUID.
    pub cloud_id: String,
    /// Whether the observed timestamps indicate a creation or update.
    pub change_kind: IssueChangeKind,
    /// Standard Jira search fields for this version. The description is omitted.
    pub issue: Issue,
}

pub(crate) struct IssueChangeFetcher {
    pub(crate) client: Arc<Client>,
    call: Call<'static>,
    project_clause: String,
    project_identity: String,
    jira_clock_offset_ms: AtomicI64,
    clock: Box<dyn Fn() -> i64 + Send + Sync>,
}

pub(crate) struct ChangePage {
    pub(crate) token: String,
    pub(crate) events: Vec<TriggerEvent<IssueChangedEvent>>,
    pub(crate) more: bool,
}

pub(crate) enum FetchError {
    InvalidCursor,
    Provider,
    RateLimited(Duration),
    Cancelled,
}

impl IssueChangeFetcher {
    pub(crate) fn new(
        client: Arc<Client>,
        connection: &ConnectionRef,
        configuration: IssueChangedTriggerConfiguration,
    ) -> Result<Self, ValidationError> {
        let (project_clause, project_identity) = configuration.watched_project()?;
        let call =
            new_trigger_credential_call(connection, &IssueChangedTrigger::definition().trigger)?;
        Ok(Self {
            client,
            call,
            project_clause,
            project_identity,
            jira_clock_offset_ms: AtomicI64::new(0),
            clock: Box::new(now_ms),
        })
    }

    pub(crate) fn fetch(
        &self,
        context: &TriggerContext,
        token: Option<&str>,
    ) -> Result<ChangePage, FetchError> {
        let position = token
            .map(|token| {
                IssueChangeCursor::decode(token)
                    .filter(|position| position.project == self.project_identity)
                    .ok_or(FetchError::InvalidCursor)
            })
            .transpose()?;
        self.wait(context)?;
        let mut session = self
            .client
            .start_session(&self.call)
            .map_err(|error| match error {
                ReadError::Retry(FailureKind::RateLimit, _, delay) => {
                    FetchError::RateLimited(retry_delay(delay))
                }
                _ => FetchError::Provider,
            })?;
        match position {
            Some(position) if position.cloud_id == session.cloud_id => {
                self.fetch_next(context, &mut session, position)
            }
            Some(_) => Err(FetchError::InvalidCursor),
            None => self.seed(context, &mut session),
        }
    }

    fn seed(
        &self,
        context: &TriggerContext,
        session: &mut Session,
    ) -> Result<ChangePage, FetchError> {
        let jql = format!(
            "{}updated >= -4m ORDER BY updated DESC",
            self.project_clause
        );
        let mut versions = Vec::new();
        let mut token = String::new();
        for _ in 0..MAXIMUM_SEED_PAGES {
            let page = self
                .search(context, session, &jql, &["updated"], &token)?
                .ok_or(FetchError::Provider)?;
            for issue in page.issues.unwrap_or_default() {
                versions.push(baseline_version(&issue)?);
            }
            let next_token = page.next_page_token.unwrap_or_default();
            if next_token.is_empty() || next_token == token {
                break;
            }
            token = next_token;
        }
        let updated_through = versions
            .iter()
            .fold(self.jira_now(), |seen, issue| seen.max(issue.updated_ms));
        let position = IssueChangeCursor {
            cloud_id: session.cloud_id.clone(),
            project: self.project_identity.clone(),
            updated_through,
            seen_versions: recent_versions(&[], &versions, updated_through),
            ..Default::default()
        };
        Ok(ChangePage {
            token: position.encode().map_err(|_| FetchError::Provider)?,
            events: Vec::new(),
            more: false,
        })
    }

    fn fetch_next(
        &self,
        context: &TriggerContext,
        session: &mut Session,
        mut position: IssueChangeCursor,
    ) -> Result<ChangePage, FetchError> {
        let now = self.jira_now();
        if !position.page_token.is_empty()
            && now.saturating_sub(position.search_started_at) > LOOKBACK_MS
        {
            position.page_token.clear();
        }
        let page = match self.search_changes(context, session, &mut position, now)? {
            Some(page) => page,
            None => {
                position.page_token.clear();
                self.search_changes(context, session, &mut position, now)?
                    .ok_or(FetchError::Provider)?
            }
        };
        let issues = page.issues.unwrap_or_default();
        if issues.len() > MAXIMUM_CHANGES_PER_PAGE {
            return Err(FetchError::Provider);
        }
        let mut seen: HashSet<_> = position.seen_versions.iter().cloned().collect();
        let threshold = position.updated_through.saturating_sub(LOOKBACK_MS);
        let mut delivered = Vec::new();
        let mut events = Vec::new();
        let mut updated_through = position.updated_through;
        for resource in issues {
            let issue = Issue::decode(resource, &[], false).ok_or(FetchError::Provider)?;
            let updated_ms = millis(&issue.updated_at);
            let version = IssueVersion {
                issue_id: issue.id.clone(),
                updated_ms,
            };
            if updated_ms < threshold || !seen.insert(version.key()) {
                continue;
            }
            updated_through = updated_through.max(updated_ms);
            delivered.push(version);
            events.push(event(&session.cloud_id, issue));
        }
        let next_page_token = page.next_page_token.unwrap_or_default();
        let more = !next_page_token.is_empty() && next_page_token != position.page_token;
        let mut next = IssueChangeCursor {
            cloud_id: position.cloud_id,
            project: position.project,
            updated_through,
            seen_versions: recent_versions(&position.seen_versions, &delivered, updated_through),
            ..Default::default()
        };
        if more
            && updated_through.saturating_sub(LOOKBACK_MS)
                < position.search_floor.saturating_add(MINUTE_MS)
        {
            next.page_token = next_page_token;
            next.search_minutes = position.search_minutes;
            next.search_started_at = position.search_started_at;
            next.search_floor = position.search_floor;
        }
        Ok(ChangePage {
            token: next.encode().map_err(|_| FetchError::Provider)?,
            events,
            more,
        })
    }

    fn search_changes(
        &self,
        context: &TriggerContext,
        session: &mut Session,
        position: &mut IssueChangeCursor,
        now: i64,
    ) -> Result<Option<SearchPage>, FetchError> {
        if position.page_token.is_empty() {
            position.search_floor = position.updated_through.saturating_sub(LOOKBACK_MS);
            let window = now
                .saturating_sub(position.search_floor)
                .clamp(0, i64::MAX / 1_000_000);
            position.search_minutes = window / MINUTE_MS + 2;
            position.search_started_at = now;
        }
        let jql = format!(
            "{}updated >= -{}m ORDER BY updated ASC",
            self.project_clause, position.search_minutes
        );
        self.search(
            context,
            session,
            &jql,
            STANDARD_FIELDS,
            &position.page_token,
        )
    }

    fn search(
        &self,
        context: &TriggerContext,
        session: &mut Session,
        jql: &str,
        fields: &[&str],
        token: &str,
    ) -> Result<Option<SearchPage>, FetchError> {
        self.wait(context)?;
        let mut body = json!({"jql": jql, "fields": fields, "maxResults": 100});
        if !token.is_empty() {
            body["nextPageToken"] = token.into();
        }
        let body = body.to_string();
        let response = self
            .client
            .exchange_site(
                &self.call,
                session,
                "POST",
                "/search/jql",
                Some(body.as_bytes()),
                None,
            )
            .map_err(|_| FetchError::Provider)?;
        if let Some(date) = response.date {
            self.jira_clock_offset_ms.store(
                millis(&Rfc3339NanoTimestamp::from_system_time_utc(date))
                    .saturating_sub((self.clock)()),
                Ordering::Relaxed,
            );
        }
        match response.status {
            429 => return Err(FetchError::RateLimited(retry_delay(response.delay))),
            503 if response.has_retry_after => {
                return Err(FetchError::RateLimited(retry_delay(response.delay)));
            }
            400 if !token.is_empty() => return Ok(None),
            200..=299 => {}
            _ => return Err(FetchError::Provider),
        }
        let body = response.body.ok().flatten().ok_or(FetchError::Provider)?;
        let page: SearchPage = serde_json::from_value(body).map_err(|_| FetchError::Provider)?;
        if page.next_page_token.as_ref().is_some_and(|token| {
            token.len() > 4096 || !token.bytes().all(|byte| (0x20..=0x7e).contains(&byte))
        }) {
            return Err(FetchError::Provider);
        }
        Ok(Some(page))
    }

    fn wait(&self, context: &TriggerContext) -> Result<(), FetchError> {
        self.client
            .poll_quota
            .wait(context)
            .map_err(|_| FetchError::Cancelled)
    }

    fn jira_now(&self) -> i64 {
        (self.clock)().saturating_add(self.jira_clock_offset_ms.load(Ordering::Relaxed))
    }
}

impl IssueChangedTriggerConfiguration {
    fn watched_project(&self) -> Result<(String, String), ValidationError> {
        if !self.project_key.is_empty() && !PROJECT_KEY.is_match(&self.project_key) {
            return Err(ValidationError::new(
                "issueChanged projectKey must be an uppercase Jira project key such as OPS",
            ));
        }
        if !self.project_id.is_empty() {
            if !NUMERIC_ID.is_match(&self.project_id) {
                return Err(ValidationError::new(
                    "issueChanged projectId must be a numeric Jira project ID such as 10000",
                ));
            }
            return Ok((
                format!("project = {} AND ", self.project_id),
                format!("id:{}", self.project_id),
            ));
        }
        if self.project_key.is_empty() {
            return Ok((String::new(), String::new()));
        }
        let project = quote_jql_string(&self.project_key).map_err(ValidationError::new)?;
        Ok((
            format!("project = {project} AND "),
            format!("key:{}", self.project_key),
        ))
    }
}

fn optional_project_field<'de, D: serde::Deserializer<'de>>(source: D) -> Result<String, D::Error> {
    Ok(Option::deserialize(source)?.unwrap_or_default())
}

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct SearchPage {
    issues: Option<Vec<Value>>,
    next_page_token: Option<String>,
}

fn baseline_version(resource: &Value) -> Result<IssueVersion, FetchError> {
    let id = resource["id"]
        .as_str()
        .filter(|id| NUMERIC_ID.is_match(id))
        .ok_or(FetchError::Provider)?;
    let updated = jira_time(resource["fields"]["updated"].as_str())
        .filter(|time| *time != Rfc3339NanoTimestamp::default())
        .ok_or(FetchError::Provider)?;
    Ok(IssueVersion {
        issue_id: id.into(),
        updated_ms: millis(&updated),
    })
}

fn event(cloud_id: &str, issue: Issue) -> TriggerEvent<IssueChangedEvent> {
    let version = format!("{cloud_id}\0{}\0{}", issue.id, millis(&issue.updated_at));
    let digest = Sha256::digest(version.as_bytes());
    let hash: String = digest[..16]
        .iter()
        .map(|byte| format!("{byte:02x}"))
        .collect();
    let was_created = issue.created_at != Rfc3339NanoTimestamp::default()
        && issue
            .updated_at
            .unix_nanoseconds()
            .abs_diff(issue.created_at.unix_nanoseconds())
            <= 1_000_000_000;
    TriggerEvent {
        id: format!("jira-{hash}"),
        occurred_at: issue.updated_at.clone(),
        payload: IssueChangedEvent {
            cloud_id: cloud_id.into(),
            change_kind: if was_created {
                IssueChangeKind::Created
            } else {
                IssueChangeKind::Updated
            },
            issue,
        },
    }
}

fn retry_delay(seconds: f64) -> Duration {
    Duration::try_from_secs_f64(seconds).unwrap_or_default()
}

fn millis(time: &Rfc3339NanoTimestamp) -> i64 {
    i64::try_from(time.unix_nanoseconds().div_euclid(1_000_000))
        .expect("RFC3339 milliseconds fit in i64")
}

fn now_ms() -> i64 {
    millis(&Rfc3339NanoTimestamp::from_system_time_utc(
        SystemTime::now(),
    ))
}

#[cfg(test)]
#[path = "../tests/support/issue_change_cases.rs"]
mod tests;
