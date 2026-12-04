// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_onebound::{
    ProductSearchPage, SearchProductsInput, SearchProductsOperation, new_search_products_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "onebound";

// dex:group group-id:product-directory group-label:"product catalog"
// dex:explanation text:"Complete with the provider's visible product catalog."
struct ReturnProducts;

impl Step for ReturnProducts {
    type Input = QueryResult<Option<ProductSearchPage>>;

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
            ConnectionRef::new("onebound", CONNECTION_NAME),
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
        "RustOneboundProductDirectory"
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
    struct ProductSearchItemResponse(AtomicUsize);

    impl ProviderHttpTransport for ProductSearchItemResponse {
        fn send(
            &self,
            request: &ProviderHttpRequest,
            _: Duration,
        ) -> Result<ProviderHttpResponse, ProviderHttpError> {
            let index = self.0.fetch_add(1, Ordering::SeqCst);
            assert_eq!(
                request.url,
                "https://api-gw.onebound.cn/1688/item_search/?dateline=2026-01-01+08%3A00%3A00&key=testKey&page=2&page_size=40&q=gloves&sign=a19de45eb020c5cf5d62f823883e17ca"
            );
            let body = r#"{"error_code":"0000","items":{"page":"2","total_results":43,"item":[{"num_iid":"123456789","title":"Work gloves","price":"12.00","detail_url":"https://detail.1688.com/offer/123456789.html"}]}}"#;
            let body = if index == 2 {
                body.replace("Work gloves", "testSecret").into_bytes()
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
        let provider = Arc::new(ProductSearchItemResponse::default());
        let connection = ConnectionRef::new("onebound", CONNECTION_NAME);
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            connection,
            dex_connector_onebound::Credentials {
                api_key: SecretString::new("testKey"),
                api_secret: SecretString::new("testSecret"),
            },
        )])));
        let new_flow = || {
            let http =
                ProviderHttpClient::with_transport(provider.clone(), Duration::from_secs(10))?;
            ProductDirectoryFlow::new(SearchProductsOperation::with_signing_clock(
                credentials.clone(),
                http,
                1 << 20,
                "https://api-gw.onebound.cn",
                Arc::new(|| SystemTime::UNIX_EPOCH + Duration::from_secs(1767225600)),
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
                    keyword: "gloves".into(),
                    page_number: 2,
                },
            )?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: ProductSearchPage = result.single_output()?;

            assert_eq!(
                serde_json::to_value(output)?,
                serde_json::json!({"pageNumber": 2, "products": [{"detailURL": "https://detail.1688.com/offer/123456789.html", "price": "12.00", "productID": "123456789", "title": "Work gloves"}], "total": 43})
            );
            assert_eq!(provider.0.load(Ordering::SeqCst), 2);
            let rejected_id = format!("{flow_id}-echo");
            client.start_flow(
                &new_flow()?,
                &rejected_id,
                SearchProductsInput {
                    keyword: "gloves".into(),
                    page_number: 2,
                },
            )?;
            let rejected =
                client.wait_for_flow_with_timeout(&rejected_id, Duration::from_secs(30))?;
            assert_eq!(rejected.status(), FlowStatus::Failed);
            assert!(
                !rejected
                    .error_message()
                    .unwrap_or_default()
                    .contains("testSecret")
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
