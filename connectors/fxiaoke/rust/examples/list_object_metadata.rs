// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_fxiaoke::{
    ListObjectMetadataInput, ListObjectMetadataOperation, ListObjectMetadataOutput,
    new_list_object_metadata_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "fxiaoke";

// dex:group group-id:object-metadata group-label:"Object metadata"
// dex:explanation text:"Complete with the provider's object metadata."
struct ReturnListObjectMetadataOutput;

impl Step for ReturnListObjectMetadataOutput {
    type Input = QueryResult<Option<ListObjectMetadataOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ObjectCatalogFlow {
    query: QueryStep<ListObjectMetadataInput, ListObjectMetadataOperation>,
    complete: ReturnListObjectMetadataOutput,
}

impl ObjectCatalogFlow {
    fn new(operation: ListObjectMetadataOperation) -> Result<Self, ValidationError> {
        let complete = ReturnListObjectMetadataOutput;
        let config = QueryStepConfig::new(
            "ListObjectMetadata",
            StepAnnotations::new(
                "object-metadata",
                "Object metadata",
                "Read the object metadata.",
            ),
            operation,
            ConnectionRef::new("fxiaoke", CONNECTION_NAME),
            |input: &ListObjectMetadataInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_object_metadata_step(config)?,
            complete,
        })
    }
}

impl Flow for ObjectCatalogFlow {
    type StartInput = ListObjectMetadataInput;

    fn flow_type(&self) -> &'static str {
        "RustFXiaokeObjectCatalog"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow = ObjectCatalogFlow::new(ListObjectMetadataOperation::from_project(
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
    use dex_connectors_sdk::providerhttp::*;
    use serde_json::json;
    use std::io::Write;
    use std::time::{Duration, SystemTime, UNIX_EPOCH};
    use tiny_http::{Response, Server};
    struct LocalCatalog {
        origin: String,
        client: ProviderHttpClient,
    }
    impl ProviderHttpTransport for LocalCatalog {
        fn send(
            &self,
            request: &ProviderHttpRequest,
            timeout: Duration,
        ) -> Result<ProviderHttpResponse, ProviderHttpError> {
            let mut local = request.clone();
            local.url = format!(
                "{}{}",
                self.origin,
                request
                    .url
                    .strip_prefix("https://open-intl.sharecrm.com/")
                    .expect("configured FXiaoke host")
            );
            self.client.send_traced_within(&local, timeout)
        }
    }

    #[test]
    fn expired_token_and_unavailable_catalog_retry_through_dex() -> Result<(), Box<dyn Error>> {
        let server = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let configuration = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"fxiaoke","connectionName":"fxiaoke","provider":"fxiaoke","modulePath":"github.com/superdurable/dex-connectors-library/connectors/fxiaoke/go",
            "configuration":{"cloudHost":"open-intl.sharecrm.com","employeeId":"employee-123","timeout":"14.5s500ms","maxResponseBytes":0},
            "credentials":{"app_id":"FSAID_123","app_secret":"test-secret","permanent_code":"permanent-code"}
        }]});
        settings.write_all(&serde_json::to_vec(&configuration)?)?;
        let project = dex_connectors_sdk::projectconfig::load_dex_web_project(settings.path())?;
        let transport = Arc::new(LocalCatalog {
            origin: format!("http://{}/", server.server_addr()),
            client: ProviderHttpClient::new(
                Duration::from_secs(15),
                AddressPolicy::PrivateNetworkHttp,
            )?,
        });
        let new_flow = || -> Result<_, Box<dyn Error>> {
            Ok(ObjectCatalogFlow::new(
                ListObjectMetadataOperation::from_project_with_transport(
                    &project,
                    CONNECTION_NAME,
                    Some(transport.clone()),
                )?,
            )?)
        };
        let provider = std::thread::spawn(move || {
            let mut trace_ids = std::collections::HashSet::new();
            for (index, path, status, token) in [
                (0, "/oauth2.0/token", 200, "first"),
                (1, "/cgi/crm/v2/object/list", 200, "first"),
                (2, "/oauth2.0/token", 200, "second"),
                (3, "/cgi/crm/v2/object/list", 503, "second"),
                (4, "/cgi/crm/v2/object/list", 200, "second"),
            ] {
                let mut request = server
                    .recv_timeout(Duration::from_secs(30))
                    .unwrap()
                    .expect("expected FXiaoke request");
                let (resource, trace) = request
                    .url()
                    .split_once("?thirdTraceId=")
                    .expect("trace ID");
                assert_eq!(resource, path);
                let trace = uuid::Uuid::parse_str(trace).unwrap();
                assert_eq!(trace.get_version_num(), 4);
                assert!(trace_ids.insert(trace));
                assert_eq!(request.method().as_str(), "POST");
                let payload: serde_json::Value =
                    serde_json::from_reader(request.as_reader()).unwrap();
                let body = if index == 0 || index == 2 {
                    assert_eq!(
                        payload,
                        json!({"appId":"FSAID_123","appSecret":"test-secret","permanentCode":"permanent-code","grantType":"app_secret"})
                    );
                    json!({"errorCode":0,"accessToken":token,"expiresIn":7200,"ea":"enterprise"})
                        .to_string()
                } else {
                    assert_eq!(payload, json!({}));
                    for (name, want) in [
                        ("Authorization", format!("Bearer {token}")),
                        ("X-Fs-Ea", "enterprise".into()),
                        ("X-Fs-Userid", "employee-123".into()),
                    ] {
                        assert_eq!(
                            request
                                .headers()
                                .iter()
                                .find(|h| h.field.equiv(name))
                                .unwrap()
                                .value
                                .as_str(),
                            want
                        );
                    }
                    if index==1{json!({"errorCode":20016})}else{json!({"data":{"objects":[{"describeApiName":"AccountObj","describeDisplayName":"客户","isActive":false}]}})}.to_string()
                };
                request
                    .respond(Response::from_string(body).with_status_code(status))
                    .expect("local FXiaoke reply");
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
                "rust-object-metadata-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(&new_flow()?, &flow_id, ListObjectMetadataInput {})?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: ListObjectMetadataOutput = result.single_output()?;

            assert_eq!(output.objects.len(), 1);
            let object = &output.objects[0];
            assert_eq!(object.api_name, "AccountObj");
            assert_eq!(object.display_name, "客户");
            assert!(!object.active);
            Ok(())
        })();
        worker.stop();
        thread.join().expect("Worker thread")?;
        cache.close()?;
        provider.join().expect("provider request assertions");
        verification
    }
}
