// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_atlassian_trello::{
    CardChangedEvent, define_card_changed_trigger_binding, new_project_card_changed_trigger,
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

const CONNECTION_NAME: &str = "trello";
const BINDING_NAME: &str = "board-card-changes";

#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct CardChangeInput {
    action_id: String,
    card_id: String,
    comment_text: String,
}

// dex:group group-id:change group-label:"Card change"
// dex:explanation text:"Return the Trello card action that started this Flow."
#[derive(Default)]
struct ReturnChangedCard;
impl Step for ReturnChangedCard {
    type Input = CardChangeInput;
    fn execute(&self, _: &mut Context, change: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(change))
    }
}
#[derive(Default)]
struct RustTrelloCardChange {
    record: ReturnChangedCard,
}
impl Flow for RustTrelloCardChange {
    type StartInput = CardChangeInput;
    fn steps(&self) -> StepList<'_, CardChangeInput> {
        StepList::start(&self.record)
    }
}
impl RustTrelloCardChange {
    fn card_changed_binding() -> TriggerBindingDefinition {
        define_card_changed_trigger_binding(
            CONNECTION_NAME,
            BINDING_NAME,
            Some(ConnectorConfigurationUi {
                units: vec![ConnectorUiUnit {
                    id: "watchedBoard".into(),
                    unit_id: "boardInput".into(),
                    label: "Watched board".into(),
                    description: "Open your board at https://trello.com as the member used by this connection. Paste its address (https://trello.com/b/<short link>/<board name>) to save its 8-character short link, or paste its 24-character board ID. The board identifier is saved in this binding and is not secret. Card changes on the board start this Flow. The board is required, so a blank value prevents the Worker from starting. After saving a new board, restart the Worker to record its baseline without starting Flows for prior actions.".into(),
                    required: true,
                    bindings: vec![ConnectorUiBinding { port: "boardId".into(), json_pointer: "/boardId".into() }],
                }],
            }),
        )
    }
}

struct CardChangeWorker {
    worker: Arc<Worker>,
    trigger: Arc<dyn TriggerRunner>,
    cache: Arc<BlobCache>,
}
impl CardChangeWorker {
    fn open(project: &LoadedProject, cache_path: &Path) -> Result<Self, Box<dyn Error>> {
        let registry = Registry::new().register(RustTrelloCardChange::default())?;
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
        let binding = RustTrelloCardChange::card_changed_binding();
        let target = new_dex_flow_trigger_target(DexFlowTriggerTargetConfig {
            client: client.clone(),
            flow: RustTrelloCardChange::default(),
            accepts_event: Box::new(
                |_: &dex_connectors_sdk::trigger::TriggerEvent<CardChangedEvent>| true,
            ),
            resolve_flow_id: Box::new(|event| format!("trello-card-change-{}", event.id)),
            map_to_flow_input: Box::new(|event| {
                Ok(CardChangeInput {
                    action_id: event.payload.action_id.clone(),
                    card_id: event.payload.card.id.clone(),
                    comment_text: event.payload.comment_text.clone(),
                })
            }),
            logger: None,
        });
        let trigger = new_project_card_changed_trigger(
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
                .map_err(|_| "Trello Worker thread panicked")??;
            result
        });
        self.cache.close()?;
        result
    }
}
fn main() -> Result<(), Box<dyn Error>> {
    let project = load_from_environment()?;
    let directory = tempfile::tempdir()?;
    let worker = CardChangeWorker::open(&project, directory.path())?;
    worker
        .run(&TriggerContext::new())
        .map_err(|err| err as Box<dyn Error>)
}

#[cfg(test)]
#[path = "support/card_changed_integration.rs"]
mod integration;
