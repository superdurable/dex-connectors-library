// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_linkedin::{
    ProfileChangedEvent, define_profile_changed_trigger_binding,
    new_project_profile_changed_trigger,
};
use dex_connectors_sdk::{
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

const CONNECTION_NAME: &str = "linkedin-profile-watcher";
const BINDING_NAME: &str = "own-profile-changes";

// dex:group group-id:change group-label:"Profile change"
// dex:explanation text:"Return the connected member’s previous and current claims and the changed field names."
#[derive(Default)]
struct RecordProfileChange;
impl Step for RecordProfileChange {
    type Input = ProfileChangedEvent;
    fn execute(&self, _: &mut Context, change: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(change))
    }
}
#[derive(Default)]
struct RustLinkedInProfileChange {
    record: RecordProfileChange,
}
impl Flow for RustLinkedInProfileChange {
    type StartInput = ProfileChangedEvent;
    fn steps(&self) -> StepList<'_, ProfileChangedEvent> {
        StepList::start(&self.record)
    }
}
impl RustLinkedInProfileChange {
    fn profile_changed_binding() -> TriggerBindingDefinition {
        define_profile_changed_trigger_binding(CONNECTION_NAME, BINDING_NAME, None)
    }
}

struct ProfileChangeWorker {
    worker: Arc<Worker>,
    trigger: Arc<dyn TriggerRunner>,
    #[cfg(test)]
    client: Arc<Client>,
    cache: Arc<BlobCache>,
}
impl ProfileChangeWorker {
    fn open(project: &LoadedProject, cache_path: &Path) -> Result<Self, Box<dyn Error>> {
        let registry = Registry::new().register(RustLinkedInProfileChange::default())?;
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
        let binding = RustLinkedInProfileChange::profile_changed_binding();
        let target = new_dex_flow_trigger_target(DexFlowTriggerTargetConfig {
            client: client.clone(),
            flow: RustLinkedInProfileChange::default(),
            accepts_event: Box::new(
                |_: &dex_connectors_sdk::trigger::TriggerEvent<ProfileChangedEvent>| true,
            ),
            resolve_flow_id: Box::new(|event| format!("linkedin-profile-change-{}", event.id)),
            map_to_flow_input: Box::new(|event| Ok(event.payload.clone())),
            logger: None,
        });
        let trigger = new_project_profile_changed_trigger(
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
                .map_err(|_| "LinkedIn Worker thread panicked")??;
            result
        });
        self.cache.close()?;
        result
    }
}
fn main() -> Result<(), Box<dyn Error>> {
    let project = load_from_environment()?;
    let directory = tempfile::tempdir()?;
    let worker = ProfileChangeWorker::open(&project, directory.path())?;
    worker
        .run(&TriggerContext::new())
        .map_err(|err| err as Box<dyn Error>)
}

#[cfg(test)]
#[path = "support/profile_changed_test.rs"]
mod tests;
