// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, DatabaseRowChangedTrigger,
    row_changes::{
        ChangePage, DatabaseRowChangedEvent, DatabaseRowChangedTriggerConfiguration, FetchError,
        RowChangeFetcher, TRIGGER,
    },
};
use dex_connectors_sdk::{
    ConnectionRef,
    pollingtrigger::PollSchedule,
    projectconfig::{
        InMemoryObjectStore, LoadedProject, ProjectConfigError, Scope,
        poll_cursor::{PollCursorState, PollCursorStore},
        trigger_inbox::{
            TriggerInboxKey, decode_trigger_configuration, new_durable_trigger_target,
        },
    },
    trigger::{
        TriggerBindingRef, TriggerCancellation, TriggerConfig, TriggerContext, TriggerError,
        TriggerLogLevel, TriggerRunner, TriggerSource, TriggerTarget, deliver_trigger,
        has_durable_trigger_inbox, is_trigger_delivery_aborted, log_trigger_record, new_trigger,
        prepare_trigger_delivery, wait_for_trigger_delay,
    },
};
use std::{
    collections::HashSet,
    error::Error,
    sync::{Arc, Mutex},
    time::{Duration, Instant, SystemTime, UNIX_EPOCH},
};

/// Build a row change Trigger with a process-local cursor. A new runner baselines existing rows.
pub fn new_database_row_changed_trigger(
    client: Arc<Client>,
    connection_name: &str,
    binding_name: &str,
    configuration: DatabaseRowChangedTriggerConfiguration,
    target: Arc<dyn TriggerTarget<DatabaseRowChangedEvent>>,
) -> Result<Arc<dyn TriggerRunner>, Box<dyn Error>> {
    let key = TriggerInboxKey::new("notion", connection_name, TRIGGER, binding_name);
    let cursor = PollCursorStore::new(
        Arc::new(InMemoryObjectStore::new()),
        &Scope::new("memory", "live"),
        &key,
    )?;
    RowChangeSource::bind(client, &key, configuration, cursor, target, Arc::default())
}

/// Restore a saved Dex Web binding, including its cursor and any pending row change deliveries.
pub fn new_project_database_row_changed_trigger(
    project: &LoadedProject,
    connection_name: &str,
    binding_name: &str,
    target: Arc<dyn TriggerTarget<DatabaseRowChangedEvent>>,
) -> Result<Arc<dyn TriggerRunner>, Box<dyn Error>> {
    let client = Arc::new(Client::from_project(project, connection_name)?);
    project_binding(
        project,
        client,
        connection_name,
        binding_name,
        target,
        Arc::default(),
    )
}

/// A saved project binding and its application target.
pub struct ProjectDatabaseRowChangedRoute {
    /// Stable binding name configured in Dex Web.
    pub binding_name: String,
    /// Receives each row version, usually by starting a Dex Flow.
    pub target: Arc<dyn TriggerTarget<DatabaseRowChangedEvent>>,
}

/// Runs project bindings on one connection with a shared provider rate-limit pause.
pub struct ProjectDatabaseRowTriggerRunner {
    bindings: Vec<Arc<dyn TriggerRunner>>,
}

impl ProjectDatabaseRowTriggerRunner {
    /// Run all configured bindings until cancellation or a terminal delivery failure.
    pub fn run(&self, context: &TriggerContext) -> Result<(), TriggerError> {
        if let [binding] = self.bindings.as_slice() {
            return binding.run(context);
        }
        let cancellation = TriggerCancellation::new_child(context.cancellation());
        let shared = TriggerContext::with_cancellation(cancellation.clone());
        std::thread::scope(|scope| {
            let (completed, results) = std::sync::mpsc::channel();
            for binding in &self.bindings {
                let completed = completed.clone();
                let shared = &shared;
                scope.spawn(move || {
                    let result = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
                        binding.run(shared)
                    }))
                    .unwrap_or_else(|_| Err("Notion Trigger binding panicked".into()));
                    completed
                        .send(result)
                        .expect("group waits for each binding");
                });
            }
            drop(completed);
            let first = results
                .recv()
                .map_err(|_| "Notion Trigger workers stopped")?;
            cancellation.cancel();
            for _ in results {}
            first
        })
    }
}

/// Restore durable runners for one or more saved project bindings on a single connection.
pub fn new_project_database_row_trigger_runner(
    project: &LoadedProject,
    connection_name: &str,
    routes: Vec<ProjectDatabaseRowChangedRoute>,
) -> Result<ProjectDatabaseRowTriggerRunner, Box<dyn Error>> {
    if routes.is_empty() {
        return Err("Notion requires at least one databaseRowChanged binding".into());
    }
    let client = Arc::new(Client::from_project(project, connection_name)?);
    let quota = Arc::<PollQuota>::default();
    let mut names = HashSet::new();
    let mut bindings = Vec::with_capacity(routes.len());
    for route in routes {
        if !names.insert(route.binding_name.clone()) {
            return Err("Duplicate Notion databaseRowChanged binding".into());
        }
        bindings.push(project_binding(
            project,
            client.clone(),
            connection_name,
            &route.binding_name,
            route.target,
            quota.clone(),
        )?);
    }
    Ok(ProjectDatabaseRowTriggerRunner { bindings })
}

fn project_binding(
    project: &LoadedProject,
    client: Arc<Client>,
    connection_name: &str,
    binding_name: &str,
    target: Arc<dyn TriggerTarget<DatabaseRowChangedEvent>>,
    quota: Arc<PollQuota>,
) -> Result<Arc<dyn TriggerRunner>, Box<dyn Error>> {
    let key = TriggerInboxKey::new("notion", connection_name, TRIGGER, binding_name);
    let configuration = decode_trigger_configuration(project.configuration(), &key)?;
    let cursor = project.poll_cursor_store(&key)?;
    let inbox = Arc::new(project.trigger_inbox(key.clone())?);
    let target = new_durable_trigger_target(inbox, target, None);
    RowChangeSource::bind(client, &key, configuration, cursor, target, quota)
}

struct RowChangeSource {
    fetcher: RowChangeFetcher,
    cursor: PollCursorStore,
    schedule: PollSchedule,
}

impl RowChangeSource {
    fn bind(
        client: Arc<Client>,
        key: &TriggerInboxKey,
        configuration: DatabaseRowChangedTriggerConfiguration,
        cursor: PollCursorStore,
        target: Arc<dyn TriggerTarget<DatabaseRowChangedEvent>>,
        quota: Arc<PollQuota>,
    ) -> Result<Arc<dyn TriggerRunner>, Box<dyn Error>> {
        let definition = DatabaseRowChangedTrigger::definition();
        let connection = ConnectionRef::new("notion", &key.connection_name);
        let schedule = PollSchedule::new(client.poll_interval).resolve()?;
        let fetcher = RowChangeFetcher::new(client, &connection, &configuration, quota, schedule)?;
        let binding = TriggerBindingRef {
            connection,
            trigger: definition.trigger.clone(),
            name: key.binding_name.clone(),
        };
        Ok(new_trigger(TriggerConfig {
            definition,
            binding,
            source: Arc::new(Self {
                fetcher,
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
        target: &dyn TriggerTarget<DatabaseRowChangedEvent>,
    ) -> Result<bool, PollFailure> {
        let record = self
            .cursor
            .read_poll_cursor()
            .map_err(PollFailure::Storage)?;
        let previous = record.state.as_ref();
        let (page, seeded) = match previous {
            Some(state) => match self.fetcher.fetch(context, &state.token) {
                Err(FetchError::InvalidCursor) => {
                    log_trigger_record(
                        None,
                        context,
                        TriggerLogLevel::Warn,
                        "Notion poll cursor invalid; reseeding",
                        Default::default(),
                    );
                    (self.fetcher.seed(context)?, true)
                }
                outcome => (outcome?, false),
            },
            None => (self.fetcher.seed(context)?, true),
        };
        if !seeded
            && page.events.is_empty()
            && previous.is_some_and(|state| state.token == page.token)
        {
            return Ok(page.more);
        }
        let state = cursor_state(record.state, &page, seeded).map_err(PollFailure::Storage)?;
        let durable = has_durable_trigger_inbox(target);
        for event in &page.events {
            self.retry_storage(context, || prepare_trigger_delivery(context, target, event))?;
            if !durable {
                deliver_trigger(context, target, event, None)
                    .map_err(|error| PollFailure::Delivery(Box::new(error)))?;
            }
        }
        // Compare-and-swap the cursor only after preparing every delivery in the page.
        let committed = self.retry_storage(context, || {
            match self
                .cursor
                .replace_poll_cursor(&record.revision, state.clone())
            {
                Ok(_) => Ok(true),
                Err(ProjectConfigError::ObjectConflict(_)) => Ok(false),
                Err(error) => Err(Box::new(error) as TriggerError),
            }
        })?;
        if durable {
            for event in &page.events {
                deliver_trigger(context, target, event, None)
                    .map_err(|error| PollFailure::Delivery(Box::new(error)))?;
            }
        }
        Ok(committed && page.more)
    }

    fn retry_storage<T>(
        &self,
        context: &TriggerContext,
        mut operation: impl FnMut() -> Result<T, TriggerError>,
    ) -> Result<T, PollFailure> {
        let mut failures = 0u32;
        loop {
            context
                .cancellation()
                .check_cancelled()
                .map_err(|error| PollFailure::Delivery(Box::new(error)))?;
            match operation() {
                Ok(value) => return Ok(value),
                Err(error) if is_trigger_delivery_aborted(error.as_ref()) => {
                    return Err(PollFailure::Delivery(error));
                }
                Err(error)
                    if error
                        .downcast_ref::<ProjectConfigError>()
                        .is_some_and(permanent_storage_failure) =>
                {
                    return Err(PollFailure::Delivery(error));
                }
                Err(_) => {
                    failures = failures.saturating_add(1_u32);
                    wait_for_trigger_delay(context.cancellation(), self.schedule.backoff(failures))
                        .map_err(|error| PollFailure::Delivery(Box::new(error)))?;
                }
            }
        }
    }
}

impl TriggerSource<DatabaseRowChangedEvent> for RowChangeSource {
    fn run(
        &self,
        context: &TriggerContext,
        target: Arc<dyn TriggerTarget<DatabaseRowChangedEvent>>,
    ) -> Result<(), TriggerError> {
        let schedule = self.schedule;
        let jitter = |delay| schedule.jittered(delay, fastrand::f64());
        let mut delay = schedule
            .interval
            .mul_f64(schedule.jitter_fraction.unwrap_or(0.0) * fastrand::f64());
        let mut failures = 0u32;
        let mut pages = 0;
        loop {
            wait_for_trigger_delay(context.cancellation(), delay)?;
            match self.poll_page(context, target.as_ref()) {
                Ok(more) => {
                    failures = 0;
                    pages += 1;
                    if more && pages < schedule.maximum_pages_per_poll {
                        delay = Duration::ZERO;
                    } else {
                        pages = 0;
                        delay = jitter(schedule.interval);
                    }
                }
                Err(PollFailure::Provider(FetchError::Cancelled)) => return Ok(()),
                Err(PollFailure::Provider(FetchError::RateLimited(after))) => {
                    delay = after;
                    pages = 0;
                    log_trigger_record(
                        None,
                        context,
                        TriggerLogLevel::Warn,
                        "Notion rate limited the polling connection",
                        Default::default(),
                    );
                }
                Err(PollFailure::Delivery(error)) => return Err(error),
                Err(PollFailure::Storage(error)) if permanent_storage_failure(&error) => {
                    return Err(Box::new(error));
                }
                Err(_) => {
                    failures = failures.saturating_add(1);
                    pages = 0;
                    delay = jitter(schedule.backoff(failures));
                    log_trigger_record(
                        None,
                        context,
                        TriggerLogLevel::Warn,
                        "Notion row polling failed; retrying",
                        Default::default(),
                    );
                }
            }
        }
    }
}

enum PollFailure {
    Provider(FetchError),
    Storage(ProjectConfigError),
    Delivery(TriggerError),
}

impl From<FetchError> for PollFailure {
    fn from(error: FetchError) -> Self {
        Self::Provider(error)
    }
}

fn permanent_storage_failure(error: &ProjectConfigError) -> bool {
    matches!(
        error,
        ProjectConfigError::PollCursorDocumentInvalid
            | ProjectConfigError::PollCursorTooLarge
            | ProjectConfigError::Invalid(_)
    )
}

fn cursor_state(
    previous: Option<PollCursorState>,
    page: &ChangePage,
    seeded: bool,
) -> Result<PollCursorState, ProjectConfigError> {
    let was_seeded = previous.is_some();
    let mut state = previous.unwrap_or_default();
    let now = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default()
        .as_millis() as i64;
    state.token.clone_from(&page.token);
    state.snapshot = None;
    state.committed_at_unix_ms = now;
    state.commit_count = state
        .commit_count
        .checked_add(1)
        .ok_or(ProjectConfigError::PollCursorDocumentInvalid)?;
    if seeded {
        state.seeded_at_unix_ms = now;
        if was_seeded {
            state.reset_count = state
                .reset_count
                .checked_add(1)
                .ok_or(ProjectConfigError::PollCursorDocumentInvalid)?;
            state.last_reset_at_unix_ms = Some(now);
        }
    }
    state.validate()?;
    Ok(state)
}

#[derive(Default)]
pub(crate) struct PollQuota(Mutex<QuotaState>);

#[derive(Default)]
struct QuotaState {
    until: Option<Instant>,
    limits: u32,
}

impl PollQuota {
    pub(crate) fn request<T>(
        &self,
        context: &TriggerContext,
        schedule: &PollSchedule,
        query: impl FnOnce() -> Result<T, FetchError>,
    ) -> Result<T, FetchError> {
        loop {
            context
                .cancellation()
                .check_cancelled()
                .map_err(|_| FetchError::Cancelled)?;
            let mut quota = self.0.lock().unwrap_or_else(|error| error.into_inner());
            let delay = quota.until.map_or(Duration::ZERO, |until| {
                until.saturating_duration_since(Instant::now())
            });
            if !delay.is_zero() {
                drop(quota);
                wait_for_trigger_delay(context.cancellation(), delay)
                    .map_err(|_| FetchError::Cancelled)?;
                continue;
            }
            context
                .cancellation()
                .check_cancelled()
                .map_err(|_| FetchError::Cancelled)?;
            // Serial dispatch ensures another binding sees the rate limit before sending.
            return match query() {
                Err(FetchError::RateLimited(after)) => {
                    quota.limits = quota.limits.saturating_add(1);
                    let delay = if after.is_zero() {
                        schedule.jittered(schedule.backoff(quota.limits), fastrand::f64())
                    } else {
                        after.max(schedule.interval)
                    };
                    quota.until = Instant::now().checked_add(delay);
                    Err(FetchError::RateLimited(delay))
                }
                result => {
                    if result.is_ok() {
                        *quota = QuotaState::default();
                    }
                    result
                }
            };
        }
    }
}
