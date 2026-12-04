// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_wxpusher::{
    GetSubscriberCountInput, GetSubscriberCountOperation, SubscriberCountResult,
    new_get_subscriber_count_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "wxpusher";

// dex:group group-id:subscription-count group-label:"Subscription count"
// dex:explanation text:"Complete with the provider's subscription count."
struct ReturnCount;

impl Step for ReturnCount {
    type Input = QueryResult<Option<SubscriberCountResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SubscriberCountFlow {
    query: QueryStep<GetSubscriberCountInput, GetSubscriberCountOperation>,
    complete: ReturnCount,
}

impl SubscriberCountFlow {
    fn new(operation: GetSubscriberCountOperation) -> Result<Self, ValidationError> {
        let complete = ReturnCount;
        let config = QueryStepConfig::new(
            "GetSubscriberCount",
            StepAnnotations::new(
                "subscription-count",
                "Subscription count",
                "Read the subscription count.",
            ),
            operation,
            ConnectionRef::new("wxpusher", CONNECTION_NAME),
            |input: &GetSubscriberCountInput| input.clone(),
            BTreeMap::from([("counted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_subscriber_count_step(config)?,
            complete,
        })
    }
}

impl Flow for SubscriberCountFlow {
    type StartInput = GetSubscriberCountInput;

    fn flow_type(&self) -> &'static str {
        "RustWxPusherSubscriberCount"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow = SubscriberCountFlow::new(GetSubscriberCountOperation::from_project(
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
    struct SubscriberCountResponse(AtomicUsize);

    impl ProviderHttpTransport for SubscriberCountResponse {
        fn send(
            &self,
            request: &ProviderHttpRequest,
            _: Duration,
        ) -> Result<ProviderHttpResponse, ProviderHttpError> {
            let index = self.0.fetch_add(1, Ordering::SeqCst);
            assert_eq!(
                request.url,
                "https://wxpusher.zjiecode.com/api/fun/wxuser/v2?appToken=AT_demo%2A~%2B%26%2F%3F&page=1&pageSize=1"
            );
            let body = r#"{"code":1000,"success":true,"data":{"total":9223372036854775807,"page":1,"pageSize":1,"records":[{"uid":"discard-me"}]}}"#;
            Ok(ProviderHttpResponse::new(
                if index == 0 { 503 } else { 200 },
                ResponseHeaders::new(vec![]),
                Box::new(std::io::Cursor::new(body.as_bytes())),
            ))
        }
    }

    #[test]
    fn subscription_count_retries_and_completes() -> Result<(), Box<dyn Error>> {
        let provider = Arc::new(SubscriberCountResponse::default());
        let connection = ConnectionRef::new("wxpusher", CONNECTION_NAME);
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            connection,
            SecretString::new("AT_demo*~+&/?"),
        )])));
        let new_flow = || {
            let http =
                ProviderHttpClient::with_transport(provider.clone(), Duration::from_secs(15))?;
            SubscriberCountFlow::new(GetSubscriberCountOperation::with_http_client(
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
                "rust-subscription-count-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(&new_flow()?, &flow_id, GetSubscriberCountInput::default())?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: SubscriberCountResult = result.single_output()?;

            assert_eq!(output.total, i64::MAX);
            assert_eq!(provider.0.load(Ordering::SeqCst), 2);
            Ok(())
        })();
        worker.stop();
        thread.join().expect("Worker thread")?;
        cache.close()?;
        verification
    }
}
