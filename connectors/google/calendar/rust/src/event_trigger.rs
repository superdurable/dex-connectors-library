// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, EventChangedEvent, EventChangedTrigger, EventChangedTriggerConfiguration,
    event_sync::{EventSync, SyncError},
    transport::{ID, PROVIDER},
};
use dex_connectors_sdk::{
    ConnectionRef, ValidationError,
    pollingtrigger::PollSchedule,
    projectconfig::{
        InMemoryObjectStore, LoadedProject, ProjectConfigError, Scope,
        poll_cursor::PollCursorStore,
        trigger_inbox::{
            TriggerInboxKey, decode_trigger_configuration, new_durable_trigger_target,
        },
    },
    trigger::{
        TriggerBindingRef, TriggerCancellation, TriggerConfig, TriggerContext,
        TriggerDeliveryAbortedError, TriggerError, TriggerLogLevel, TriggerRunner, TriggerSource,
        TriggerTarget, deliver_trigger, has_durable_trigger_inbox, is_trigger_delivery_aborted,
        log_trigger_record, new_trigger, prepare_trigger_delivery, wait_for_trigger_delay,
    },
};
use std::{
    collections::HashSet,
    error::Error,
    sync::{Arc, Mutex},
    time::{Duration, Instant, SystemTime, UNIX_EPOCH},
};

const TRIGGER: &str = "eventChanged";

/// Create a calendar change runner with an in-memory cursor. It seeds a baseline on each
/// fresh construction and resumes that cursor for its lifetime.
pub fn new_event_changed_trigger(
    client: Arc<Client>,
    connection_name: &str,
    binding_name: &str,
    configuration: EventChangedTriggerConfiguration,
    target: Arc<dyn TriggerTarget<EventChangedEvent>>,
) -> Result<Arc<dyn TriggerRunner>, Box<dyn Error>> {
    let key = TriggerInboxKey::new(ID, connection_name, TRIGGER, binding_name);
    let cursor = PollCursorStore::new(
        Arc::new(InMemoryObjectStore::new()),
        &Scope::new("memory", "live"),
        &key,
    )?;
    CalendarPoller::bind(client, &key, configuration, cursor, target)
}

/// Open a saved calendar binding. An unsaved picker watches the primary calendar.
/// The runner replays the project inbox and resumes the committed sync token after restart.
pub fn new_project_event_changed_trigger(
    project: &LoadedProject,
    connection_name: &str,
    binding_name: &str,
    target: Arc<dyn TriggerTarget<EventChangedEvent>>,
) -> Result<Arc<dyn TriggerRunner>, Box<dyn Error>> {
    let client = Arc::new(Client::from_project(project, connection_name)?);
    project_binding(project, client, connection_name, binding_name, target)
}

/// One calendar binding and its application target.
pub struct ProjectEventChangedRoute {
    /// Stable binding name used by Dex Web and the project cursor.
    pub binding_name: String,
    /// Application target consuming changes for this calendar.
    pub target: Arc<dyn TriggerTarget<EventChangedEvent>>,
}

/// Runs project calendar bindings with one shared provider quota pause.
pub struct ProjectEventChangedTriggerRunner {
    bindings: Vec<Arc<dyn TriggerRunner>>,
}

impl ProjectEventChangedTriggerRunner {
    /// Run each binding until cancellation or a terminal failure. Join every binding before returning.
    pub fn run(&self, context: &TriggerContext) -> Result<(), TriggerError> {
        let cancellation = TriggerCancellation::new_child(context.cancellation());
        let shared = TriggerContext::with_cancellation(cancellation.clone());
        std::thread::scope(|scope| {
            let (finished, results) = std::sync::mpsc::channel();
            for binding in &self.bindings {
                let finished = finished.clone();
                let shared = &shared;
                scope.spawn(move || {
                    let result = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
                        binding.run(shared)
                    }))
                    .unwrap_or_else(|_| Err("Google Calendar Trigger binding panicked".into()));
                    finished.send(result).expect("waiting for Trigger bindings");
                });
            }
            drop(finished);
            let result = results
                .recv()
                .map_err(|_| "Google Calendar Trigger bindings stopped")?;
            cancellation.cancel();
            for _ in results {}
            result
        })
    }
}

/// Open multiple bindings on a single connection. Each binding has its own saved calendar,
/// inbox, and cursor. Google quota responses pause requests across the connection.
pub fn new_project_event_changed_trigger_runner(
    project: &LoadedProject,
    connection_name: &str,
    routes: Vec<ProjectEventChangedRoute>,
) -> Result<ProjectEventChangedTriggerRunner, Box<dyn Error>> {
    if routes.is_empty() {
        return Err("Google Calendar requires at least one eventChanged binding".into());
    }
    let client = Arc::new(Client::from_project(project, connection_name)?);
    let mut names = HashSet::new();
    let mut bindings = Vec::with_capacity(routes.len());
    for route in routes {
        if !names.insert(route.binding_name.clone()) {
            return Err("Duplicate Google Calendar eventChanged binding".into());
        }
        bindings.push(project_binding(
            project,
            client.clone(),
            connection_name,
            &route.binding_name,
            route.target,
        )?);
    }
    Ok(ProjectEventChangedTriggerRunner { bindings })
}

fn project_binding(
    project: &LoadedProject,
    client: Arc<Client>,
    connection_name: &str,
    binding_name: &str,
    target: Arc<dyn TriggerTarget<EventChangedEvent>>,
) -> Result<Arc<dyn TriggerRunner>, Box<dyn Error>> {
    let key = TriggerInboxKey::new(ID, connection_name, TRIGGER, binding_name);
    let configuration = match decode_trigger_configuration(project.configuration(), &key) {
        Ok(configuration) => configuration,
        Err(ProjectConfigError::ObjectNotFound) => EventChangedTriggerConfiguration::default(),
        Err(error) => return Err(error.into()),
    };
    let cursor = project.poll_cursor_store(&key)?;
    let inbox = Arc::new(project.trigger_inbox(key.clone())?);
    CalendarPoller::bind(
        client,
        &key,
        configuration,
        cursor,
        new_durable_trigger_target(inbox, target, None),
    )
}

struct CalendarPoller {
    sync: EventSync,
    cursor: PollCursorStore,
    schedule: PollSchedule,
}

enum PollError {
    Sync(SyncError),
    Storage(ProjectConfigError),
    Cancelled(TriggerError),
}

impl CalendarPoller {
    fn bind(
        client: Arc<Client>,
        key: &TriggerInboxKey,
        configuration: EventChangedTriggerConfiguration,
        cursor: PollCursorStore,
        target: Arc<dyn TriggerTarget<EventChangedEvent>>,
    ) -> Result<Arc<dyn TriggerRunner>, Box<dyn Error>> {
        if key.binding_name.trim().is_empty() {
            return Err(ValidationError::new(
                "Google Calendar eventChanged binding name is required",
            )
            .into());
        }
        let schedule = PollSchedule::new(client.poll_interval).resolve()?;
        let definition = EventChangedTrigger::definition();
        let connection = ConnectionRef::new(PROVIDER, &key.connection_name);
        let sync = EventSync::new(client, &connection, configuration)?;
        Ok(new_trigger(TriggerConfig {
            binding: TriggerBindingRef {
                connection,
                trigger: definition.trigger.clone(),
                name: key.binding_name.clone(),
            },
            definition,
            source: Arc::new(Self {
                sync,
                cursor,
                schedule,
            }),
            target,
            logger: None,
        })?)
    }

    fn poll_page(
        &self,
        context: &TriggerContext,
        target: &dyn TriggerTarget<EventChangedEvent>,
    ) -> Result<bool, PollError> {
        let record = self.cursor.read_poll_cursor().map_err(PollError::Storage)?;
        let was_seeded = record.state.is_some();
        let mut seed = !was_seeded;
        let page = match &record.state {
            None => self.sync.seed(context),
            Some(state) => match self.sync.fetch(context, &state.token) {
                Err(SyncError::InvalidCursor) => {
                    log_trigger_record(
                        None,
                        context,
                        TriggerLogLevel::Warn,
                        "Google Calendar sync cursor invalid; recording a new baseline",
                        Default::default(),
                    );
                    seed = true;
                    self.sync.seed(context)
                }
                result => result,
            },
        }
        .map_err(PollError::Sync)?;
        context
            .cancellation()
            .check_cancelled()
            .map_err(|error| PollError::Cancelled(Box::new(error)))?;
        if !seed
            && page.events.is_empty()
            && record
                .state
                .as_ref()
                .is_some_and(|state| state.token == page.token)
        {
            return Ok(page.has_more_pages);
        }

        let millis = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap_or_default()
            .as_millis() as i64;
        let mut next = record.state.unwrap_or_default();
        next.token = page.token;
        next.snapshot = None;
        next.committed_at_unix_ms = millis;
        next.commit_count = increment(next.commit_count)?;
        if seed {
            next.seeded_at_unix_ms = millis;
            if was_seeded {
                next.reset_count = increment(next.reset_count)?;
                next.last_reset_at_unix_ms = Some(millis);
            }
        }
        next.validate().map_err(PollError::Storage)?;

        let durable = has_durable_trigger_inbox(target);
        for event in &page.events {
            if durable {
                self.retry_storage(context, || prepare_trigger_delivery(context, target, event))?;
            } else {
                deliver_trigger(context, target, event, None)
                    .map_err(|error| PollError::Cancelled(Box::new(error)))?;
            }
        }
        // Ambiguous writes must retry with the same revision and content.
        let committed = self.retry_storage(context, || {
            match self
                .cursor
                .replace_poll_cursor(&record.revision, next.clone())
            {
                Ok(_) => Ok(true),
                Err(ProjectConfigError::ObjectConflict(_)) => Ok(false),
                Err(error) => Err(Box::new(error) as TriggerError),
            }
        })?;
        if durable {
            for event in &page.events {
                deliver_trigger(context, target, event, None)
                    .map_err(|error| PollError::Cancelled(Box::new(error)))?;
            }
        }
        Ok(committed && page.has_more_pages)
    }

    fn retry_storage<T>(
        &self,
        context: &TriggerContext,
        mut write: impl FnMut() -> Result<T, TriggerError>,
    ) -> Result<T, PollError> {
        let mut failures = 0u32;
        loop {
            context
                .cancellation()
                .check_cancelled()
                .map_err(|error| PollError::Cancelled(Box::new(error)))?;
            match write() {
                Ok(value) => return Ok(value),
                Err(error) if is_trigger_delivery_aborted(error.as_ref()) => {
                    return Err(PollError::Cancelled(error));
                }
                Err(error)
                    if error
                        .downcast_ref::<ProjectConfigError>()
                        .is_some_and(permanent_storage_failure) =>
                {
                    return Err(PollError::Storage(
                        *error
                            .downcast::<ProjectConfigError>()
                            .expect("checked project storage error"),
                    ));
                }
                Err(_) => {
                    failures = failures.saturating_add(1);
                    log_trigger_record(
                        None,
                        context,
                        TriggerLogLevel::Warn,
                        "Google Calendar Trigger could not persist state; retrying",
                        Default::default(),
                    );
                    wait_for_trigger_delay(context.cancellation(), self.schedule.backoff(failures))
                        .map_err(|error| PollError::Cancelled(Box::new(error)))?;
                }
            }
        }
    }
}

impl TriggerSource<EventChangedEvent> for CalendarPoller {
    fn run(
        &self,
        context: &TriggerContext,
        target: Arc<dyn TriggerTarget<EventChangedEvent>>,
    ) -> Result<(), TriggerError> {
        let schedule = &self.schedule;
        let jitter = |delay| schedule.jittered(delay, fastrand::f64());
        let mut delay = schedule
            .interval
            .mul_f64(schedule.jitter_fraction.unwrap_or_default() * fastrand::f64());
        let mut failures = 0u32;
        let mut pages = 0u32;
        loop {
            wait_for_trigger_delay(context.cancellation(), delay)?;
            match self.poll_page(context, target.as_ref()) {
                Ok(more) => {
                    self.sync.client.poll_quota.record_success();
                    pages += 1;
                    failures = 0;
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
                Err(PollError::Cancelled(error)) => return Err(error),
                Err(PollError::Sync(SyncError::Cancelled(error))) => return Err(Box::new(error)),
                Err(PollError::Storage(error)) if permanent_storage_failure(&error) => {
                    return Err(Box::new(error));
                }
                Err(PollError::Sync(SyncError::RateLimited(retry_after))) => {
                    delay = self.sync.client.poll_quota.pause(retry_after, schedule);
                    pages = 0;
                    log_trigger_record(
                        None,
                        context,
                        TriggerLogLevel::Warn,
                        "Google Calendar rate limited the connection",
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
                        "Google Calendar event poll failed; retrying",
                        Default::default(),
                    );
                }
            }
        }
    }
}

fn increment(count: i64) -> Result<i64, PollError> {
    count.checked_add(1).ok_or(PollError::Storage(
        ProjectConfigError::PollCursorDocumentInvalid,
    ))
}

fn permanent_storage_failure(error: &ProjectConfigError) -> bool {
    matches!(
        error,
        ProjectConfigError::PollCursorDocumentInvalid
            | ProjectConfigError::PollCursorTooLarge
            | ProjectConfigError::Invalid(_)
    )
}

#[derive(Default)]
pub(crate) struct PollQuota(Mutex<QuotaState>);

#[derive(Default)]
struct QuotaState {
    until: Option<Instant>,
    failures: u32,
}

impl PollQuota {
    pub(crate) fn wait(&self, context: &TriggerContext) -> Result<(), TriggerDeliveryAbortedError> {
        loop {
            context.cancellation().check_cancelled()?;
            let until = self
                .0
                .lock()
                .unwrap_or_else(|error| error.into_inner())
                .until;
            let delay = until
                .map(|until| until.saturating_duration_since(Instant::now()))
                .unwrap_or_default();
            if delay.is_zero() {
                return Ok(());
            }
            wait_for_trigger_delay(context.cancellation(), delay)?;
        }
    }

    fn pause(&self, retry_after: Duration, schedule: &PollSchedule) -> Duration {
        let now = Instant::now();
        let mut state = self.0.lock().unwrap_or_else(|error| error.into_inner());
        state.failures = state.failures.saturating_add(1);
        let delay = if retry_after.is_zero() {
            schedule.backoff(state.failures)
        } else {
            retry_after
        };
        let until = now
            .checked_add(delay)
            .unwrap_or_else(|| now + schedule.maximum_backoff);
        let until = state.until.map_or(until, |old| until.max(old));
        state.until = Some(until);
        until.saturating_duration_since(now)
    }

    fn record_success(&self) {
        let mut state = self.0.lock().unwrap_or_else(|error| error.into_inner());
        if state.until.is_some_and(|until| until <= Instant::now()) {
            *state = QuotaState::default();
        }
    }
}
