// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_snowflake::Client;
use dex_connectors_sdk::providerhttp::{
    AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
    ProviderHttpResponse, ProviderHttpTransport,
};
use serde_json::{Value, json};
use std::{error::Error, io::Write, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct RecordApi {
    pub scenario: Value,
    settings: tempfile::NamedTempFile,
    origin: String,
    server: thread::JoinHandle<()>,
}

impl RecordApi {
    pub fn start(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|err| err.to_string())?;
        let origin = format!("http://{}", listener.server_addr());
        let mut settings = tempfile::NamedTempFile::new()?;
        let config = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"snowflake","connectionName":"snowflake","provider":"snowflake",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/snowflake/go",
            "configuration":{"accountIdentifier":"myorg-analytics","warehouse":"REPORTING_WH","role":"DEX_REPORTING","database":"ANALYTICS","schema":"BILLING"},
            "credentials":{"auth_method":"programmatic-access-token","programmatic_access_token":"pat-secret-value-0123456789"}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let fixtures: Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let fixture_name = match operation {
            "cancelStatement" => "cancel-accepted",
            "submitStatement" => "submit-accepted",
            "getStatementResult" => "result-completed",
            _ => return Err("unknown Snowflake example operation".into()),
        };
        let scenario = fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|row| row["operation"] == operation && row["name"] == fixture_name)
            .ok_or("missing operation fixture")?
            .clone();
        let expected = scenario["exchanges"][0].clone();
        let server = thread::spawn(move || {
            let mut key = String::new();
            for index in 0..2 {
                let status = if index == 0 {
                    503
                } else if operation == "cancelStatement" {
                    422
                } else {
                    expected["status"].as_u64().unwrap() as u16
                };
                let mut request = listener
                    .recv_timeout(Duration::from_secs(35))
                    .unwrap()
                    .expect("Snowflake API request");
                assert_eq!(request.method().as_str(), expected["method"]);
                for (name, values) in expected["requestHeaders"].as_object().unwrap() {
                    assert!(
                        request.headers().iter().any(|header| header
                            .field
                            .as_str()
                            .as_str()
                            .eq_ignore_ascii_case(name)
                            && header.value.as_str() == values[0].as_str().unwrap()),
                        "missing request header {name}"
                    );
                }
                let (path, query) = request.url().split_once('?').unwrap_or((request.url(), ""));
                assert_eq!(path, expected["path"]);
                if operation == "getStatementResult" {
                    assert!(query.is_empty());
                } else {
                    let mut parameters: std::collections::BTreeMap<_, _> =
                        form_urlencoded::parse(query.as_bytes()).collect();
                    let query = parameters.remove("requestId").expect("request ID");
                    if operation == "submitStatement" {
                        assert_eq!(parameters.remove("async").as_deref(), Some("true"));
                        assert_eq!(parameters.remove("retry").as_deref(), Some("true"));
                    }
                    assert!(parameters.is_empty());
                    if index == 0 {
                        dex_connectors_sdk::CallId::new(query.as_ref())
                            .validate()
                            .unwrap();
                        key = query.into_owned();
                    } else {
                        assert_eq!(query, key);
                    }
                    let actual: Value = serde_json::from_reader(request.as_reader()).unwrap();
                    assert_eq!(actual, expected["requestBody"]);
                }
                let body = if index == 0 {
                    "{}"
                } else if operation == "cancelStatement" {
                    r#"{"code":"000604","sqlState":"57014"}"#
                } else {
                    expected["body"].as_str().unwrap()
                };
                request
                    .respond(Response::from_string(body).with_status_code(StatusCode(status)))
                    .unwrap();
            }
            assert!(listener.try_recv().unwrap().is_none());
        });
        Ok(Self {
            scenario,
            settings,
            origin,
            server,
        })
    }

    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let project =
            dex_connectors_sdk::projectconfig::load_dex_web_project(self.settings.path())?;
        let timeout = Duration::from_secs(20);
        let transport = Arc::new(Loopback {
            origin: self.origin.clone(),
            client: ProviderHttpClient::new(timeout, AddressPolicy::PrivateNetworkHttp)?,
        });
        let client = Client::from_project_with_transport(
            &project,
            "snowflake",
            ProviderHttpClient::with_transport(transport, timeout)?,
        )?;
        Ok(Arc::new(client))
    }

    pub fn verify(self) {
        self.server.join().expect("Snowflake provider assertions");
    }
}

struct Loopback {
    origin: String,
    client: ProviderHttpClient,
}

impl ProviderHttpTransport for Loopback {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        timeout: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let path = request
            .url
            .strip_prefix("https://myorg-analytics.snowflakecomputing.com")
            .expect("Snowflake account endpoint");
        let mut forwarded = request.clone();
        forwarded.url = format!("{}{path}", self.origin);
        self.client.send_traced_within(&forwarded, timeout)
    }
}
