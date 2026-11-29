// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_bilibili::{
    AuthorizedUser, GetAuthorizedUserInput, GetAuthorizedUserOperation,
    new_get_authorized_user_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "bilibili";

// dex:group group-id:account-identity group-label:"Authorized user"
// dex:explanation text:"Complete with the provider's authorized user."
struct ReturnUser;

impl Step for ReturnUser {
    type Input = QueryResult<Option<AuthorizedUser>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct AccountIdentityFlow {
    query: QueryStep<GetAuthorizedUserInput, GetAuthorizedUserOperation>,
    complete: ReturnUser,
}

impl AccountIdentityFlow {
    fn new(operation: GetAuthorizedUserOperation) -> Result<Self, ValidationError> {
        let complete = ReturnUser;
        let config = QueryStepConfig::new(
            "GetAuthorizedUser",
            StepAnnotations::new(
                "account-identity",
                "Authorized user",
                "Read the authorized user.",
            ),
            operation,
            ConnectionRef::new("bilibili", CONNECTION_NAME),
            |input: &GetAuthorizedUserInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_authorized_user_step(config)?,
            complete,
        })
    }
}

impl Flow for AccountIdentityFlow {
    type StartInput = GetAuthorizedUserInput;

    fn flow_type(&self) -> &'static str {
        "RustBilibiliAccountIdentity"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow = AccountIdentityFlow::new(GetAuthorizedUserOperation::from_project(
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
    fn account_identity_retries_and_completes() -> Result<(), Box<dyn Error>> {
        let server = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let configuration = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"bilibili","connectionName":"bilibili","provider":"bilibili","modulePath":"github.com/superdurable/dex-connectors-library/connectors/bilibili/go",
            "configuration":{"baseUrl":format!("http://{}",server.server_addr()),"timeout":0,"maxResponseBytes":0},
            "credentials":{"clientID": "client123", "appSecret": "secret456", "accessToken": "token789"}
        }]});
        settings.write_all(&serde_json::to_vec(&configuration)?)?;
        let project = dex_connectors_sdk::projectconfig::load_dex_web_project(settings.path())?;
        let new_flow = || -> Result<_, Box<dyn Error>> {
            Ok(AccountIdentityFlow::new(
                GetAuthorizedUserOperation::from_project(&project, CONNECTION_NAME)?,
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
                assert_eq!(request.url(), "/arcopen/fn/user/account/info");
                let header = |name: &'static str| {
                    request
                        .headers()
                        .iter()
                        .find(|field| field.field.equiv(name))
                        .expect("signed request header")
                        .value
                        .as_str()
                };
                assert_eq!(header("Access-Token"), "token789");
                let nonce = header("x-bili-signature-nonce");
                assert_eq!(hex::decode(nonce).unwrap().len(), 16);
                use hmac::{Hmac, Mac};
                let canonical = format!(
                    "x-bili-accesskeyid:client123\nx-bili-content-md5:d41d8cd98f00b204e9800998ecf8427e\nx-bili-signature-method:HMAC-SHA256\nx-bili-signature-nonce:{nonce}\nx-bili-signature-version:2.0\nx-bili-timestamp:{}",
                    header("X-Bili-Timestamp")
                );
                let mut signer = Hmac::<sha2::Sha256>::new_from_slice(b"secret456").unwrap();
                signer.update(canonical.as_bytes());
                signer
                    .verify_slice(&hex::decode(header("Authorization")).unwrap())
                    .expect("valid account request signature");
                assert!(nonces.insert(nonce.to_owned()));
                request
                    .respond(
                        Response::from_string(
                            r#"{"code":0,"data":{"openid":"user-123","name":"小明"}}"#,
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
                "rust-account-identity-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(&new_flow()?, &flow_id, GetAuthorizedUserInput::default())?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: AuthorizedUser = result.single_output()?;

            assert_eq!(output.open_id, "user-123");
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
