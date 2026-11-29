// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_fit2cloud::{
    ListPostsInput, ListPostsOperation, ListPostsOutput, new_list_posts_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "fit2cloud";

// dex:group group-id:post-directory group-label:"post catalog"
// dex:explanation text:"Complete with the provider's visible post catalog."
struct ReturnPosts;

impl Step for ReturnPosts {
    type Input = QueryResult<Option<ListPostsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct PostDirectoryFlow {
    query: QueryStep<ListPostsInput, ListPostsOperation>,
    complete: ReturnPosts,
}

impl PostDirectoryFlow {
    fn new(operation: ListPostsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnPosts;
        let config = QueryStepConfig::new(
            "ListPosts",
            StepAnnotations::new(
                "post-directory",
                "post catalog",
                "Read the available post catalog.",
            ),
            operation,
            ConnectionRef::new("fit2cloud", CONNECTION_NAME),
            |input: &ListPostsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_posts_step(config)?,
            complete,
        })
    }
}

impl Flow for PostDirectoryFlow {
    type StartInput = ListPostsInput;

    fn flow_type(&self) -> &'static str {
        "RustHaloPostDirectory"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow =
        PostDirectoryFlow::new(ListPostsOperation::from_project(&project, CONNECTION_NAME)?)?;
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
    struct PostSummaryResponse(AtomicUsize);

    impl ProviderHttpTransport for PostSummaryResponse {
        fn send(
            &self,
            request: &ProviderHttpRequest,
            _: Duration,
        ) -> Result<ProviderHttpResponse, ProviderHttpError> {
            let index = self.0.fetch_add(1, Ordering::SeqCst);
            assert_eq!(
                request.url,
                "https://halo.example.com/apis/content.halo.run/v1alpha1/posts?page=2&size=10"
            );
            let body = r#"{"items":[{"metadata":{"name":"example-post"},"spec":{"title":"Example Post","slug":"example-post","publish":true,"visible":"PUBLIC","owner":"private"}}],"hasNext":true,"page":2,"size":10,"total":11}"#;
            Ok(ProviderHttpResponse::new(
                if index == 0 { 503 } else { 200 },
                ResponseHeaders::new(vec![]),
                Box::new(std::io::Cursor::new(body.as_bytes())),
            ))
        }
    }

    #[test]
    fn post_directory_retries_and_completes() -> Result<(), Box<dyn Error>> {
        let provider = Arc::new(PostSummaryResponse::default());
        let connection = ConnectionRef::new("fit2cloud", CONNECTION_NAME);
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            connection,
            SecretString::new("pat_private-test-key"),
        )])));
        let new_flow = || {
            let http =
                ProviderHttpClient::with_transport(provider.clone(), Duration::from_secs(10))?;
            PostDirectoryFlow::new(ListPostsOperation::with_base_url(
                credentials.clone(),
                http,
                1 << 20,
                "https://halo.example.com",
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
                "rust-post-directory-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(
                &new_flow()?,
                &flow_id,
                ListPostsInput {
                    page: 2,
                    page_size: 10,
                },
            )?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: ListPostsOutput = result.single_output()?;

            assert_eq!(
                serde_json::to_value(output)?,
                serde_json::json!({"nextPage": 3, "posts": [{"name": "example-post", "published": true, "slug": "example-post", "title": "Example Post", "visibility": "PUBLIC"}]})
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
