// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_seventeentrack::{
    ListTrackedShipmentsInput, ListTrackedShipmentsOperation, TrackedShipmentPage,
    new_list_tracked_shipments_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "seventeentrack";

// dex:group group-id:shipment-list group-label:"Shipment list"
// dex:explanation text:"Complete with the provider's shipment list."
struct ReturnShipmentPage;

impl Step for ReturnShipmentPage {
    type Input = QueryResult<Option<TrackedShipmentPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ShipmentListFlow {
    query: QueryStep<ListTrackedShipmentsInput, ListTrackedShipmentsOperation>,
    complete: ReturnShipmentPage,
}

impl ShipmentListFlow {
    fn new(operation: ListTrackedShipmentsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnShipmentPage;
        let config = QueryStepConfig::new(
            "ListTrackedShipments",
            StepAnnotations::new("shipment-list", "Shipment list", "Read the shipment list."),
            operation,
            ConnectionRef::new("seventeentrack", CONNECTION_NAME),
            |input: &ListTrackedShipmentsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_tracked_shipments_step(config)?,
            complete,
        })
    }
}

impl Flow for ShipmentListFlow {
    type StartInput = ListTrackedShipmentsInput;

    fn flow_type(&self) -> &'static str {
        "RustSeventeenTrackShipmentList"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow = ShipmentListFlow::new(ListTrackedShipmentsOperation::from_project(
        &project,
        CONNECTION_NAME,
    )?)?;
    let registry = Registry::new().register(flow)?;
    let directory = tempfile::tempdir()?;
    let cache = Arc::new(BlobCache::open(BlobCacheConfig::new(
        directory.path(),
        16 << 20,
        1000,
    )?)?);
    let address =
        std::env::var("DEX_FLOW_SERVICE_ADDRESS").unwrap_or_else(|_| "127.0.0.1:8801".into());
    let worker = Worker::try_new(
        registry,
        Arc::clone(&cache),
        WorkerOptions::new().server_address(address),
    )?;
    let result = worker.start();
    cache.close()?;
    result?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use dex_connectors_sdk::dex_sdk::{Client, ClientOptions, FlowStatus};
    use dex_connectors_sdk::projectconfig::load_from_environment_values;
    use serde_json::json;
    use std::collections::HashMap;
    use std::time::{Duration, SystemTime, UNIX_EPOCH};
    use tiny_http::{Response, Server};

    #[test]
    fn shipment_query_resolves_rotated_key_after_retry() -> Result<(), Box<dyn Error>> {
        let directory = tempfile::tempdir()?;
        let file = tempfile::NamedTempFile::new_in(directory.path())?;
        let settings = file.path().to_owned();
        let server = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let base_url = format!("http://{}", server.server_addr());
        let mut document = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"seventeentrack","connectionName":"seventeentrack","modulePath":"github.com/superdurable/dex-connectors-library/connectors/seventeentrack/go",
            "provider":"seventeentrack","configuration":{"baseUrl":base_url,"timeout":0,"maxResponseBytes":0},
            "credentials":{"api_key":"first-test-key"}}],"triggerBindings":[]});
        std::fs::write(&settings, serde_json::to_vec(&document)?)?;
        let project = load_from_environment_values(
            &HashMap::from([(
                "DEX_CONNECTOR_CONFIG_FILE".to_owned(),
                settings.to_string_lossy().into_owned(),
            )]),
            None,
        )?;
        let provider = std::thread::spawn(move || -> Result<(), String> {
            for (index, key) in ["first-test-key", "rotated-test-key"].iter().enumerate() {
                let mut request = server
                    .recv_timeout(Duration::from_secs(40))
                    .map_err(|e| e.to_string())?
                    .ok_or("shipment request timeout")?;
                assert_eq!(request.url(), "/track/v2.4/gettracklist");
                assert_eq!(request.method(), &tiny_http::Method::Post);
                assert_eq!(
                    request
                        .headers()
                        .iter()
                        .find(|h| h.field.equiv("17token"))
                        .unwrap()
                        .value
                        .as_str(),
                    *key
                );
                let body: serde_json::Value =
                    serde_json::from_reader(request.as_reader()).map_err(|e| e.to_string())?;
                assert_eq!(body, json!({"page_no":2}));
                if index == 0 {
                    document["connections"][0]["credentials"]["api_key"] =
                        json!("rotated-test-key");
                    std::fs::write(&settings, document.to_string()).map_err(|e| e.to_string())?;
                    request
                        .respond(Response::empty(503))
                        .map_err(|e| e.to_string())?;
                } else {
                    request.respond(Response::from_string(json!({"code":0,"page":{"page_no":2,"data_total":43},"data":{"accepted":[{"number":"RR123456789CN","carrier":3011}]}}).to_string())).map_err(|e|e.to_string())?;
                }
            }
            Ok(())
        });
        let new_flow = || {
            ShipmentListFlow::new(
                ListTrackedShipmentsOperation::from_project(&project, CONNECTION_NAME)
                    .expect("configured shipment operation"),
            )
        };
        let registry = Registry::new().register(new_flow()?)?;
        let cache = Arc::new(BlobCache::open(BlobCacheConfig::new(
            directory.path(),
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
        let client = Client::try_new(
            registry,
            cache.clone(),
            ClientOptions::new().server_address(address),
        )?;
        let running_worker = worker.clone();
        let thread = std::thread::spawn(move || running_worker.start());
        let verification = (|| -> Result<(), Box<dyn Error>> {
            tokio::runtime::Builder::new_current_thread()
                .enable_all()
                .build()?
                .block_on(async {
                    tokio::time::timeout(Duration::from_secs(30), worker.wait_pull_registered())
                        .await
                })??;
            let flow_id = format!(
                "rust-shipment-list-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(
                &new_flow()?,
                &flow_id,
                ListTrackedShipmentsInput { page_number: 2 },
            )?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: TrackedShipmentPage = result.single_output()?;

            assert_eq!(output.page_number, 2);
            assert_eq!(output.total, 43);
            assert_eq!(output.shipments[0].number, "RR123456789CN");
            provider.join().expect("shipment fixture")?;
            Ok(())
        })();
        worker.stop();
        thread.join().expect("Worker thread")?;
        cache.close()?;
        verification
    }
}
