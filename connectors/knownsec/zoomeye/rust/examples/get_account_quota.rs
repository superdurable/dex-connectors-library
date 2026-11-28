// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_knownsec_zoomeye::{
    GetAccountQuotaInput, GetAccountQuotaOperation, GetAccountQuotaOutput,
    new_get_account_quota_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "zoomeye";

// dex:group group-id:account-quota group-label:"Account quota"
// dex:explanation text:"Complete with the provider's account quota."
struct ReturnQuota;

impl Step for ReturnQuota {
    type Input = QueryResult<Option<GetAccountQuotaOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct AccountQuotaFlow {
    query: QueryStep<GetAccountQuotaInput, GetAccountQuotaOperation>,
    complete: ReturnQuota,
}

impl AccountQuotaFlow {
    fn new(operation: GetAccountQuotaOperation) -> Result<Self, ValidationError> {
        let complete = ReturnQuota;
        let config = QueryStepConfig::new(
            "GetAccountQuota",
            StepAnnotations::new("account-quota", "Account quota", "Read the account quota."),
            operation,
            ConnectionRef::new("zoomeye", CONNECTION_NAME),
            |input: &GetAccountQuotaInput| input.clone(),
            BTreeMap::from([("fetched".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_account_quota_step(config)?,
            complete,
        })
    }
}

impl Flow for AccountQuotaFlow {
    type StartInput = GetAccountQuotaInput;

    fn flow_type(&self) -> &'static str {
        "RustZoomEyeAccountQuota"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow = AccountQuotaFlow::new(GetAccountQuotaOperation::from_project(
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
    use dex_connector_knownsec_zoomeye::Config;
    use dex_connectors_sdk::dex_sdk::{Client, ClientOptions, FlowStatus};
    use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
    use std::collections::HashMap;
    use std::time::{Duration, SystemTime, UNIX_EPOCH};
    use tiny_http::{Response, Server, StatusCode};

    #[test]
    fn account_quota_retries_and_completes() -> Result<(), Box<dyn Error>> {
        let server = Server::http("127.0.0.1:0").map_err(|error| error.to_string())?;
        let origin = format!("http://{}", server.server_addr());
        let provider = std::thread::spawn(move || {
            for status in [503, 200] {
                let mut request = server
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("quota request");
                assert_eq!(request.method(), &tiny_http::Method::Post);
                assert_eq!(request.url(), "/v2/userinfo");
                assert!(
                    request
                        .headers()
                        .iter()
                        .any(|header| header.field.equiv("Api-Key")
                            && header.value.as_str() == "sample-test-key")
                );
                let mut body = String::new();
                request.as_reader().read_to_string(&mut body).unwrap();
                assert!(body.is_empty());
                let quota = r#"{"code":60000,"data":{"email":"discard@example.invalid","subscription":{"plan":"Premium","points":"00001","zoomeye_points":"999999999999999999999999999999"}}}"#;
                request
                    .respond(Response::from_string(quota).with_status_code(StatusCode(status)))
                    .unwrap();
            }
        });
        let connection = ConnectionRef::new("zoomeye", CONNECTION_NAME);
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            connection,
            SecretString::new("sample-test-key"),
        )])));
        let new_flow = || {
            AccountQuotaFlow::new(GetAccountQuotaOperation::new(
                Config {
                    base_url: origin.clone(),
                    ..Config::default()
                },
                credentials.clone(),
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
                "rust-account-quota-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(&new_flow()?, &flow_id, GetAccountQuotaInput::default())?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: GetAccountQuotaOutput = result.single_output()?;

            assert_eq!(output.plan, "Premium");
            assert_eq!(output.general_points, "00001");
            assert_eq!(output.zoomeye_points, "999999999999999999999999999999");
            provider.join().expect("quota provider requests");
            Ok(())
        })();
        worker.stop();
        thread.join().expect("Worker thread")?;
        cache.close()?;
        verification
    }
}
