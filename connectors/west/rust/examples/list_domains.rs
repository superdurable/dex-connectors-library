// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_west::{
    ListDomainsInput, ListDomainsOperation, ListDomainsOutput, new_list_domains_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "west";

// dex:group group-id:domain-catalog group-label:"Domain catalog"
// dex:explanation text:"Complete with the provider's visible domain catalog."
struct ReturnDomains;

impl Step for ReturnDomains {
    type Input = QueryResult<Option<ListDomainsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DomainCatalogFlow {
    query: QueryStep<ListDomainsInput, ListDomainsOperation>,
    complete: ReturnDomains,
}

impl DomainCatalogFlow {
    fn new(operation: ListDomainsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDomains;
        let config = QueryStepConfig::new(
            "ListDomains",
            StepAnnotations::new(
                "domain-catalog",
                "Domain catalog",
                "Read the available domain catalog.",
            ),
            operation,
            ConnectionRef::new("west", CONNECTION_NAME),
            |input: &ListDomainsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_domains_step(config)?,
            complete,
        })
    }
}

impl Flow for DomainCatalogFlow {
    type StartInput = ListDomainsInput;

    fn flow_type(&self) -> &'static str {
        "RustWestDomainCatalog"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow = DomainCatalogFlow::new(ListDomainsOperation::from_project(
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
    use dex_connectors_sdk::projectconfig::*;
    use md5::{Digest, Md5};
    use serde_json::json;
    use std::time::{Duration, SystemTime, UNIX_EPOCH};

    fn example_project(origin: &str) -> Result<LoadedProject, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("west-metadata", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("west", "west"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"username":"zhangsan","api_password":"fixture-password"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings =
            serde_json::from_value(json!({"baseUrl":origin, "timeout":0, "maxResponseBytes":0}))?;
        let entry = ConnectionConfiguration::new(
            "west",
            "west",
            "github.com/superdurable/dex-connectors-library/connectors/west/go",
            "west",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(project)
    }

    #[test]
    fn domain_catalog_retries_and_completes() -> Result<(), Box<dyn Error>> {
        let server = tiny_http::Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let origin = format!("http://{}", server.server_addr());
        let provider = std::thread::spawn(move || {
            for status in [503, 200] {
                let request = server
                    .recv_timeout(Duration::from_secs(30))
                    .unwrap()
                    .expect("provider request");
                assert_eq!(request.method().as_str(), "GET");
                let (path, query) = request.url().split_once('?').unwrap();
                assert_eq!(path, "/api/v2/domain/");
                let fields: BTreeMap<_, _> = form_urlencoded::parse(query.as_bytes())
                    .into_owned()
                    .collect();
                let time = &fields["time"];
                assert!(time.parse::<i64>().is_ok());
                let signature = hex::encode(Md5::digest(format!("zhangsanfixture-password{time}")));
                assert_eq!(
                    query,
                    format!(
                        "act=getdomains&limit=10&page=2&time={time}&token={signature}&username=zhangsan"
                    )
                );
                assert!(
                    request
                        .headers()
                        .iter()
                        .any(|h| h.field.equiv("Accept") && h.value.as_str() == "application/json")
                );
                let body = r#"{"result":200,"data":{"pageno":2,"totalpages":3,"total":25,"items":[{"domain":"例子.cn","expdate":"2030-01-01"}]}}"#;
                let (encoded, _, invalid) = encoding_rs::GBK.encode(body);
                assert!(!invalid);
                request
                    .respond(
                        tiny_http::Response::from_data(encoded.into_owned())
                            .with_status_code(status),
                    )
                    .unwrap();
            }
        });
        let project = example_project(&origin)?;
        let new_flow = || -> Result<_, Box<dyn Error>> {
            Ok(DomainCatalogFlow::new(ListDomainsOperation::from_project(
                &project,
                CONNECTION_NAME,
            )?)?)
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
                "rust-domain-catalog-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(
                &new_flow()?,
                &flow_id,
                ListDomainsInput { page: 2, limit: 10 },
            )?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: ListDomainsOutput = result.single_output()?;

            assert_eq!(output.domains[0].name, "例子.cn");
            assert_eq!(output.total, 25);
            provider.join().expect("West.cn provider assertions");
            Ok(())
        })();
        worker.stop();
        thread.join().expect("Worker thread")?;
        cache.close()?;
        verification
    }
}
