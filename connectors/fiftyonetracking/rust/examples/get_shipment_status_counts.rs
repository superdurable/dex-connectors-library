// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_fiftyonetracking::{
    GetShipmentStatusCountsInput, GetShipmentStatusCountsOperation, ShipmentStatusCounts,
    new_get_shipment_status_counts_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "fiftyonetracking";

// dex:group group-id:shipment-overview group-label:"Shipment overview"
// dex:explanation text:"Complete with the provider's shipment overview."
struct ReturnCount;

impl Step for ReturnCount {
    type Input = QueryResult<Option<ShipmentStatusCounts>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ShipmentOverviewFlow {
    query: QueryStep<GetShipmentStatusCountsInput, GetShipmentStatusCountsOperation>,
    complete: ReturnCount,
}

impl ShipmentOverviewFlow {
    fn new(operation: GetShipmentStatusCountsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnCount;
        let config = QueryStepConfig::new(
            "GetShipmentStatusCounts",
            StepAnnotations::new(
                "shipment-overview",
                "Shipment overview",
                "Read the shipment overview.",
            ),
            operation,
            ConnectionRef::new("fiftyonetracking", CONNECTION_NAME),
            |input: &GetShipmentStatusCountsInput| input.clone(),
            BTreeMap::from([("counted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_shipment_status_counts_step(config)?,
            complete,
        })
    }
}

impl Flow for ShipmentOverviewFlow {
    type StartInput = GetShipmentStatusCountsInput;

    fn flow_type(&self) -> &'static str {
        "RustFiftyOneTrackingShipmentOverview"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow = ShipmentOverviewFlow::new(GetShipmentStatusCountsOperation::from_project(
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
    use dex_connectors_sdk::providerhttp::{
        ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, ProviderHttpResponse,
        ProviderHttpTransport, ResponseHeaders,
    };
    use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
    use std::collections::HashMap;
    use std::sync::atomic::{AtomicUsize, Ordering};
    use std::time::{Duration, SystemTime, UNIX_EPOCH};

    #[derive(Default)]
    struct ShipmentOverviewResponse(AtomicUsize);

    impl ProviderHttpTransport for ShipmentOverviewResponse {
        fn send(
            &self,
            request: &ProviderHttpRequest,
            _: Duration,
        ) -> Result<ProviderHttpResponse, ProviderHttpError> {
            let index = self.0.fetch_add(1, Ordering::SeqCst);
            assert_eq!(
                request.url,
                "https://api.51tracking.com/v3/trackings/status"
            );
            let body = r#"{"code":200,"data":{"pending":1,"notfound":2,"transit":3,"pickup":4,"delivered":9223372036854775807,"expired":6,"undelivered":7,"exception":8,"private":"excluded"}}"#;
            Ok(ProviderHttpResponse::new(
                if index == 0 { 503 } else { 200 },
                ResponseHeaders::new(vec![]),
                Box::new(std::io::Cursor::new(body.as_bytes())),
            ))
        }
    }

    #[test]
    fn shipment_overview_retries_and_completes() -> Result<(), Box<dyn Error>> {
        let provider = Arc::new(ShipmentOverviewResponse::default());
        let connection = ConnectionRef::new("fiftyonetracking", CONNECTION_NAME);
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            connection,
            SecretString::new("secretTestKey"),
        )])));
        let new_flow = || {
            let http =
                ProviderHttpClient::with_transport(provider.clone(), Duration::from_secs(15))?;
            ShipmentOverviewFlow::new(GetShipmentStatusCountsOperation::with_http_client(
                credentials.clone(),
                http,
                1 << 20,
            )?)
        };
        let registry = Registry::new().register(new_flow()?)?;
        let directory = tempfile::tempdir()?;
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
                "rust-shipment-overview-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(
                &new_flow()?,
                &flow_id,
                GetShipmentStatusCountsInput::default(),
            )?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: ShipmentStatusCounts = result.single_output()?;

            assert_eq!(output.delivered, i64::MAX);
            assert_eq!(provider.0.load(Ordering::SeqCst), 2);
            Ok(())
        })();
        worker.stop();
        thread.join().expect("Worker thread")?;
        cache.close()?;
        verification
    }
}
