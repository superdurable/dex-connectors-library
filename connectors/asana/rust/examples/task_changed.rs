// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_asana::{
    TaskChangedEvent, define_task_changed_trigger_binding, new_project_task_changed_trigger,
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

const CONNECTION_NAME: &str = "asana-task-watcher";
const BINDING_NAME: &str = "project-task-changes";

// dex:group group-id:change group-label:"Task change"
// dex:explanation text:"Record the Asana task, action, and changed field delivered by the watched project."
#[derive(Default)]
struct RecordTaskChange;
impl Step for RecordTaskChange {
    type Input = TaskChangedEvent;
    fn execute(&self, _: &mut Context, change: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(change))
    }
}
#[derive(Default)]
struct RustAsanaTaskChange {
    record: RecordTaskChange,
}
impl Flow for RustAsanaTaskChange {
    type StartInput = TaskChangedEvent;
    fn steps(&self) -> StepList<'_, TaskChangedEvent> {
        StepList::start(&self.record)
    }
}
impl RustAsanaTaskChange {
    fn task_changed_binding() -> TriggerBindingDefinition {
        define_task_changed_trigger_binding(CONNECTION_NAME,BINDING_NAME,Some(ConnectorConfigurationUi{ units:vec![ConnectorUiUnit{
            id:"watchedProject".into(),unit_id:"projectPicker".into(),label:"Watched project".into(),required:true,
            description:"Choose the workspace and project from the connected Asana account. The picker saves their IDs and the project name. A project is required. For manual entry, open the project at https://app.asana.com and copy the non-secret numeric gid after /project/ in its URL. On first start or after changing projects, the Trigger records a baseline. Later task changes start this Flow.".into(),
            bindings:vec![ConnectorUiBinding{port:"workspaceId".into(),json_pointer:"/workspaceId".into()},ConnectorUiBinding{port:"projectId".into(),json_pointer:"/projectId".into()},ConnectorUiBinding{port:"projectName".into(),json_pointer:"/projectName".into()}]
        }]}))
    }
}

struct TaskChangeWorker {
    worker: Arc<Worker>,
    trigger: Arc<dyn TriggerRunner>,
    #[cfg(test)]
    client: Arc<Client>,
    cache: Arc<BlobCache>,
}
impl TaskChangeWorker {
    fn open(project: &LoadedProject, cache_path: &Path) -> Result<Self, Box<dyn Error>> {
        let registry = Registry::new().register(RustAsanaTaskChange::default())?;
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
        let binding = RustAsanaTaskChange::task_changed_binding();
        let target = new_dex_flow_trigger_target(DexFlowTriggerTargetConfig {
            client: client.clone(),
            flow: RustAsanaTaskChange::default(),
            accepts_event: Box::new(
                |_: &dex_connectors_sdk::trigger::TriggerEvent<TaskChangedEvent>| true,
            ),
            resolve_flow_id: Box::new(|event| format!("asana-task-change-{}", event.id)),
            map_to_flow_input: Box::new(|event| Ok(event.payload.clone())),
            logger: None,
        });
        let trigger = new_project_task_changed_trigger(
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
                .map_err(|_| "Asana Worker thread panicked")??;
            result
        });
        self.cache.close()?;
        result
    }
}
fn main() -> Result<(), Box<dyn Error>> {
    let project = load_from_environment()?;
    let directory = tempfile::tempdir()?;
    let worker = TaskChangeWorker::open(&project, directory.path())?;
    worker
        .run(&TriggerContext::new())
        .map_err(|err| err as Box<dyn Error>)
}

#[cfg(test)]
#[path = "support/task_changed_test.rs"]
mod tests;
