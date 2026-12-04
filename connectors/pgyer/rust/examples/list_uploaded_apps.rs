// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_pgyer::{
    ListUploadedAppsInput, ListUploadedAppsOperation, UploadedAppPage, new_list_uploaded_apps_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "pgyer";

// dex:group group-id:uploaded-app-directory group-label:"uploaded app catalog"
// dex:explanation text:"Complete with the provider's visible uploaded app catalog."
struct ReturnUploadedApps;

impl Step for ReturnUploadedApps {
    type Input = QueryResult<Option<UploadedAppPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UploadedAppDirectoryFlow {
    query: QueryStep<ListUploadedAppsInput, ListUploadedAppsOperation>,
    complete: ReturnUploadedApps,
}

impl UploadedAppDirectoryFlow {
    fn new(operation: ListUploadedAppsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnUploadedApps;
        let config = QueryStepConfig::new(
            "ListUploadedApps",
            StepAnnotations::new(
                "uploaded-app-directory",
                "uploaded app catalog",
                "Read the available uploaded app catalog.",
            ),
            operation,
            ConnectionRef::new("pgyer", CONNECTION_NAME),
            |input: &ListUploadedAppsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_uploaded_apps_step(config)?,
            complete,
        })
    }
}

impl Flow for UploadedAppDirectoryFlow {
    type StartInput = ListUploadedAppsInput;

    fn flow_type(&self) -> &'static str {
        "RustPgyerUploadedAppDirectory"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow = UploadedAppDirectoryFlow::new(ListUploadedAppsOperation::from_project(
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
    struct UploadedAppResponse(AtomicUsize);

    impl ProviderHttpTransport for UploadedAppResponse {
        fn send(
            &self,
            request: &ProviderHttpRequest,
            _: Duration,
        ) -> Result<ProviderHttpResponse, ProviderHttpError> {
            let index = self.0.fetch_add(1, Ordering::SeqCst);
            assert_eq!(request.url, "https://www.pgyer.com/apiv2/app/listMy");
            let body = r#"{"code":0,"message":"","data":[{"appKey":"x1y2z3","buildKey":"a1b2c3d4e5f6","buildName":"Example App","buildType":2,"buildVersion":"1.1","buildCreated":"2025-01-01 10:00:00","buildIdentifier":"com.example.app"}]}"#;
            Ok(ProviderHttpResponse::new(
                if index == 0 { 503 } else { 200 },
                ResponseHeaders::new(vec![]),
                Box::new(std::io::Cursor::new(body.as_bytes())),
            ))
        }
    }

    #[test]
    fn uploaded_app_directory_retries_and_completes() -> Result<(), Box<dyn Error>> {
        let provider = Arc::new(UploadedAppResponse::default());
        let connection = ConnectionRef::new("pgyer", CONNECTION_NAME);
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            connection,
            SecretString::new("secretKey"),
        )])));
        let new_flow = || {
            let http =
                ProviderHttpClient::with_transport(provider.clone(), Duration::from_secs(10))?;
            UploadedAppDirectoryFlow::new(ListUploadedAppsOperation::with_base_url(
                credentials.clone(),
                http,
                1 << 20,
                "https://www.pgyer.com",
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
                "rust-uploaded-app-directory-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(&new_flow()?, &flow_id, ListUploadedAppsInput { page: 2 })?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: UploadedAppPage = result.single_output()?;

            assert_eq!(
                serde_json::to_value(output)?,
                serde_json::json!({"apps": [{"appKey": "x1y2z3", "buildKey": "a1b2c3d4e5f6", "buildType": 2, "createdAt": "2025-01-01 10:00:00", "name": "Example App", "version": "1.1"}]})
            );
            assert_eq!(provider.0.load(Ordering::SeqCst), 2);
            Ok(())
        })();
        worker.stop();
        thread.join().expect("Worker thread")?;
        cache.close()?;
        verification
    }
}
