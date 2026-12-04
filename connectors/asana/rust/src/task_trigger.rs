// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, TaskChangedEvent, TaskChangedTrigger, TaskChangedTriggerConfiguration,
    task_events::{FetchError, TaskEventFetcher},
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

pub(super) const DEFAULT_POLL_INTERVAL: Duration = Duration::from_secs(30);

/// Create a taskChanged runner using a process-local cursor and the default poll interval.
/// Starting a fresh runner seeds the current project position without emitting its existing tasks.
pub fn new_task_changed_trigger(
    client: Arc<Client>,
    connection_name: &str,
    binding_name: &str,
    configuration: TaskChangedTriggerConfiguration,
    target: Arc<dyn TriggerTarget<TaskChangedEvent>>,
) -> Result<Arc<dyn TriggerRunner>, Box<dyn Error>> {
    let key = TriggerInboxKey::new("asana", connection_name, "taskChanged", binding_name);
    let cursor = PollCursorStore::new(
        Arc::new(InMemoryObjectStore::new()),
        &Scope::new("memory", "live"),
        &key,
    )?;
    TaskChangeSource::bind(
        client,
        &key,
        configuration,
        cursor,
        DEFAULT_POLL_INTERVAL,
        target,
    )
}

/// Open a taskChanged runner from a configured Dex Web binding. It restores the project cursor
/// and any pending deliveries before requesting new events. A changed project or expired token reseeds.
pub fn new_project_task_changed_trigger(
    project: &LoadedProject,
    connection_name: &str,
    binding_name: &str,
    target: Arc<dyn TriggerTarget<TaskChangedEvent>>,
) -> Result<Arc<dyn TriggerRunner>, Box<dyn Error>> {
    let (client, interval) = Client::from_project_with_interval(project, connection_name)?;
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
    target: Arc<dyn TriggerTarget<TaskChangedEvent>>,
) -> Result<Arc<dyn TriggerRunner>, Box<dyn Error>> {
    let key = TriggerInboxKey::new("asana", connection_name, "taskChanged", binding_name);
    let configuration = decode_trigger_configuration(project.configuration(), &key)?;
    let cursor = project.poll_cursor_store(&key)?;
    let inbox = Arc::new(project.trigger_inbox(key.clone())?);
    TaskChangeSource::bind(
        client,
        &key,
        configuration,
        cursor,
        interval,
        new_durable_trigger_target(inbox, target, None),
    )
}

struct TaskChangeSource {
    fetcher: TaskEventFetcher,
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

impl TaskChangeSource {
    fn bind(
        client: Arc<Client>,
        key: &TriggerInboxKey,
        configuration: TaskChangedTriggerConfiguration,
        cursor: PollCursorStore,
        interval: Duration,
        target: Arc<dyn TriggerTarget<TaskChangedEvent>>,
    ) -> Result<Arc<dyn TriggerRunner>, Box<dyn Error>> {
        configuration.validate()?;
        let definition = TaskChangedTrigger::definition();
        let connection = ConnectionRef::new("asana", &key.connection_name);
        let binding = TriggerBindingRef {
            connection: connection.clone(),
            trigger: definition.trigger.clone(),
            name: key.binding_name.clone(),
        };
        Ok(new_trigger(TriggerConfig {
            definition,
            binding,
            source: Arc::new(Self {
                fetcher: TaskEventFetcher {
                    client,
                    connection,
                    project_id: configuration.project_id,
                },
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
        target: &dyn TriggerTarget<TaskChangedEvent>,
    ) -> Result<bool, PollFailure> {
        let record = self.cursor.read_poll_cursor()?;
        let previous = record.state.as_ref();
        self.fetcher
            .client
            .poll_quota
            .wait(context)
            .map_err(|e| PollFailure::Delivery(Box::new(e)))?;
        let mut seed = previous.is_none();
        let was_seeded = previous.is_some();
        let page = match self
            .fetcher
            .fetch(previous.map(|state| state.token.as_str()))
        {
            Err(FetchError::InvalidCursor) => {
                log_trigger_record(
                    None,
                    context,
                    TriggerLogLevel::Warn,
                    "Asana sync token invalid; reseeding",
                    Default::default(),
                );
                seed = true;
                self.fetcher
                    .client
                    .poll_quota
                    .wait(context)
                    .map_err(|e| PollFailure::Delivery(Box::new(e)))?;
                self.fetcher.fetch(None)?
            }
            other => other?,
        };
        context
            .cancellation()
            .check_cancelled()
            .map_err(|e| PollFailure::Delivery(Box::new(e)))?;
        if page.events.is_empty() && previous.is_some_and(|s| s.token == page.token) && !seed {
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
                        "Asana Trigger storage unavailable; retrying",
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

impl TriggerSource<TaskChangedEvent> for TaskChangeSource {
    fn run(
        &self,
        context: &TriggerContext,
        target: Arc<dyn TriggerTarget<TaskChangedEvent>>,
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
        let mut pages = 0u32;
        loop {
            wait_for_trigger_delay(context.cancellation(), delay)?;
            match self.poll_page(context, target.as_ref()) {
                Ok(more) => {
                    self.fetcher.client.poll_quota.succeeded();
                    failures = 0;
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
                Err(PollFailure::Storage(e)) if permanent_store_failure(&e) => {
                    delay = schedule.maximum_backoff;
                    log_trigger_record(
                        None,
                        context,
                        TriggerLogLevel::Error,
                        "Asana polling paused for an invalid cursor",
                        Default::default(),
                    );
                }
                Err(PollFailure::Provider(FetchError::RateLimited(after))) => {
                    delay = self.fetcher.client.poll_quota.rate_limited(after, schedule);
                    pages = 0;
                    log_trigger_record(
                        None,
                        context,
                        TriggerLogLevel::Warn,
                        "Asana rate limited the connection",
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
                        "Asana task poll failed; retrying",
                        Default::default(),
                    );
                }
            }
        }
    }
}

#[derive(Default)]
pub(super) struct PollQuota(Mutex<QuotaState>);
#[derive(Default)]
struct QuotaState {
    until: Option<Instant>,
    consecutive_limits: u32,
}
impl PollQuota {
    fn wait(&self, context: &TriggerContext) -> Result<(), TriggerDeliveryAbortedError> {
        loop {
            context.cancellation().check_cancelled()?;
            let deadline = self.0.lock().unwrap_or_else(|e| e.into_inner()).until;
            let delay = deadline
                .map(|d| d.saturating_duration_since(Instant::now()))
                .unwrap_or_default();
            if delay.is_zero() {
                return Ok(());
            }
            wait_for_trigger_delay(context.cancellation(), delay)?;
        }
    }
    fn succeeded(&self) {
        self.0
            .lock()
            .unwrap_or_else(|e| e.into_inner())
            .consecutive_limits = 0;
    }
    fn rate_limited(&self, retry_after: Duration, schedule: &PollSchedule) -> Duration {
        let mut quota = self.0.lock().unwrap_or_else(|e| e.into_inner());
        quota.consecutive_limits = quota.consecutive_limits.saturating_add(1);
        let delay = if retry_after.is_zero() {
            schedule.jittered(schedule.backoff(quota.consecutive_limits), fastrand::f64())
        } else {
            schedule.interval.max(retry_after)
        };
        let until = Instant::now() + delay;
        quota.until = Some(quota.until.map_or(until, |old| old.max(until)));
        delay
    }
}

/// A named project binding and its application delivery target.
pub struct ProjectTaskChangedRoute {
    /// Stable Dex Web binding name.
    pub binding_name: String,
    /// Flow-start or application target consuming this binding's task changes.
    pub target: Arc<dyn TriggerTarget<TaskChangedEvent>>,
}

/// Runs one or more Asana project bindings with a shared per-connection rate-limit pause.
pub struct ProjectTaskTriggerRunner {
    bindings: Vec<Arc<dyn TriggerRunner>>,
}

impl ProjectTaskTriggerRunner {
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
                    .unwrap_or_else(|_| Err("Asana Trigger binding panicked".into()));
                    finished
                        .send(result)
                        .expect("group waits for binding completion");
                });
            }
            drop(finished);
            let first = results
                .recv()
                .map_err(|_| "Asana Trigger workers stopped")?;
            cancellation.cancel();
            for _ in results {}
            first
        })
    }
}

/// Open multiple project taskChanged bindings on one Asana connection. Each binding owns its
/// durable cursor and inbox. A provider quota response pauses requests across all of them.
pub fn new_project_task_trigger_runner(
    project: &LoadedProject,
    connection_name: &str,
    routes: Vec<ProjectTaskChangedRoute>,
) -> Result<ProjectTaskTriggerRunner, Box<dyn Error>> {
    if routes.is_empty() {
        return Err("Asana requires at least one taskChanged binding".into());
    }
    let (client, interval) = Client::from_project_with_interval(project, connection_name)?;
    let client = Arc::new(client);
    let mut names = std::collections::HashSet::new();
    let mut bindings = Vec::with_capacity(routes.len());
    for route in routes {
        if !names.insert(route.binding_name.clone()) {
            return Err("duplicate Asana taskChanged binding".into());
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
    Ok(ProjectTaskTriggerRunner { bindings })
}
