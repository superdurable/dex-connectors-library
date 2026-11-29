// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_showapi::{
    AreaCodeMatches, LookupAreaCodesInput, LookupAreaCodesOperation, new_lookup_area_codes_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "showapi";

// dex:group group-id:weather-area-lookup group-label:"Weather areas"
// dex:explanation text:"Complete with the matching weather regions."
struct ReturnMatches;

impl Step for ReturnMatches {
    type Input = QueryResult<Option<AreaCodeMatches>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct WeatherAreaLookupFlow {
    query: QueryStep<LookupAreaCodesInput, LookupAreaCodesOperation>,
    complete: ReturnMatches,
}

impl WeatherAreaLookupFlow {
    fn new(operation: LookupAreaCodesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnMatches;
        let config = QueryStepConfig::new(
            "LookupAreaCodes",
            StepAnnotations::new(
                "weather-area-lookup",
                "Weather areas",
                "Read the available weather area codes.",
            ),
            operation,
            ConnectionRef::new("showapi", CONNECTION_NAME),
            |input: &LookupAreaCodesInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_lookup_area_codes_step(config)?,
            complete,
        })
    }
}

impl Flow for WeatherAreaLookupFlow {
    type StartInput = LookupAreaCodesInput;

    fn flow_type(&self) -> &'static str {
        "RustShowAPIWeatherAreaLookup"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow = WeatherAreaLookupFlow::new(LookupAreaCodesOperation::from_project(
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
    use serde_json::json;
    use std::time::{Duration, SystemTime, UNIX_EPOCH};

    fn example_project(origin: &str) -> Result<LoadedProject, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("showapi-metadata", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("showapi", "showapi"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(json!({"app_key":"test-key"}))?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings =
            serde_json::from_value(json!({"baseUrl":origin, "timeout":0, "maxResponseBytes":0}))?;
        let entry = ConnectionConfiguration::new(
            "showapi",
            "showapi",
            "github.com/superdurable/dex-connectors-library/connectors/showapi/go",
            "showapi",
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
    fn weather_area_lookup_retries_and_completes() -> Result<(), Box<dyn Error>> {
        let server = tiny_http::Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let origin = format!("http://{}/fixture/", server.server_addr());
        let provider = std::thread::spawn(move || {
            for status in [503, 200] {
                let mut request = server
                    .recv_timeout(Duration::from_secs(30))
                    .unwrap()
                    .expect("ShowAPI request");
                assert_eq!(request.method().as_str(), "POST");
                assert_eq!(request.url(), "/fixture/9-3?appKey=test-key");
                let mut form = String::new();
                request.as_reader().read_to_string(&mut form).unwrap();
                assert_eq!(form, "area=%E4%B8%BD%E6%B1%9F");
                let body = r#"{"showapi_res_code":0,"showapi_res_body":{"ret_code":0,"list":[{"prov":"云南","area":"丽江","areaCode":"530700"}]}}"#;
                request
                    .respond(tiny_http::Response::from_string(body).with_status_code(status))
                    .unwrap();
            }
        });
        let project = example_project(&origin)?;
        let new_flow = || -> Result<_, Box<dyn Error>> {
            Ok(WeatherAreaLookupFlow::new(
                LookupAreaCodesOperation::from_project(&project, CONNECTION_NAME)?,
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
                "rust-weather-area-lookup-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(
                &new_flow()?,
                &flow_id,
                LookupAreaCodesInput {
                    area: " 丽江 ".into(),
                },
            )?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: AreaCodeMatches = result.single_output()?;

            assert_eq!(output.matches.len(), 1);
            assert_eq!(output.matches[0].area_code, "530700");
            assert_eq!(output.matches[0].province, "云南");
            provider.join().expect("ShowAPI provider assertions");
            Ok(())
        })();
        worker.stop();
        thread.join().expect("Worker thread")?;
        cache.close()?;
        verification
    }
}
