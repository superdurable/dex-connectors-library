// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_airtable::{
    RecordChangedEvent, define_record_changed_trigger_binding, new_project_record_changed_trigger,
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
use std::{error::Error, path::Path, sync::Arc, time::Duration};

const CONNECTION_NAME: &str = "airtable";
const BINDING_NAME: &str = "intake-record-changed";

// dex:group group-id:change group-label:"Record change"
// dex:explanation text:"Return the record change from the watched Airtable table."
#[derive(Default)]
struct ReturnChangedRecord;
impl Step for ReturnChangedRecord {
    type Input = RecordChangedEvent;
    fn execute(&self, _: &mut Context, change: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(change))
    }
}
#[derive(Default)]
struct RustAirtableRecordChange {
    record: ReturnChangedRecord,
}
impl Flow for RustAirtableRecordChange {
    type StartInput = RecordChangedEvent;
    fn steps(&self) -> StepList<'_, RecordChangedEvent> {
        StepList::start(&self.record)
    }
}
impl RustAirtableRecordChange {
    fn record_changed_binding() -> TriggerBindingDefinition {
        let units = vec![
            picker(
                "intakeBase",
                "basePicker",
                "Base",
                "Select the base that holds the table to watch; Load bases lists the bases the personal access token can reach, and the picker stores the base ID and name. To enter the ID instead, copy the app followed by 14 letters and digits from the base's https://airtable.com/ address. It cannot be blank.",
                &["baseId", "baseName"],
            ),
            picker(
                "intakeTable",
                "tablePicker",
                "Table",
                "Select the table whose created and changed records start this Flow, after saving the base; the picker stores the table ID, which keeps working after a rename, and the table name. Records already in the table when the Worker first polls never start Flows. It cannot be blank.",
                &["baseId", "tableId", "tableName"],
            ),
            picker(
                "intakeLastModified",
                "lastModifiedTimeFieldPicker",
                "Last modified time field",
                "Select the table's Last modified time field, after saving the table; the picker stores the field ID and name. If the table has none, add a field of type Last modified time with Include time turned on in Airtable. Its setting decides what counts as a change: all fields, or only the fields it watches, so a Status-only field starts a Flow only when Status changes. It cannot be blank.",
                &["baseId", "tableId", "fieldId", "fieldName"],
            ),
        ];
        define_record_changed_trigger_binding(
            CONNECTION_NAME,
            BINDING_NAME,
            Some(ConnectorConfigurationUi { units }),
        )
    }
}

fn picker(
    id: &str,
    unit_id: &str,
    label: &str,
    description: &str,
    ports: &[&str],
) -> ConnectorUiUnit {
    ConnectorUiUnit {
        id: id.into(),
        unit_id: unit_id.into(),
        label: label.into(),
        required: true,
        description: description.into(),
        bindings: ports
            .iter()
            .map(|port| ConnectorUiBinding {
                port: (*port).into(),
                json_pointer: format!("/{port}"),
            })
            .collect(),
    }
}

struct RecordChangeWorker {
    worker: Arc<Worker>,
    trigger: Arc<dyn TriggerRunner>,
    #[cfg(test)]
    client: Arc<Client>,
    cache: Arc<BlobCache>,
}
impl RecordChangeWorker {
    fn open(project: &LoadedProject, cache_path: &Path) -> Result<Self, Box<dyn Error>> {
        let registry = Registry::new().register(RustAirtableRecordChange::default())?;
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
        let binding = RustAirtableRecordChange::record_changed_binding();
        let target = new_dex_flow_trigger_target(DexFlowTriggerTargetConfig {
            client: client.clone(),
            flow: RustAirtableRecordChange::default(),
            accepts_event: Box::new(
                |_: &dex_connectors_sdk::trigger::TriggerEvent<RecordChangedEvent>| true,
            ),
            resolve_flow_id: Box::new(|event| format!("airtable-record-change-{}", event.id)),
            map_to_flow_input: Box::new(|event| Ok(event.payload.clone())),
            logger: None,
        });
        let trigger = new_project_record_changed_trigger(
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
                .map_err(|_| "Airtable Worker thread panicked")??;
            result
        });
        self.cache.close()?;
        result
    }
}
fn main() -> Result<(), Box<dyn Error>> {
    let project = load_from_environment()?;
    let directory = tempfile::tempdir()?;
    let worker = RecordChangeWorker::open(&project, directory.path())?;
    worker
        .run(&TriggerContext::new())
        .map_err(|err| err as Box<dyn Error>)
}

#[cfg(test)]
#[path = "support/record_changed_test.rs"]
mod tests;
