// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_basecamp::{
    AccountsPage, ListAccountsInput, ListAccountsOperation, new_list_accounts_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "basecamp";

// dex:group group-id:account-directory group-label:"account catalog"
// dex:explanation text:"Complete with the provider's visible account catalog."
struct ReturnAccounts;

impl Step for ReturnAccounts {
    type Input = QueryResult<Option<AccountsPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct AccountDirectoryFlow {
    query: QueryStep<ListAccountsInput, ListAccountsOperation>,
    complete: ReturnAccounts,
}

impl AccountDirectoryFlow {
    fn new(operation: ListAccountsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnAccounts;
        let config = QueryStepConfig::new(
            "ListAccounts",
            StepAnnotations::new(
                "account-directory",
                "account catalog",
                "Read the available account catalog.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &ListAccountsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_accounts_step(config)?,
            complete,
        })
    }
}

impl Flow for AccountDirectoryFlow {
    type StartInput = ListAccountsInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampAccountDirectory"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow = AccountDirectoryFlow::new(ListAccountsOperation::from_project(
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
    use std::io::Write;
    use std::sync::atomic::{AtomicUsize, Ordering};
    use std::time::{Duration, SystemTime, UNIX_EPOCH};

    #[derive(Default)]
    struct AccountResponse {
        grants: AtomicUsize,
        pages: AtomicUsize,
    }

    impl ProviderHttpTransport for AccountResponse {
        fn send(
            &self,
            request: &ProviderHttpRequest,
            _: Duration,
        ) -> Result<ProviderHttpResponse, ProviderHttpError> {
            if request.url == "https://launchpad.37signals.com/authorization/token" {
                assert_eq!(self.grants.fetch_add(1, Ordering::SeqCst), 0);
                let params: std::collections::BTreeMap<_, _> =
                    form_urlencoded::parse(&request.body).collect();
                assert_eq!(params["refresh_token"], "synthetic-refresh-token");
                let body = r#"{"access_token":"test-basecamp-token","refresh_token":"rotated-refresh","token_type":"Bearer","scope":"read","expires_in":3600}"#;
                return Ok(ProviderHttpResponse::new(
                    200,
                    ResponseHeaders::new(vec![]),
                    Box::new(std::io::Cursor::new(body.as_bytes())),
                ));
            }
            let index = self.pages.fetch_add(1, Ordering::SeqCst);
            assert_eq!(
                request.url,
                "https://launchpad.37signals.com/authorization.json"
            );
            assert!(
                request
                    .headers
                    .iter()
                    .any(|(name, value)| name.eq_ignore_ascii_case("Authorization")
                        && value == "Bearer test-basecamp-token")
            );
            let body = r#"{"identity":{"email_address":"discard@example.com"},"accounts":[{"product":"bc3","id":1,"name":"First"},{"product":"bc2","id":2,"name":"Legacy"},{"product":"bc3","id":3,"name":"Second"},{"product":"bc3","id":123,"name":"Example Company"}]}"#;
            Ok(ProviderHttpResponse::new(
                if index == 0 { 503 } else { 200 },
                ResponseHeaders::new(vec![]),
                Box::new(std::io::Cursor::new(body.as_bytes())),
            ))
        }
    }

    #[test]
    fn account_directory_retries_and_completes() -> Result<(), Box<dyn Error>> {
        let provider = Arc::new(AccountResponse::default());
        let directory = tempfile::tempdir()?;
        let path = directory.path().join("connections.json");
        let mut file = tempfile::NamedTempFile::new_in(directory.path())?;
        let document = serde_json::json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{"connectorId":"basecamp","connectionName":CONNECTION_NAME,"modulePath":"example","provider":"basecamp","configuration":{},"credentials":{"oauth_client_id":"synthetic-client-id","oauth_client_secret":"synthetic-client-secret","access_token":"expired-token","refresh_token":"synthetic-refresh-token"}}],"triggerBindings":[]});
        file.write_all(&serde_json::to_vec(&document)?)?;
        file.persist(&path)?;
        let project = dex_connectors_sdk::projectconfig::load_dex_web_project(&path)?;
        let credentials = Arc::new(dex_connector_basecamp::project_credentials(
            &project,
            CONNECTION_NAME,
        )?);
        let new_flow = || {
            let http =
                ProviderHttpClient::with_transport(provider.clone(), Duration::from_secs(10))?;
            AccountDirectoryFlow::new(ListAccountsOperation::with_base_url(
                credentials.clone(),
                http,
                1 << 20,
                "https://launchpad.37signals.com",
            )?)
        };
        let registry = Registry::new().register(new_flow()?)?;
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
                "rust-account-directory-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(
                &new_flow()?,
                &flow_id,
                ListAccountsInput {
                    offset: 2,
                    limit: 3,
                },
            )?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: AccountsPage = result.single_output()?;

            assert_eq!(
                serde_json::to_value(output)?,
                serde_json::json!({"accounts": [{"company": "Example Company", "id": "123"}], "limit": 3, "offset": 2, "total": 3})
            );
            assert_eq!(provider.pages.load(Ordering::SeqCst), 2);
            assert_eq!(provider.grants.load(Ordering::SeqCst), 1);
            let stored: serde_json::Value = serde_json::from_slice(&std::fs::read(&path)?)?;
            assert_eq!(
                stored["connections"][0]["credentials"]["refresh_token"],
                "rotated-refresh"
            );
            assert_eq!(
                stored["connections"][0]["credentials"]["access_token"],
                "test-basecamp-token"
            );
            Ok(())
        })();
        worker.stop();
        thread.join().expect("Worker thread")?;
        cache.close()?;
        verification
    }
}
