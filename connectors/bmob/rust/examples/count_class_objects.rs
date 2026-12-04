// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_bmob::{
    CountClassObjectsInput, CountClassObjectsOperation, CountClassObjectsOutput,
    new_count_class_objects_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "bmob";

// dex:group group-id:class-count group-label:"Class count"
// dex:explanation text:"Complete with the provider's class count."
struct ReturnCount;

impl Step for ReturnCount {
    type Input = QueryResult<Option<CountClassObjectsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ClassCountFlow {
    query: QueryStep<CountClassObjectsInput, CountClassObjectsOperation>,
    complete: ReturnCount,
}

impl ClassCountFlow {
    fn new(operation: CountClassObjectsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnCount;
        let config = QueryStepConfig::new(
            "CountClassObjects",
            StepAnnotations::new("class-count", "Class count", "Read the class count."),
            operation,
            ConnectionRef::new("bmob", CONNECTION_NAME),
            |input: &CountClassObjectsInput| input.clone(),
            BTreeMap::from([("counted".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_count_class_objects_step(config)?,
            complete,
        })
    }
}

impl Flow for ClassCountFlow {
    type StartInput = CountClassObjectsInput;

    fn flow_type(&self) -> &'static str {
        "RustBmobClassCount"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow = ClassCountFlow::new(CountClassObjectsOperation::from_project(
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
    struct ClassCountResponse(AtomicUsize);

    impl ProviderHttpTransport for ClassCountResponse {
        fn send(
            &self,
            request: &ProviderHttpRequest,
            _: Duration,
        ) -> Result<ProviderHttpResponse, ProviderHttpError> {
            let index = self.0.fetch_add(1, Ordering::SeqCst);
            assert_eq!(
                request.url,
                "https://bmob.example/1/classes/GameScore?count=1&limit=0"
            );
            let body = r#"{"count":9223372036854775807,"results":[],"ignored":"private"}"#;
            Ok(ProviderHttpResponse::new(
                if index == 0 { 503 } else { 200 },
                ResponseHeaders::new(vec![]),
                Box::new(std::io::Cursor::new(body.as_bytes())),
            ))
        }
    }

    #[test]
    fn class_count_retries_and_completes() -> Result<(), Box<dyn Error>> {
        let provider = Arc::new(ClassCountResponse::default());
        let connection = ConnectionRef::new("bmob", CONNECTION_NAME);
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            connection,
            dex_connector_bmob::Credentials {
                application_id: SecretString::new("test-bmob-app"),
                rest_api_key: SecretString::new("test-bmob-rest-key"),
            },
        )])));
        let new_flow = || {
            let http =
                ProviderHttpClient::with_transport(provider.clone(), Duration::from_secs(15))?;
            ClassCountFlow::new(CountClassObjectsOperation::with_base_url(
                credentials.clone(),
                http,
                1 << 20,
                "https://bmob.example",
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
                "rust-class-count-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(
                &new_flow()?,
                &flow_id,
                CountClassObjectsInput {
                    class_name: "GameScore".to_owned(),
                },
            )?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: CountClassObjectsOutput = result.single_output()?;

            assert_eq!(output.count, i64::MAX);
            assert_eq!(provider.0.load(Ordering::SeqCst), 2);
            Ok(())
        })();
        worker.stop();
        thread.join().expect("Worker thread")?;
        cache.close()?;
        verification
    }
}
