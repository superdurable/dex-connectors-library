// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, IssueChangedEvent, IssueChangedTrigger, IssueChangedTriggerConfiguration,
    issue_changes::{FetchError, IssueChangeFetcher},
};
use dex_connectors_sdk::{
    ConnectionRef,
    pollingtrigger::PollSchedule,
    projectconfig::{
        InMemoryObjectStore, LoadedProject, ProjectConfigError, Scope,
        poll_cursor::PollCursorStore,
        trigger_inbox::{
            TriggerInboxKey, decode_trigger_configuration, new_durable_trigger_target,
        },
    },
    trigger::*,
};
use std::{
    error::Error,
    sync::{Arc, Mutex},
    time::{Duration, Instant, SystemTime, UNIX_EPOCH},
};

/// Create an issueChanged runner using a process-local cursor and the connection poll interval.
/// Starting a fresh runner seeds a baseline without emitting existing issues.
pub fn new_issue_changed_trigger(
    client: Arc<Client>,
    connection_name: &str,
    binding_name: &str,
    configuration: IssueChangedTriggerConfiguration,
    target: Arc<dyn TriggerTarget<IssueChangedEvent>>,
) -> Result<Arc<dyn TriggerRunner>, Box<dyn Error>> {
    let key = TriggerInboxKey::new("jira", connection_name, "issueChanged", binding_name);
    let cursor = PollCursorStore::new(
        Arc::new(InMemoryObjectStore::new()),
        &Scope::new("memory", "live"),
        &key,
    )?;
    let interval = client.poll_interval();
    IssueChangeSource::bind(client, &key, configuration, cursor, interval, target)
}

/// Open an issueChanged runner from a configured Dex Web binding. It restores the project cursor
/// and any pending deliveries before requesting new events. An invalid cursor reseeds the baseline.
pub fn new_project_issue_changed_trigger(
    project: &LoadedProject,
    connection_name: &str,
    binding_name: &str,
    target: Arc<dyn TriggerTarget<IssueChangedEvent>>,
) -> Result<Arc<dyn TriggerRunner>, Box<dyn Error>> {
    let client = Client::from_project(project, connection_name)?;
    let interval = client.poll_interval();
    project_binding(
        project,
        Arc::new(client),
        connection_name,
        binding_name,
        interval,
        target,
    )
}

fn project_binding(
    project: &LoadedProject,
    client: Arc<Client>,
    connection_name: &str,
    binding_name: &str,
    interval: Duration,
    target: Arc<dyn TriggerTarget<IssueChangedEvent>>,
) -> Result<Arc<dyn TriggerRunner>, Box<dyn Error>> {
    let key = TriggerInboxKey::new("jira", connection_name, "issueChanged", binding_name);
    let configuration = match decode_trigger_configuration(project.configuration(), &key) {
        Ok(configuration) => configuration,
        Err(ProjectConfigError::ObjectNotFound) => IssueChangedTriggerConfiguration::default(),
        Err(error) => return Err(error.into()),
    };
    let cursor = project.poll_cursor_store(&key)?;
    let inbox = Arc::new(project.trigger_inbox(key.clone())?);
    IssueChangeSource::bind(
        client,
        &key,
        configuration,
        cursor,
        interval,
        new_durable_trigger_target(inbox, target, None),
    )
}

struct IssueChangeSource {
    fetcher: IssueChangeFetcher,
    cursor: PollCursorStore,
    schedule: PollSchedule,
}
enum PollFailure {
    Provider(FetchError),
    Storage(ProjectConfigError),
    Delivery(TriggerError),
}
impl From<FetchError> for PollFailure {
    fn from(e: FetchError) -> Self {
        Self::Provider(e)
    }
}
impl From<ProjectConfigError> for PollFailure {
    fn from(e: ProjectConfigError) -> Self {
        Self::Storage(e)
    }
}
impl From<TriggerError> for PollFailure {
    fn from(e: TriggerError) -> Self {
        Self::Delivery(e)
    }
}

impl IssueChangeSource {
    fn bind(
        client: Arc<Client>,
        key: &TriggerInboxKey,
        configuration: IssueChangedTriggerConfiguration,
        cursor: PollCursorStore,
        interval: Duration,
        target: Arc<dyn TriggerTarget<IssueChangedEvent>>,
    ) -> Result<Arc<dyn TriggerRunner>, Box<dyn Error>> {
        let definition = IssueChangedTrigger::definition();
        let connection = ConnectionRef::new("atlassian", &key.connection_name);
        let binding = TriggerBindingRef {
            connection: connection.clone(),
            trigger: definition.trigger.clone(),
            name: key.binding_name.clone(),
        };
        Ok(new_trigger(TriggerConfig {
            definition,
            binding,
            source: Arc::new(Self {
                fetcher: IssueChangeFetcher::new(client, &connection, configuration)?,
                cursor,
                schedule: PollSchedule::new(interval).resolve()?,
            }),
            target,
            logger: None,
        })?)
    }

    fn poll_page(
        &self,
        context: &TriggerContext,
        target: &dyn TriggerTarget<IssueChangedEvent>,
    ) -> Result<bool, PollFailure> {
        let record = self.cursor.read_poll_cursor()?;
        let previous = record.state.as_ref();
        let mut seed = previous.is_none();
        let was_seeded = previous.is_some();
        let page = match self
            .fetcher
            .fetch(context, previous.map(|state| state.token.as_str()))
        {
            Err(FetchError::InvalidCursor) => {
                log_trigger_record(
                    None,
                    context,
                    TriggerLogLevel::Warn,
                    "Jira change cursor invalid; reseeding",
                    Default::default(),
                );
                seed = true;
                self.fetcher.fetch(context, None)?
            }
            other => other?,
        };
        context
            .cancellation()
            .check_cancelled()
            .map_err(|e| PollFailure::Delivery(Box::new(e)))?;
        if page.events.is_empty()
            && !seed
            && previous.is_some_and(|state| state.token == page.token && state.snapshot.is_none())
        {
            return Ok(page.more);
        }
        let now = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap_or_default()
            .as_millis() as i64;
        let mut state = record.state.unwrap_or_default();
        state.commit_count = state
            .commit_count
            .checked_add(1)
            .ok_or(ProjectConfigError::PollCursorDocumentInvalid)?;
        state.committed_at_unix_ms = now;
        state.token = page.token;
        state.snapshot = None;
        if seed {
            if was_seeded {
                state.reset_count = state
                    .reset_count
                    .checked_add(1)
                    .ok_or(ProjectConfigError::PollCursorDocumentInvalid)?;
                state.last_reset_at_unix_ms = Some(now);
            }
            state.seeded_at_unix_ms = now;
        }
        state.validate()?;
        let durable = has_durable_trigger_inbox(target);
        for event in &page.events {
            self.retry_storage_or_delivery(context, || {
                prepare_trigger_delivery(context, target, event)
            })?;
            if !durable {
                deliver_trigger(context, target, event, None)
                    .map_err(|e| PollFailure::Delivery(Box::new(e)))?;
            }
        }
        // Retain the exact write and precondition across a transport error.
        let commit = self.retry_storage_or_delivery(context, || {
            match self
                .cursor
                .replace_poll_cursor(&record.revision, state.clone())
            {
                Ok(_) => Ok(true),
                Err(ProjectConfigError::ObjectConflict(_)) => Ok(false),
                Err(e) => Err(Box::new(e) as TriggerError),
            }
        })?;
        if durable {
            for event in &page.events {
                deliver_trigger(context, target, event, None)
                    .map_err(|e| PollFailure::Delivery(Box::new(e)))?;
            }
        }
        Ok(commit && page.more)
    }

    fn retry_storage_or_delivery<T>(
        &self,
        context: &TriggerContext,
        mut operation: impl FnMut() -> Result<T, TriggerError>,
    ) -> Result<T, PollFailure> {
        let mut failures = 0u32;
        loop {
            context
                .cancellation()
                .check_cancelled()
                .map_err(|e| PollFailure::Delivery(Box::new(e)))?;
            match operation() {
                Ok(value) => return Ok(value),
                Err(e)
                    if e.downcast_ref::<ProjectConfigError>()
                        .is_some_and(permanent_store_failure) =>
                {
                    return Err(PollFailure::Storage(
                        *e.downcast::<ProjectConfigError>()
                            .expect("checked project storage error"),
                    ));
                }
                Err(e) if is_trigger_delivery_aborted(e.as_ref()) => {
                    return Err(PollFailure::Delivery(e));
                }
                Err(_) => {
                    failures = failures.saturating_add(1);
                    log_trigger_record(
                        None,
                        context,
                        TriggerLogLevel::Warn,
                        "Jira Trigger storage unavailable; retrying",
                        Default::default(),
                    );
                    wait_for_trigger_delay(context.cancellation(), self.schedule.backoff(failures))
                        .map_err(|e| PollFailure::Delivery(Box::new(e)))?;
                }
            }
        }
    }
}
fn permanent_store_failure(e: &ProjectConfigError) -> bool {
    matches!(
        e,
        ProjectConfigError::PollCursorDocumentInvalid
            | ProjectConfigError::PollCursorTooLarge
            | ProjectConfigError::Invalid(_)
    )
}

impl TriggerSource<IssueChangedEvent> for IssueChangeSource {
    fn run(
        &self,
        context: &TriggerContext,
        target: Arc<dyn TriggerTarget<IssueChangedEvent>>,
    ) -> Result<(), TriggerError> {
        if let Err(e @ ProjectConfigError::PollCursorDocumentInvalid) =
            self.cursor.read_poll_cursor()
        {
            return Err(Box::new(e));
        }
        let schedule = &self.schedule;
        let jitter = |duration| schedule.jittered(duration, fastrand::f64());
        let mut delay = schedule
            .interval
            .mul_f64(schedule.jitter_fraction.unwrap_or(0.0) * fastrand::f64());
        let mut failures = 0u32;
        let mut rate_limit_failures = 0u32;
        let mut pages = 0u32;
        loop {
            wait_for_trigger_delay(context.cancellation(), delay)?;
            match self.poll_page(context, target.as_ref()) {
                Ok(more) => {
                    failures = 0;
                    rate_limit_failures = 0;
                    pages += 1;
                    delay = if more {
                        Duration::ZERO
                    } else {
                        jitter(schedule.interval)
                    };
                    if !more || pages >= schedule.maximum_pages_per_poll {
                        pages = 0;
                        std::thread::yield_now();
                    }
                }
                Err(PollFailure::Delivery(e)) => return Err(e),
                Err(PollFailure::Provider(FetchError::Cancelled)) => {
                    context.cancellation().check_cancelled()?;
                    return Err("Jira polling was interrupted".into());
                }
                Err(PollFailure::Storage(e)) if permanent_store_failure(&e) => {
                    delay = schedule.maximum_backoff;
                    log_trigger_record(
                        None,
                        context,
                        TriggerLogLevel::Error,
                        "Jira polling paused for an invalid cursor",
                        Default::default(),
                    );
                }
                Err(PollFailure::Provider(FetchError::RateLimited(after))) => {
                    rate_limit_failures = rate_limit_failures.saturating_add(1);
                    let pause = if after.is_zero() {
                        jitter(schedule.backoff(rate_limit_failures))
                    } else {
                        after.max(schedule.interval)
                    };
                    delay = self.fetcher.client.poll_quota.rate_limited(pause);
                    pages = 0;
                    log_trigger_record(
                        None,
                        context,
                        TriggerLogLevel::Warn,
                        "Jira rate limited the connection",
                        Default::default(),
                    );
                }
                Err(_) => {
                    failures = failures.saturating_add(1);
                    pages = 0;
                    delay = jitter(schedule.backoff(failures));
                    log_trigger_record(
                        None,
                        context,
                        TriggerLogLevel::Warn,
                        "Jira issue poll failed; retrying",
                        Default::default(),
                    );
                }
            }
        }
    }
}

#[derive(Default)]
pub(crate) struct PollQuota(Mutex<Option<Instant>>);

impl PollQuota {
    pub(crate) fn wait(&self, context: &TriggerContext) -> Result<(), TriggerDeliveryAbortedError> {
        loop {
            context.cancellation().check_cancelled()?;
            let deadline = *self.0.lock().unwrap_or_else(|error| error.into_inner());
            let delay = deadline
                .map(|until| until.saturating_duration_since(Instant::now()))
                .unwrap_or_default();
            if delay.is_zero() {
                return Ok(());
            }
            wait_for_trigger_delay(context.cancellation(), delay)?;
        }
    }

    fn rate_limited(&self, delay: Duration) -> Duration {
        let now = Instant::now();
        let until = now
            .checked_add(delay)
            .unwrap_or_else(|| now + Duration::from_secs(86_400));
        let mut deadline = self.0.lock().unwrap_or_else(|error| error.into_inner());
        let pause = deadline.map_or(until, |old| old.max(until));
        *deadline = Some(pause);
        pause.saturating_duration_since(now)
    }
}

/// A named project binding and its application delivery target.
pub struct ProjectIssueChangedRoute {
    /// Stable Dex Web binding name.
    pub binding_name: String,
    /// Flow-start or application target consuming this binding's issue changes.
    pub target: Arc<dyn TriggerTarget<IssueChangedEvent>>,
}

/// Runs one or more Jira project bindings with a shared per-connection rate-limit pause.
pub struct ProjectIssueChangedTriggerRunner {
    bindings: Vec<Arc<dyn TriggerRunner>>,
}

impl ProjectIssueChangedTriggerRunner {
    /// Start the configured bindings and join them on cancellation or a terminal failure.
    pub fn run(&self, context: &TriggerContext) -> Result<(), TriggerError> {
        let cancellation = TriggerCancellation::new_child(context.cancellation());
        let shared = TriggerContext::with_cancellation(cancellation.clone());
        std::thread::scope(|scope| {
            let (finished, results) = std::sync::mpsc::channel();
            for binding in &self.bindings {
                let finished = finished.clone();
                let shared = &shared;
                scope.spawn(move || {
                    // A panicking application target must also wake the other polling threads.
                    let result = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
                        binding.run(shared)
                    }))
                    .unwrap_or_else(|_| Err("Jira Trigger binding panicked".into()));
                    finished
                        .send(result)
                        .expect("group waits for binding completion");
                });
            }
            drop(finished);
            let first = results.recv().map_err(|_| "Jira Trigger workers stopped")?;
            cancellation.cancel();
            for _ in results {}
            first
        })
    }
}

/// Open multiple project issueChanged bindings on one Jira connection. Each binding owns its
/// durable cursor and inbox. A provider quota response pauses requests across all of them.
pub fn new_project_issue_changed_trigger_runner(
    project: &LoadedProject,
    connection_name: &str,
    routes: Vec<ProjectIssueChangedRoute>,
) -> Result<ProjectIssueChangedTriggerRunner, Box<dyn Error>> {
    if routes.is_empty() {
        return Err("Jira requires at least one issueChanged binding".into());
    }
    let client = Client::from_project(project, connection_name)?;
    let interval = client.poll_interval();
    let client = Arc::new(client);
    let mut names = std::collections::HashSet::new();
    let mut bindings = Vec::with_capacity(routes.len());
    for route in routes {
        if !names.insert(route.binding_name.clone()) {
            return Err("duplicate Jira issueChanged binding".into());
        }
        bindings.push(project_binding(
            project,
            client.clone(),
            connection_name,
            &route.binding_name,
            interval,
            route.target,
        )?);
    }
    Ok(ProjectIssueChangedTriggerRunner { bindings })
}
