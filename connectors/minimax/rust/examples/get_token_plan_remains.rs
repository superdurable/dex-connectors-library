// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_minimax::{
    GetTokenPlanRemainsInput, GetTokenPlanRemainsOperation, GetTokenPlanRemainsOutput,
    new_get_token_plan_remains_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "minimax";

// dex:group group-id:token-plan group-label:"Token Plan usage"
// dex:explanation text:"Complete with the provider's Token Plan usage."
struct ReturnPlanUsage;

impl Step for ReturnPlanUsage {
    type Input = QueryResult<Option<GetTokenPlanRemainsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct TokenPlanFlow {
    query: QueryStep<GetTokenPlanRemainsInput, GetTokenPlanRemainsOperation>,
    complete: ReturnPlanUsage,
}

impl TokenPlanFlow {
    fn new(operation: GetTokenPlanRemainsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnPlanUsage;
        let config = QueryStepConfig::new(
            "GetTokenPlanRemains",
            StepAnnotations::new(
                "token-plan",
                "Token Plan usage",
                "Read the Token Plan usage.",
            ),
            operation,
            ConnectionRef::new("minimax", CONNECTION_NAME),
            |input: &GetTokenPlanRemainsInput| input.clone(),
            BTreeMap::from([("fetched".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_token_plan_remains_step(config)?,
            complete,
        })
    }
}

impl Flow for TokenPlanFlow {
    type StartInput = GetTokenPlanRemainsInput;

    fn flow_type(&self) -> &'static str {
        "RustMiniMaxTokenPlan"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow = TokenPlanFlow::new(GetTokenPlanRemainsOperation::from_project(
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
    use dex_connector_minimax::Config;
    use dex_connectors_sdk::dex_sdk::{Client, ClientOptions, FlowStatus};
    use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
    use std::collections::HashMap;
    use std::time::{Duration, SystemTime, UNIX_EPOCH};
    use tiny_http::{Response, Server, StatusCode};

    #[test]
    fn token_plan_retries_and_completes() -> Result<(), Box<dyn Error>> {
        let server = Server::http("127.0.0.1:0").map_err(|error| error.to_string())?;
        let origin = format!("http://{}", server.server_addr());
        let provider = std::thread::spawn(move || {
            for status in [503, 200] {
                let mut request = server
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("quota request");
                assert_eq!(request.method(), &tiny_http::Method::Get);
                assert_eq!(request.url(), "/v1/token_plan/remains");
                assert!(
                    request
                        .headers()
                        .iter()
                        .any(|h| h.field.equiv("Authorization")
                            && h.value.as_str() == "Bearer sample-test-key")
                );
                let mut body = String::new();
                request.as_reader().read_to_string(&mut body).unwrap();
                assert!(body.is_empty());
                let quota = r#"{"base_resp":{"status_code":0},"model_remains":[{"model_name":"Text","current_interval_remaining_percent":12.5,"end_time":9223372036854775807,"current_weekly_status":0},{"model_name":"Audio"}]}"#;
                request
                    .respond(Response::from_string(quota).with_status_code(StatusCode(status)))
                    .unwrap();
            }
        });
        let connection = ConnectionRef::new("minimax", CONNECTION_NAME);
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            connection,
            SecretString::new("sample-test-key"),
        )])));
        let new_flow = || {
            TokenPlanFlow::new(GetTokenPlanRemainsOperation::new(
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
                "rust-token-plan-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(&new_flow()?, &flow_id, GetTokenPlanRemainsInput::default())?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: GetTokenPlanRemainsOutput = result.single_output()?;

            assert_eq!(output.model_groups.len(), 2);
            let group = &output.model_groups[0];
            assert_eq!(group.model_name, "Text");
            assert_eq!(group.interval_remaining_percent, Some(12.5));
            assert_eq!(group.interval_reset_at_millis, i64::MAX);
            assert_eq!(group.weekly_status, Some(0));
            assert_eq!(output.model_groups[1].interval_remaining_percent, None);
            provider.join().expect("quota provider requests");
            Ok(())
        })();
        worker.stop();
        thread.join().expect("Worker thread")?;
        cache.close()?;
        verification
    }
}
