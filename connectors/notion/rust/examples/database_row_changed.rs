// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_notion::{
    DatabaseRowChangeKind, DatabaseRowChangedEvent, define_database_row_changed_trigger_binding,
    new_project_database_row_changed_trigger,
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

const CONNECTION_NAME: &str = "notion-row-watcher";
const BINDING_NAME: &str = "database-row-changes";

#[derive(Clone, Debug, Deserialize, PartialEq, Serialize)]
#[serde(rename_all = "camelCase")]
struct RowChangeInput {
    data_source_id: String,
    row_id: String,
    title: String,
    change_kind: String,
    last_edited_time: String,
}

impl RowChangeInput {
    fn from_event(event: &DatabaseRowChangedEvent) -> Self {
        let kind = match event.change_kind {
            DatabaseRowChangeKind::Created => "created",
            DatabaseRowChangeKind::Updated => "updated",
        };
        Self {
            data_source_id: event.data_source_id.clone(),
            row_id: event.row.id.clone(),
            title: event.row.title.clone(),
            change_kind: kind.into(),
            last_edited_time: event.row.last_edited_time.clone(),
        }
    }
}

// dex:group group-id:change group-label:"Notion row change"
// dex:explanation text:"Return the row version from the watched Notion data source."
#[derive(Default)]
struct ReturnChangedRow;
impl Step for ReturnChangedRow {
    type Input = RowChangeInput;
    fn execute(&self, _: &mut Context, change: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(change))
    }
}
#[derive(Default)]
struct RustNotionDatabaseRowChange {
    row: ReturnChangedRow,
}
impl Flow for RustNotionDatabaseRowChange {
    type StartInput = RowChangeInput;
    fn steps(&self) -> StepList<'_, RowChangeInput> {
        StepList::start(&self.row)
    }
}
impl RustNotionDatabaseRowChange {
    fn row_changed_binding() -> TriggerBindingDefinition {
        let units = vec![ConnectorUiUnit {
            id: "watchedDataSource".into(),
            unit_id: "dataSourcePicker".into(),
            label: "Watched database".into(),
            required: true,
            description: "At https://app.notion.com open the shared database and choose its ••• menu > Copy link. Paste that link and select a data source, or copy its ID from Settings > Manage data sources > Copy data source ID. The picker saves the ID and name as non-secret binding configuration. Save the binding before starting the Worker. Existing rows form a baseline. Restart the Worker after changing sources to record a new baseline.".into(),
            bindings: vec![
                ConnectorUiBinding { port: "dataSourceId".into(), json_pointer: "/dataSourceId".into() },
                ConnectorUiBinding { port: "dataSourceName".into(), json_pointer: "/dataSourceName".into() },
            ],
        }];
        define_database_row_changed_trigger_binding(
            CONNECTION_NAME,
            BINDING_NAME,
            Some(ConnectorConfigurationUi { units }),
        )
    }
}

struct RowChangeWorker {
    worker: Arc<Worker>,
    trigger: Arc<dyn TriggerRunner>,
    #[cfg(test)]
    client: Arc<Client>,
    cache: Arc<BlobCache>,
}
impl RowChangeWorker {
    fn open(project: &LoadedProject, cache_path: &Path) -> Result<Self, Box<dyn Error>> {
        let registry = Registry::new().register(RustNotionDatabaseRowChange::default())?;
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
        let binding = RustNotionDatabaseRowChange::row_changed_binding();
        let target = new_dex_flow_trigger_target(DexFlowTriggerTargetConfig {
            client: client.clone(),
            flow: RustNotionDatabaseRowChange::default(),
            accepts_event: Box::new(
                |_: &dex_connectors_sdk::trigger::TriggerEvent<DatabaseRowChangedEvent>| true,
            ),
            resolve_flow_id: Box::new(|event| format!("rust-notion-row-change-{}", event.id)),
            map_to_flow_input: Box::new(|event| Ok(RowChangeInput::from_event(&event.payload))),
            logger: None,
        });
        let trigger = new_project_database_row_changed_trigger(
            project,
            &binding.connection_name,
            &binding.binding_name,
            target,
        )?;
        Ok(Self {
            worker,
            trigger,
            #[cfg(test)]
            client,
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
                .map_err(|_| "Notion Worker thread panicked")??;
            result
        });
        self.cache.close()?;
        result
    }
}
fn main() -> Result<(), Box<dyn Error>> {
    let mut arguments = std::env::args().skip(1);
    if let Some(flag) = arguments.next() {
        let release_tag = arguments
            .next()
            .ok_or("Expected the Notion Go release tag")?;
        if flag != "--with-trigger-binding" || arguments.next().is_some() {
            return Err(
                "Usage: database_row_changed [--with-trigger-binding <release-tag>]".into(),
            );
        }
        return write_configurable_graph(&release_tag);
    }
    let project = load_from_environment()?;
    let directory = tempfile::tempdir()?;
    let worker = RowChangeWorker::open(&project, directory.path())?;
    worker
        .run(&TriggerContext::new())
        .map_err(|err| err as Box<dyn Error>)
}

fn write_configurable_graph(release_tag: &str) -> Result<(), Box<dyn Error>> {
    let mut graph: serde_json::Value = serde_json::from_reader(std::io::stdin().lock())?;
    let graph_v2 = graph["v2"]
        .as_object_mut()
        .ok_or("Expected a Flow Definition Graph 2.0")?;
    let binding = RustNotionDatabaseRowChange::row_changed_binding();
    graph_v2.insert(
        "connectorTriggerBindings".into(),
        serde_json::json!([{
            "connectorId": binding.definition.trigger.connector_id,
            "triggerName": binding.definition.trigger.trigger_name,
            "connectionName": binding.connection_name,
            "bindingName": binding.binding_name,
            "releaseTag": release_tag,
            "configurationEnabled": true,
            "configurationUI": binding.configuration_ui
        }]),
    );
    serde_json::to_writer_pretty(std::io::stdout().lock(), &graph)?;
    Ok(())
}

#[cfg(test)]
#[path = "support/database_row_changed_test.rs"]
mod tests;
