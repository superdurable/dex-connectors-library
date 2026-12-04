// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_easemob::{
    GetUserDetailInput, GetUserDetailOperation, UserDetail, new_get_user_detail_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "easemob";

// dex:group group-id:user-detail group-label:"User detail"
// dex:explanation text:"Complete with the provider's user detail."
struct ReturnUserDetail;

impl Step for ReturnUserDetail {
    type Input = QueryResult<Option<UserDetail>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UserLookupFlow {
    query: QueryStep<GetUserDetailInput, GetUserDetailOperation>,
    complete: ReturnUserDetail,
}

impl UserLookupFlow {
    fn new(operation: GetUserDetailOperation) -> Result<Self, ValidationError> {
        let complete = ReturnUserDetail;
        let config = QueryStepConfig::new(
            "GetUserDetail",
            StepAnnotations::new("user-detail", "User detail", "Read the user detail."),
            operation,
            ConnectionRef::new("easemob", CONNECTION_NAME),
            |input: &GetUserDetailInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_user_detail_step(config)?,
            complete,
        })
    }
}

impl Flow for UserLookupFlow {
    type StartInput = GetUserDetailInput;

    fn flow_type(&self) -> &'static str {
        "RustEasemobUserLookup"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow = UserLookupFlow::new(GetUserDetailOperation::from_project(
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
    use serde_json::json;
    use std::io::Write;
    use std::time::{Duration, SystemTime, UNIX_EPOCH};
    use tiny_http::{Response, Server};

    #[test]
    fn user_detail_retries_and_completes() -> Result<(), Box<dyn Error>> {
        let server = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let configuration = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"easemob","connectionName":"easemob","provider":"easemob","modulePath":"github.com/superdurable/dex-connectors-library/connectors/easemob/go",
            "configuration":{"baseUrl":format!("http://{}",server.server_addr()),"timeout":"14.5s500ms","maxResponseBytes":0},
            "credentials":{"appKey":"demo#chat","clientId":"test-id","clientSecret":"test-secret"}
        }]});
        settings.write_all(&serde_json::to_vec(&configuration)?)?;
        let project = dex_connectors_sdk::projectconfig::load_dex_web_project(settings.path())?;
        let new_flow = || -> Result<_, Box<dyn Error>> {
            Ok(UserLookupFlow::new(GetUserDetailOperation::from_project(
                &project,
                CONNECTION_NAME,
            )?)?)
        };
        let provider = std::thread::spawn(move || {
            for (index, path, status, token) in [
                (0, "token", 200, "first"),
                (1, "users/user1", 401, "first"),
                (2, "token", 200, "second"),
                (3, "users/user1", 503, "second"),
                (4, "users/user1", 200, "second"),
            ] {
                let mut request = server
                    .recv_timeout(Duration::from_secs(30))
                    .expect("local Easemob server")
                    .expect("expected Easemob request");
                assert_eq!(request.url(), format!("/demo/chat/{path}"));
                let body = if index == 0 || index == 2 {
                    assert_eq!(request.method().as_str(), "POST");
                    let payload: serde_json::Value =
                        serde_json::from_reader(request.as_reader()).unwrap();
                    assert_eq!(
                        payload,
                        json!({"client_id":"test-id","client_secret":"test-secret","grant_type":"client_credentials"})
                    );
                    json!({"access_token":token,"expires_in":3600}).to_string()
                } else {
                    assert_eq!(request.method().as_str(), "GET");
                    let auth = request
                        .headers()
                        .iter()
                        .find(|h| h.field.equiv("Authorization"))
                        .unwrap();
                    assert_eq!(auth.value.as_str(), format!("Bearer {token}"));
                    r#"{"count":1,"entities":[{"username":"user1","uuid":"example-uuid","created":9007199254740993,"modified":9223372036854775807,"activated":false,"nickname":"访客"}]}"#.to_string()
                };
                request
                    .respond(Response::from_string(body).with_status_code(status))
                    .expect("local Easemob reply");
            }
        });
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
                "rust-user-detail-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(
                &new_flow()?,
                &flow_id,
                GetUserDetailInput {
                    user_id: "user1".into(),
                },
            )?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: UserDetail = result.single_output()?;

            assert_eq!(output.modified_at_milliseconds, i64::MAX);
            assert_eq!(output.created_at_milliseconds, 9007199254740993);
            assert_eq!(output.nickname, "访客");
            Ok(())
        })();
        worker.stop();
        thread.join().expect("Worker thread")?;
        cache.close()?;
        provider.join().expect("provider request assertions");
        verification
    }
}
