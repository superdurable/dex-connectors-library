// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_atlassian_confluence::{
    PageChangeKind, PageChangedEvent, define_page_changed_trigger_binding,
    new_project_page_changed_trigger,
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

const CONNECTION_NAME: &str = "confluence";
const BINDING_NAME: &str = "watched-page-changes";

#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct PageChangeInput {
    cloud_id: String,
    page_id: String,
    space_key: String,
    version: i64,
    change_kind: String,
}

// dex:group group-id:change group-label:"Page change"
// dex:explanation text:"Return the Confluence page version that started this Flow."
#[derive(Default)]
struct ReturnChangedPage;
impl Step for ReturnChangedPage {
    type Input = PageChangeInput;
    fn execute(&self, _: &mut Context, change: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(change))
    }
}
#[derive(Default)]
struct RustConfluencePageChange {
    record: ReturnChangedPage,
}
impl Flow for RustConfluencePageChange {
    type StartInput = PageChangeInput;
    fn steps(&self) -> StepList<'_, PageChangeInput> {
        StepList::start(&self.record)
    }
}
impl RustConfluencePageChange {
    fn page_changed_binding() -> TriggerBindingDefinition {
        define_page_changed_trigger_binding(
            CONNECTION_NAME,
            BINDING_NAME,
            Some(ConnectorConfigurationUi {
                units: vec![ConnectorUiUnit {
                    id: "watchedSpace".into(),
                    unit_id: "spacePicker".into(),
                    label: "Watched space".into(),
                    description: "Choose the Confluence space whose created and updated pages start this Flow. The picker lists spaces the connection can view and saves the non-secret space ID, key, and name in this binding. Find the same spaces at https://<your-site>.atlassian.net/wiki/spaces. A key looks like OPS. Leave the picker blank to watch every visible space. Restart the Worker after changing the space so it records a baseline without starting Flows for existing pages.".into(),
                    required: false,
                    bindings: vec![
                        ConnectorUiBinding { port: "spaceId".into(), json_pointer: "/spaceId".into() },
                        ConnectorUiBinding { port: "spaceKey".into(), json_pointer: "/spaceKey".into() },
                        ConnectorUiBinding { port: "spaceName".into(), json_pointer: "/spaceName".into() },
                    ],
                }],
            }),
        )
    }
}

struct PageChangeWorker {
    worker: Arc<Worker>,
    trigger: Arc<dyn TriggerRunner>,
    cache: Arc<BlobCache>,
}
impl PageChangeWorker {
    fn open(project: &LoadedProject, cache_path: &Path) -> Result<Self, Box<dyn Error>> {
        let registry = Registry::new().register(RustConfluencePageChange::default())?;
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
        let binding = RustConfluencePageChange::page_changed_binding();
        let target = new_dex_flow_trigger_target(DexFlowTriggerTargetConfig {
            client: client.clone(),
            flow: RustConfluencePageChange::default(),
            accepts_event: Box::new(
                |_: &dex_connectors_sdk::trigger::TriggerEvent<PageChangedEvent>| true,
            ),
            resolve_flow_id: Box::new(|event| format!("rust-{}", event.id)),
            map_to_flow_input: Box::new(|event| {
                let change = &event.payload;
                let kind = match change.change_kind {
                    PageChangeKind::Created => "created",
                    PageChangeKind::Updated => "updated",
                };
                Ok(PageChangeInput {
                    cloud_id: change.cloud_id.clone(),
                    page_id: change.page.id.clone(),
                    space_key: change.page.space_key.clone(),
                    version: change.page.version_number,
                    change_kind: kind.into(),
                })
            }),
            logger: None,
        });
        let trigger = new_project_page_changed_trigger(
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
                .map_err(|_| "Confluence Worker thread panicked")??;
            result
        });
        self.cache.close()?;
        result
    }
}
fn main() -> Result<(), Box<dyn Error>> {
    let project = load_from_environment()?;
    let directory = tempfile::tempdir()?;
    let worker = PageChangeWorker::open(&project, directory.path())?;
    worker
        .run(&TriggerContext::new())
        .map_err(|err| err as Box<dyn Error>)
}

#[cfg(test)]
#[path = "support/page_changed_integration.rs"]
mod integration;
