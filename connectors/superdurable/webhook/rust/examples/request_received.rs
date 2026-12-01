// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_superdurable_webhook::{
    WebhookRequestEvent, define_request_received_trigger_binding,
    new_project_request_received_endpoint_runner,
};
use dex_connectors_sdk::{
    dex_sdk::{
        BlobCache, BlobCacheConfig, Client, ClientOptions, Context, Flow, HandlerResult, Registry,
        Step, StepDecision, StepList, Worker, WorkerOptions,
    },
    projectconfig::{LoadedProject, load_from_environment},
    trigger::{
        DexFlowTriggerTargetConfig, TriggerBindingDefinition, TriggerContext, TriggerError,
        is_trigger_delivery_aborted, new_dex_flow_trigger_target,
    },
};
use std::{error::Error, path::Path, sync::Arc, time::Duration};

const CONNECTION_NAME: &str = "webhook-form";
const BINDING_NAME: &str = "form-submission-received";

// dex:group group-id:submission group-label:"Webhook submission"
// dex:explanation text:"Return the verified webhook submission."
#[derive(Default)]
struct ReturnSubmission;
impl Step for ReturnSubmission {
    type Input = WebhookRequestEvent;
    fn execute(&self, _: &mut Context, change: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(change))
    }
}
#[derive(Default)]
struct RustWebhookSubmission {
    record: ReturnSubmission,
}
impl Flow for RustWebhookSubmission {
    type StartInput = WebhookRequestEvent;
    fn steps(&self) -> StepList<'_, WebhookRequestEvent> {
        StepList::start(&self.record)
    }
}
impl RustWebhookSubmission {
    fn request_received_binding() -> TriggerBindingDefinition {
        define_request_received_trigger_binding(CONNECTION_NAME, BINDING_NAME, None)
    }
}
struct SubmissionWorker {
    worker: Arc<Worker>,
    trigger: dex_connectors_sdk::webhooktrigger::WebhookEndpointRunner<
        dex_connector_superdurable_webhook::Credentials,
        WebhookRequestEvent,
    >,
    maximum_body_bytes: usize,
    #[cfg(test)]
    client: Arc<Client>,
    cache: Arc<BlobCache>,
}
impl SubmissionWorker {
    fn open(project: &LoadedProject, cache_path: &Path) -> Result<Self, Box<dyn Error>> {
        let registry = Registry::new().register(RustWebhookSubmission::default())?;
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
        let binding = RustWebhookSubmission::request_received_binding();
        let target = new_dex_flow_trigger_target(DexFlowTriggerTargetConfig {
            client: client.clone(),
            flow: RustWebhookSubmission::default(),
            accepts_event: Box::new(
                |_: &dex_connectors_sdk::trigger::TriggerEvent<WebhookRequestEvent>| true,
            ),
            resolve_flow_id: Box::new(|event| format!("rust-webhook-submission-{}", event.id)),
            map_to_flow_input: Box::new(|event| Ok(event.payload.clone())),
            logger: None,
        });
        let trigger = new_project_request_received_endpoint_runner(
            project,
            &binding.connection_name,
            std::collections::BTreeMap::from([(binding.binding_name, target)]),
        )?;
        let key = dex_connectors_sdk::projectconfig::ConnectionKey::new("webhook", CONNECTION_NAME);
        let settings = project
            .connection_configuration(&key)
            .ok_or("Missing webhook connection")?
            .configuration
            .to_json_object()?;
        let limit = settings
            .get("maxBodyBytes")
            .and_then(serde_json::Value::as_u64)
            .unwrap_or(0);
        Ok(Self {
            maximum_body_bytes: if limit == 0 {
                1 << 20
            } else {
                limit.try_into()?
            },
            worker,
            trigger,
            #[cfg(test)]
            client,
            cache,
        })
    }
    fn serve(
        &self,
        server: &tiny_http::Server,
        context: &TriggerContext,
    ) -> Result<(), TriggerError> {
        use std::io::Read;
        while !context.cancellation().is_cancelled() {
            let mut request = match server.recv() {
                Ok(r) => r,
                Err(_) if context.cancellation().is_cancelled() => break,
                Err(e) => return Err(e.into()),
            };
            if request.url().split('?').next() != Some("/webhooks/form-submission") {
                request.respond(tiny_http::Response::empty(404))?;
                continue;
            }
            let mut body = Vec::new();
            request
                .as_reader()
                .take((self.maximum_body_bytes as u64).saturating_add(1))
                .read_to_end(&mut body)?;
            let headers = request
                .headers()
                .iter()
                .map(|h| (h.field.to_string(), h.value.to_string()))
                .collect::<Vec<_>>();
            let response = self.trigger.handle_request(
                request.method().as_str(),
                request.url(),
                &headers,
                &body,
                Some(context.cancellation()),
            );
            let mut outgoing =
                tiny_http::Response::from_data(response.body).with_status_code(response.status);
            for (name, value) in response.headers {
                outgoing.add_header(
                    tiny_http::Header::from_bytes(name, value)
                        .map_err(|_| "Invalid webhook response header")?,
                );
            }
            if let Err(error) = request.respond(outgoing) {
                eprintln!("Webhook response write failed: {}", error.kind());
            }
        }
        Ok(())
    }
    fn run(
        &self,
        context: &TriggerContext,
        server: &tiny_http::Server,
    ) -> Result<(), TriggerError> {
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
                let http = scope.spawn(|| -> Result<(), TriggerError> {
                    let http_result = self.serve(server, context);
                    context.cancellation().cancel();
                    http_result
                });
                let result = self.trigger.run(context);
                context.cancellation().cancel();
                server.unblock();
                http.join().map_err(|_| "Webhook listener panicked")??;
                match result {
                    Err(e) if is_trigger_delivery_aborted(e.as_ref()) => Ok(()),
                    other => other,
                }
            })();
            self.worker.stop();
            running
                .join()
                .map_err(|_| "Webhook Worker thread panicked")??;
            result
        });
        self.cache.close()?;
        result
    }
}
fn main() -> Result<(), Box<dyn Error>> {
    let project = load_from_environment()?;
    let directory = tempfile::tempdir()?;
    let worker = SubmissionWorker::open(&project, directory.path())?;
    let address = std::env::var("WEBHOOK_BIND_ADDRESS").unwrap_or_else(|_| "127.0.0.1:8842".into());
    let server = tiny_http::Server::http(address).map_err(|e| e as Box<dyn Error>)?;
    worker
        .run(&TriggerContext::new(), &server)
        .map_err(|err| err as Box<dyn Error>)
}

#[cfg(test)]
#[path = "support/request_received_test.rs"]
mod tests;
