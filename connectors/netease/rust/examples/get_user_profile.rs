// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_netease::{
    GetUserProfileInput, GetUserProfileOperation, GetUserProfileOutput, new_get_user_profile_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "netease";

// dex:group group-id:user-profile group-label:"User profile"
// dex:explanation text:"Complete with the provider's user profile."
struct ReturnUser;

impl Step for ReturnUser {
    type Input = QueryResult<Option<GetUserProfileOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UserProfileFlow {
    query: QueryStep<GetUserProfileInput, GetUserProfileOperation>,
    complete: ReturnUser,
}

impl UserProfileFlow {
    fn new(operation: GetUserProfileOperation) -> Result<Self, ValidationError> {
        let complete = ReturnUser;
        let config = QueryStepConfig::new(
            "GetUserProfile",
            StepAnnotations::new("user-profile", "User profile", "Read the user profile."),
            operation,
            ConnectionRef::new("netease", CONNECTION_NAME),
            |input: &GetUserProfileInput| input.clone(),
            BTreeMap::from([("fetched".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_user_profile_step(config)?,
            complete,
        })
    }
}

impl Flow for UserProfileFlow {
    type StartInput = GetUserProfileInput;

    fn flow_type(&self) -> &'static str {
        "RustNetEaseUserProfile"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow = UserProfileFlow::new(GetUserProfileOperation::from_project(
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
    fn user_profile_retries_and_completes() -> Result<(), Box<dyn Error>> {
        let server = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let configuration = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"netease","connectionName":"netease","provider":"netease","modulePath":"github.com/superdurable/dex-connectors-library/connectors/netease/go",
            "configuration":{"baseUrl":format!("http://{}",server.server_addr()),"timeout":0,"maxResponseBytes":0},
            "credentials":{"app_key":"test-app-key","app_secret":"test-app-secret"}
        }]});
        settings.write_all(&serde_json::to_vec(&configuration)?)?;
        let project = dex_connectors_sdk::projectconfig::load_dex_web_project(settings.path())?;
        let new_flow = || -> Result<_, Box<dyn Error>> {
            Ok(UserProfileFlow::new(
                GetUserProfileOperation::from_project(&project, CONNECTION_NAME)?,
            )?)
        };
        let provider = std::thread::spawn(move || {
            let mut nonces = std::collections::HashSet::new();
            for status in [503, 200] {
                let request = server
                    .recv_timeout(Duration::from_secs(30))
                    .expect("local HTTP transport")
                    .expect("Dex provider request");
                assert_eq!(request.method().as_str(), "GET");
                assert_eq!(request.url(), "/im/v2/users/%E6%98%8E%20+%25@");
                let header = |name: &'static str| {
                    request
                        .headers()
                        .iter()
                        .find(|field| field.field.equiv(name))
                        .expect("signed request header")
                        .value
                        .as_str()
                };
                assert_eq!(header("AppKey"), "test-app-key");
                let nonce = header("Nonce");
                assert_eq!(hex::decode(nonce).unwrap().len(), 16);
                use sha1::{Digest, Sha1};
                let canonical = format!("test-app-secret{nonce}{}", header("CurTime"));
                assert_eq!(
                    header("CheckSum"),
                    hex::encode(Sha1::digest(canonical.as_bytes()))
                );
                assert!(nonces.insert(nonce.to_owned()));
                request
                    .respond(
                        Response::from_string(
                            r#"{"code":200,"data":{"account_id":"明 +%@","name":"小明"}}"#,
                        )
                        .with_status_code(status),
                    )
                    .expect("reply to Dex Worker");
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
                "rust-user-profile-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(
                &new_flow()?,
                &flow_id,
                GetUserProfileInput {
                    account_id: "明 +%@".into(),
                },
            )?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: GetUserProfileOutput = result.single_output()?;

            assert_eq!(output.account_id, "明 +%@");
            assert_eq!(output.name, "小明");
            Ok(())
        })();
        worker.stop();
        thread.join().expect("Worker thread")?;
        cache.close()?;
        provider.join().expect("provider request assertions");
        verification
    }
}
