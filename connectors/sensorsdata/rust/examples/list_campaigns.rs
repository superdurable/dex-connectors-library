// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_sensorsdata::{
    ListCampaignsInput, ListCampaignsOperation, ListCampaignsOutput, new_list_campaigns_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "sensorsdata";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Default, Clone, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
struct CampaignPageRequest {
    page_num: i64,
    page_size: i64,
}

// dex:group group-id:campaign-catalog group-label:"Campaign catalog"
// dex:explanation text:"Complete with the provider's visible campaign catalog."
struct ReturnCampaigns;

impl Step for ReturnCampaigns {
    type Input = QueryResult<Option<ListCampaignsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:sensorsdata group-label:"Sensors Data"
// dex:explanation text:"Map the caller's selection to the Sensors Data query."
struct PrepareListCampaigns {
    query: Arc<QueryStep<ListCampaignsInput, ListCampaignsOperation>>,
}
impl Step for PrepareListCampaigns {
    type Input = CampaignPageRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = ListCampaignsInput {
            page_num: request.page_num,
            page_size: request.page_size,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListCampaignsInput, ListCampaignsOperation>,
        >(&self.query, filters))
    }
}

struct CampaignCatalogFlow {
    start: PrepareListCampaigns,
    query: Arc<QueryStep<ListCampaignsInput, ListCampaignsOperation>>,
    complete: ReturnCampaigns,
}

impl CampaignCatalogFlow {
    fn new(operation: ListCampaignsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnCampaigns;
        let config = QueryStepConfig::new(
            "ListCampaigns",
            StepAnnotations::new(
                "campaign-catalog",
                "ListCampaigns",
                "Read the selected campaign page.",
            ),
            operation,
            ConnectionRef::new("sensorsdata", CONNECTION_NAME),
            |input: &ListCampaignsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_campaigns_step(config)?);
        Ok(Self {
            start: PrepareListCampaigns {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for CampaignCatalogFlow {
    type StartInput = CampaignPageRequest;

    fn flow_type(&self) -> &'static str {
        "RustSensorsDataCampaignCatalog"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListCampaignsInput, ListCampaignsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow = CampaignCatalogFlow::new(ListCampaignsOperation::from_project(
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
    struct CampaignResponse(AtomicUsize);

    impl ProviderHttpTransport for CampaignResponse {
        fn send(
            &self,
            request: &ProviderHttpRequest,
            _: Duration,
        ) -> Result<ProviderHttpResponse, ProviderHttpError> {
            let index = self.0.fetch_add(1, Ordering::SeqCst);
            assert_eq!(
                request.url,
                "https://family.demo.sensorsdata.cn/api/v3/analytics/v1/channel/campaigns/list"
            );
            assert_eq!(request.method, "POST");
            assert_eq!(
                serde_json::from_slice::<serde_json::Value>(&request.body).unwrap(),
                serde_json::json!({"page_num":2,"page_size":10})
            );
            let body = r#"{"code":"SUCCESS","data":{"campaign_details":[{"campaign_name":"Demo","branch_num":3}],"total_rows":"25","total_page":3,"page_num":2,"page_size":10}}"#;
            Ok(ProviderHttpResponse::new(
                if index == 0 { 503 } else { 200 },
                ResponseHeaders::new(vec![]),
                Box::new(std::io::Cursor::new(body.as_bytes())),
            ))
        }
    }

    #[test]
    fn campaign_catalog_retries_and_completes() -> Result<(), Box<dyn Error>> {
        let provider = Arc::new(CampaignResponse::default());
        let connection = ConnectionRef::new("sensorsdata", CONNECTION_NAME);
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            connection,
            SecretString::new("kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk"),
        )])));
        let new_flow = || {
            let http =
                ProviderHttpClient::with_transport(provider.clone(), Duration::from_secs(10))?;
            CampaignCatalogFlow::new(ListCampaignsOperation::with_base_url(
                credentials.clone(),
                http,
                1 << 20,
                "https://family.demo.sensorsdata.cn",
                "production",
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
                "rust-campaign-catalog-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(
                &new_flow()?,
                &flow_id,
                CampaignPageRequest {
                    page_num: 2,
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
            let output: ListCampaignsOutput = result.single_output()?;

            assert_eq!(output.campaigns[0].name, "Demo");
            assert_eq!(output.total_rows, 25);
            assert_eq!(provider.0.load(Ordering::SeqCst), 2);
            Ok(())
        })();
        worker.stop();
        thread.join().expect("Worker thread")?;
        cache.close()?;
        verification
    }
}
