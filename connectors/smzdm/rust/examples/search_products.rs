// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_smzdm::{
    ProductPage, SearchProductsInput, SearchProductsOperation, new_search_products_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "smzdm";

// dex:group group-id:product-directory group-label:"product catalog"
// dex:explanation text:"Complete with the provider's visible product catalog."
struct ReturnProducts;

impl Step for ReturnProducts {
    type Input = QueryResult<Option<ProductPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ProductDirectoryFlow {
    query: QueryStep<SearchProductsInput, SearchProductsOperation>,
    complete: ReturnProducts,
}

impl ProductDirectoryFlow {
    fn new(operation: SearchProductsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnProducts;
        let config = QueryStepConfig::new(
            "SearchProducts",
            StepAnnotations::new(
                "product-directory",
                "product catalog",
                "Read the available product catalog.",
            ),
            operation,
            ConnectionRef::new("smzdm", CONNECTION_NAME),
            |input: &SearchProductsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_search_products_step(config)?,
            complete,
        })
    }
}

impl Flow for ProductDirectoryFlow {
    type StartInput = SearchProductsInput;

    fn flow_type(&self) -> &'static str {
        "RustSMZDMProductDirectory"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow = ProductDirectoryFlow::new(SearchProductsOperation::from_project(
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
    struct ProductResponse(AtomicUsize);

    impl ProviderHttpTransport for ProductResponse {
        fn send(
            &self,
            request: &ProviderHttpRequest,
            _: Duration,
        ) -> Result<ProviderHttpResponse, ProviderHttpError> {
            let index = self.0.fetch_add(1, Ordering::SeqCst);
            assert_eq!(
                request.url,
                "https://openapi.smzdm.com/v1/searchapi/search/list?app_key=123456789&c=new_wiki&offset=0&request_from=dex&s=Laptop&sign=D504C1B72188E346CE127B775D8D624E&size=20&timestamp=1731510000"
            );
            let body = r#"{"status":true,"data":{"total_num":1,"offset":0,"page_size":20,"rows":[{"title":"Example Laptop","pro_price":99.9}]}}"#;
            let body = if index == 2 {
                body.replace("Example Laptop", "88888888").into_bytes()
            } else {
                body.as_bytes().to_vec()
            };
            Ok(ProviderHttpResponse::new(
                if index == 0 { 503 } else { 200 },
                ResponseHeaders::new(vec![]),
                Box::new(std::io::Cursor::new(body)),
            ))
        }
    }

    #[test]
    fn product_directory_retries_and_completes() -> Result<(), Box<dyn Error>> {
        let provider = Arc::new(ProductResponse::default());
        let connection = ConnectionRef::new("smzdm", CONNECTION_NAME);
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            connection,
            dex_connector_smzdm::Credentials {
                app_key: SecretString::new("123456789"),
                app_secret: SecretString::new("88888888"),
            },
        )])));
        let new_flow = || {
            let http =
                ProviderHttpClient::with_transport(provider.clone(), Duration::from_secs(10))?;
            ProductDirectoryFlow::new(SearchProductsOperation::with_signing_clock(
                credentials.clone(),
                http,
                1 << 20,
                "https://openapi.smzdm.com",
                "dex",
                Arc::new(|| SystemTime::UNIX_EPOCH + Duration::from_secs(1731510000)),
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
                "rust-product-directory-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(
                &new_flow()?,
                &flow_id,
                SearchProductsInput {
                    keyword: "Laptop".into(),
                },
            )?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: ProductPage = result.single_output()?;

            assert_eq!(
                serde_json::to_value(output)?,
                serde_json::json!({"products": [{"priceYuan": 99.9, "title": "Example Laptop"}], "total": 1})
            );
            assert_eq!(provider.0.load(Ordering::SeqCst), 2);
            let rejected_id = format!("{flow_id}-echo");
            client.start_flow(
                &new_flow()?,
                &rejected_id,
                SearchProductsInput {
                    keyword: "Laptop".into(),
                },
            )?;
            let rejected =
                client.wait_for_flow_with_timeout(&rejected_id, Duration::from_secs(30))?;
            assert_eq!(rejected.status(), FlowStatus::Failed);
            assert!(
                !rejected
                    .error_message()
                    .unwrap_or_default()
                    .contains("88888888")
            );
            assert_eq!(provider.0.load(Ordering::SeqCst), 3);
            Ok(())
        })();
        worker.stop();
        thread.join().expect("Worker thread")?;
        cache.close()?;
        verification
    }
}
