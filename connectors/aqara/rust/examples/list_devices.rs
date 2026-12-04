// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_aqara::{
    DevicePage, ListDevicesInput, ListDevicesOperation, new_list_devices_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "aqara";

// dex:group group-id:device-list group-label:"Device list"
// dex:explanation text:"Complete with the provider's device list."
struct ReturnDevices;

impl Step for ReturnDevices {
    type Input = QueryResult<Option<DevicePage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DeviceListFlow {
    query: QueryStep<ListDevicesInput, ListDevicesOperation>,
    complete: ReturnDevices,
}

impl DeviceListFlow {
    fn new(operation: ListDevicesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDevices;
        let config = QueryStepConfig::new(
            "ListDevices",
            StepAnnotations::new("device-list", "Device list", "Read the device list."),
            operation,
            ConnectionRef::new("aqara", CONNECTION_NAME),
            |input: &ListDevicesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_devices_step(config)?,
            complete,
        })
    }
}

impl Flow for DeviceListFlow {
    type StartInput = ListDevicesInput;

    fn flow_type(&self) -> &'static str {
        "RustAqaraDeviceList"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow = DeviceListFlow::new(ListDevicesOperation::from_project(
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
    fn device_list_retries_and_completes() -> Result<(), Box<dyn Error>> {
        let server = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let configuration = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"aqara","connectionName":"aqara","provider":"aqara","modulePath":"github.com/superdurable/dex-connectors-library/connectors/aqara/go",
            "configuration":{"baseUrl":format!("http://{}",server.server_addr()),"timeout":"14.5s500ms","maxResponseBytes":0},
            "credentials":{"app_id":"test-id","key_id":"test-key-id","app_key":"TEST-KEY","access_token":"test-token"}
        }]});
        settings.write_all(&serde_json::to_vec(&configuration)?)?;
        let project = dex_connectors_sdk::projectconfig::load_dex_web_project(settings.path())?;
        let new_flow = || -> Result<_, Box<dyn Error>> {
            Ok(DeviceListFlow::new(ListDevicesOperation::from_project(
                &project,
                CONNECTION_NAME,
            )?)?)
        };
        let provider = std::thread::spawn(move || {
            let mut nonces = std::collections::HashSet::new();
            for status in [503, 200] {
                let request = server
                    .recv_timeout(Duration::from_secs(30))
                    .expect("local HTTP transport")
                    .expect("Dex provider request");
                assert_eq!(request.method().as_str(), "POST");
                assert_eq!(request.url(), "/v3.0/open/api");
                let header = |name: &'static str| {
                    request
                        .headers()
                        .iter()
                        .find(|field| field.field.equiv(name))
                        .expect("signed request header")
                        .value
                        .as_str()
                };
                assert_eq!(header("Appid"), "test-id");
                let nonce = header("Nonce");
                assert_eq!(hex::decode(nonce).unwrap().len(), 16);
                use md5::{Digest, Md5};
                let canonical=format!("Accesstoken=test-token&Appid=test-id&Keyid=test-key-id&Nonce={nonce}&Time={}TEST-KEY",header("Time")).to_ascii_lowercase();
                assert_eq!(
                    header("Sign"),
                    hex::encode(Md5::digest(canonical.as_bytes()))
                );
                assert!(nonces.insert(nonce.to_owned()));
                request
                    .respond(
                        Response::from_string(
                            r#"{"code":0,"result":{"totalCount":9223372036854775807,"data":[{"did":"lumi.1","model":"gateway","state":1,"modelType":9007199254740993}]}}"#,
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
                "rust-device-list-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(
                &new_flow()?,
                &flow_id,
                ListDevicesInput {
                    page_num: 2,
                    page_size: 25,
                },
            )?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: DevicePage = result.single_output()?;

            assert_eq!(output.total_count, i64::MAX);
            assert_eq!(output.devices[0].model_type, 9007199254740993);
            assert!(output.devices[0].online);
            Ok(())
        })();
        worker.stop();
        thread.join().expect("Worker thread")?;
        cache.close()?;
        provider.join().expect("provider request assertions");
        verification
    }
}
