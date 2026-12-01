// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_atlassian_jira::{
    IssueChangeKind, IssueChangedEvent, define_issue_changed_trigger_binding,
    new_project_issue_changed_trigger,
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

const CONNECTION_NAME: &str = "jira";
const BINDING_NAME: &str = "watched-issue-changes";

#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct IssueChangeInput {
    cloud_id: String,
    issue_id: String,
    issue_key: String,
    updated_at: String,
    change_kind: String,
}

// dex:group group-id:change group-label:"Issue change"
// dex:explanation text:"Return the Jira issue version that started this Flow."
#[derive(Default)]
struct ReturnChangedIssue;
impl Step for ReturnChangedIssue {
    type Input = IssueChangeInput;
    fn execute(&self, _: &mut Context, change: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(change))
    }
}
#[derive(Default)]
struct RustJiraIssueChange {
    record: ReturnChangedIssue,
}
impl Flow for RustJiraIssueChange {
    type StartInput = IssueChangeInput;
    fn steps(&self) -> StepList<'_, IssueChangeInput> {
        StepList::start(&self.record)
    }
}
impl RustJiraIssueChange {
    fn issue_changed_binding() -> TriggerBindingDefinition {
        define_issue_changed_trigger_binding(
            CONNECTION_NAME,
            BINDING_NAME,
            Some(ConnectorConfigurationUi {
                units: vec![ConnectorUiUnit {
                    id: "watchedProject".into(),
                    unit_id: "projectPicker".into(),
                    label: "Watched project".into(),
                    description: "Choose the Jira project whose created and updated issues start this Flow. The picker lists projects this connection can browse and saves the non-secret project ID, key, and name. Find the same project under Projects > View all projects on https://<your-site>.atlassian.net. An ID is numeric, such as 10000, and a key looks like OPS. Leave it blank to watch every browsable project. Restart the Worker after changing the project to record a baseline without delivering existing issues.".into(),
                    required: false,
                    bindings: vec![
                        ConnectorUiBinding { port: "projectId".into(), json_pointer: "/projectId".into() },
                        ConnectorUiBinding { port: "projectKey".into(), json_pointer: "/projectKey".into() },
                        ConnectorUiBinding { port: "projectName".into(), json_pointer: "/projectName".into() },
                    ],
                }],
            }),
        )
    }
}

struct IssueChangeWorker {
    worker: Arc<Worker>,
    trigger: Arc<dyn TriggerRunner>,
    cache: Arc<BlobCache>,
}
impl IssueChangeWorker {
    fn open(project: &LoadedProject, cache_path: &Path) -> Result<Self, Box<dyn Error>> {
        let registry = Registry::new().register(RustJiraIssueChange::default())?;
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
        let binding = RustJiraIssueChange::issue_changed_binding();
        let target = new_dex_flow_trigger_target(DexFlowTriggerTargetConfig {
            client: client.clone(),
            flow: RustJiraIssueChange::default(),
            accepts_event: Box::new(
                |_: &dex_connectors_sdk::trigger::TriggerEvent<IssueChangedEvent>| true,
            ),
            resolve_flow_id: Box::new(|event| format!("rust-{}", event.id)),
            map_to_flow_input: Box::new(|event| {
                let change = &event.payload;
                let kind = match change.change_kind {
                    IssueChangeKind::Created => "created",
                    IssueChangeKind::Updated => "updated",
                };
                Ok(IssueChangeInput {
                    cloud_id: change.cloud_id.clone(),
                    issue_id: change.issue.id.clone(),
                    issue_key: change.issue.key.clone(),
                    updated_at: change.issue.updated_at.to_string(),
                    change_kind: kind.into(),
                })
            }),
            logger: None,
        });
        let trigger = new_project_issue_changed_trigger(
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
                .map_err(|_| "Jira Worker thread panicked")??;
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
    if graph["flow"]["name"] != "RustJiraIssueChange" {
        return Err("Expected the RustJiraIssueChange Flow Definition Graph".into());
    }
    let graph_version = graph
        .get_mut("v2")
        .and_then(serde_json::Value::as_object_mut)
        .ok_or("Expected a Flow Definition Graph 2.0")?;
    let binding = RustJiraIssueChange::issue_changed_binding();
    graph_version.entry("connectorTriggerBindings").or_insert_with(|| serde_json::json!([{
        "connectorId": binding.definition.trigger.connector_id,
        "triggerName": binding.definition.trigger.trigger_name,
        "connectionName": binding.connection_name,
        "bindingName": binding.binding_name,
        "modulePath": "github.com/superdurable/dex-connectors-library/connectors/atlassian/jira/go",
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
            "Use --add-trigger-binding <Jira Connector release> or run without arguments".into(),
        );
    }
    let project = load_from_environment()?;
    let directory = tempfile::tempdir()?;
    let worker = IssueChangeWorker::open(&project, directory.path())?;
    worker
        .run(&TriggerContext::new())
        .map_err(|err| err as Box<dyn Error>)
}

#[cfg(test)]
#[path = "support/issue_changed_integration.rs"]
mod integration;
