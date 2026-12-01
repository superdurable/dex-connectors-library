// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_google_calendar::{
    EventChangeKind, EventChangedEvent, define_event_changed_trigger_binding,
    new_project_event_changed_trigger,
};
use dex_connectors_sdk::{
    ConnectorConfigurationUi, ConnectorUiBinding, ConnectorUiUnit,
    dex_sdk::{
        BlobCache, BlobCacheConfig, Client, ClientOptions, Context, Flow, HandlerResult, Registry,
        Step, StepDecision, StepList, Worker, WorkerOptions,
    },
    projectconfig::{LoadedProject, load_from_environment},
    trigger::{
        DexFlowTriggerTargetConfig, TriggerBindingDefinition, TriggerContext, TriggerError,
        TriggerRunner, is_trigger_delivery_aborted, new_dex_flow_trigger_target,
    },
};
use serde::{Deserialize, Serialize};
use std::{error::Error, path::Path, sync::Arc, time::Duration};

const CONNECTION_NAME: &str = "google-calendar-watcher";
const BINDING_NAME: &str = "calendar-event-changes";

#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct CalendarChangeInput {
    trigger_event_id: String,
    event_id: String,
    calendar_id: String,
    change_kind: String,
}

// dex:group group-id:change group-label:"Card change"
// dex:explanation text:"Record the Google Calendar change that started this Flow."
#[derive(Default)]
struct RecordEventChange;
impl Step for RecordEventChange {
    type Input = CalendarChangeInput;
    fn execute(&self, _: &mut Context, change: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(change))
    }
}
#[derive(Default)]
struct RustGoogleCalendarEventChange {
    record: RecordEventChange,
}
impl Flow for RustGoogleCalendarEventChange {
    type StartInput = CalendarChangeInput;
    fn steps(&self) -> StepList<'_, CalendarChangeInput> {
        StepList::start(&self.record)
    }
}
impl RustGoogleCalendarEventChange {
    fn event_changed_binding() -> TriggerBindingDefinition {
        define_event_changed_trigger_binding(
            CONNECTION_NAME,
            BINDING_NAME,
            Some(ConnectorConfigurationUi {
                units: vec![ConnectorUiUnit {
                    id: "watchedCalendar".into(),
                    unit_id: "calendarPicker".into(),
                    label: "Watched calendar".into(),
                    description: "Choose the calendar whose created, updated, and cancelled events start this Flow. The picker lists the authorized account's calendars from https://calendar.google.com and saves the calendar ID and display name as binding configuration. Leave it unsaved to watch the account's primary calendar. Restart the Worker after saving a different calendar so the Trigger records its new baseline.".into(),
                    required: false,
                    bindings: vec![
                        ConnectorUiBinding { port: "calendarId".into(), json_pointer: "/calendarId".into() },
                        ConnectorUiBinding { port: "calendarName".into(), json_pointer: "/calendarName".into() },
                    ],
                }],
            }),
        )
    }
}

struct CalendarChangeWorker {
    worker: Arc<Worker>,
    trigger: Arc<dyn TriggerRunner>,
    cache: Arc<BlobCache>,
}
impl CalendarChangeWorker {
    fn open(project: &LoadedProject, cache_path: &Path) -> Result<Self, Box<dyn Error>> {
        let registry = Registry::new().register(RustGoogleCalendarEventChange::default())?;
        let cache = Arc::new(BlobCache::open(BlobCacheConfig::new(
            cache_path,
            16 << 20,
            1000,
        )?)?);
        let address =
            std::env::var("DEX_FLOW_SERVICE_ADDRESS").unwrap_or_else(|_| "127.0.0.1:8801".into());
        let worker = Arc::new(Worker::try_new(
            registry.clone(),
            cache.clone(),
            WorkerOptions::new().server_address(&address),
        )?);
        let client = Arc::new(Client::try_new(
            registry,
            cache.clone(),
            ClientOptions::new().server_address(address),
        )?);
        let binding = RustGoogleCalendarEventChange::event_changed_binding();
        let target = new_dex_flow_trigger_target(DexFlowTriggerTargetConfig {
            client: client.clone(),
            flow: RustGoogleCalendarEventChange::default(),
            accepts_event: Box::new(
                |_: &dex_connectors_sdk::trigger::TriggerEvent<EventChangedEvent>| true,
            ),
            resolve_flow_id: Box::new(|event| format!("google-calendar-event-change-{}", event.id)),
            map_to_flow_input: Box::new(|event| {
                Ok(CalendarChangeInput {
                    trigger_event_id: event.id.clone(),
                    calendar_id: event.payload.calendar_id.clone(),
                    event_id: event.payload.event.id.clone(),
                    change_kind: match event.payload.change_kind {
                        EventChangeKind::Created => "created",
                        EventChangeKind::Updated => "updated",
                        EventChangeKind::Cancelled => "cancelled",
                    }
                    .into(),
                })
            }),
            logger: None,
        });
        let trigger = new_project_event_changed_trigger(
            project,
            &binding.connection_name,
            &binding.binding_name,
            target,
        )?;
        Ok(Self {
            worker,
            trigger,
            cache,
        })
    }
    fn run(&self, context: &TriggerContext) -> Result<(), TriggerError> {
        let runtime = tokio::runtime::Builder::new_current_thread()
            .enable_all()
            .build()?;
        let result = std::thread::scope(|scope| -> Result<(), TriggerError> {
            let running = scope.spawn(|| {
                let result = self.worker.start();
                context.cancellation().cancel();
                result
            });
            let result = (|| -> Result<(), TriggerError> {
                runtime.block_on(async {
                    tokio::time::timeout(
                        Duration::from_secs(15),
                        self.worker.wait_pull_registered(),
                    )
                    .await
                })??;
                match self.trigger.run(context) {
                    Err(e) if is_trigger_delivery_aborted(e.as_ref()) => Ok(()),
                    other => other,
                }
            })();
            self.worker.stop();
            running
                .join()
                .map_err(|_| "Google Calendar Worker thread panicked")??;
            result
        });
        self.cache.close()?;
        result
    }
}
fn with_trigger_binding(
    mut graph: serde_json::Value,
    release: &str,
) -> Result<serde_json::Value, Box<dyn Error>> {
    if graph["flow"]["name"] != "RustGoogleCalendarEventChange" {
        return Err("Expected the RustGoogleCalendarEventChange Flow Definition Graph".into());
    }
    let graph_version = graph
        .get_mut("v2")
        .and_then(serde_json::Value::as_object_mut)
        .ok_or("Expected a Flow Definition Graph 2.0")?;
    let binding = RustGoogleCalendarEventChange::event_changed_binding();
    graph_version.entry("connectorTriggerBindings").or_insert_with(|| serde_json::json!([{
        "connectorId": binding.definition.trigger.connector_id,
        "triggerName": binding.definition.trigger.trigger_name,
        "connectionName": binding.connection_name,
        "bindingName": binding.binding_name,
        "modulePath": "github.com/superdurable/dex-connectors-library/connectors/google/calendar/go",
        "moduleVersion": release,
        "configurationEnabled": true,
        "configurationUI": binding.configuration_ui,
    }]));
    Ok(graph)
}

fn main() -> Result<(), Box<dyn Error>> {
    let args: Vec<_> = std::env::args().skip(1).collect();
    if let [flag, release] = args.as_slice()
        && flag == "--add-trigger-binding"
    {
        let graph = serde_json::from_reader(std::io::stdin().lock())?;
        serde_json::to_writer(
            std::io::stdout().lock(),
            &with_trigger_binding(graph, release)?,
        )?;
        return Ok(());
    }
    if !args.is_empty() {
        return Err(
            "Use --add-trigger-binding <Google Calendar Connector release> or run without arguments".into(),
        );
    }
    let project = load_from_environment()?;
    let directory = tempfile::tempdir()?;
    let worker = CalendarChangeWorker::open(&project, directory.path())?;
    worker
        .run(&TriggerContext::new())
        .map_err(|err| err as Box<dyn Error>)
}

#[cfg(test)]
#[path = "support/event_changed_integration.rs"]
mod integration;
