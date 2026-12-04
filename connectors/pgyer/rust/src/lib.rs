// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the Pgyer uploaded app catalog from a Dex Query Step.

#[rustfmt::skip]
mod generated_definitions;
mod provider_fields;
use provider_fields::BalanceFields as WireFields;

use std::sync::Arc;
use std::time::{Duration, SystemTime};

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{
    AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, parse_retry_after,
    read_bounded_body,
};
use sdk::{
    Call, CredentialProvider, Failure, FailureKind, Query, QueryAttempt, QueryDefinition,
    QueryStep, QueryStepConfig, Receipt, SecretString, ValidationError,
};
use serde::{Deserialize, Serialize};

/// Select one uploaded app page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListUploadedAppsInput {
    /// page is a positive page number; zero asks Pgyer for its first page.
    pub page: i64,
}
/// One page of uploaded app metadata.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UploadedAppPage {
    /// apps contains at most 100 items from one Pgyer response.
    pub apps: Vec<UploadedApp>,
}
/// Metadata for one uploaded app.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UploadedApp {
    /// appKey identifies the app across versions.
    pub app_key: String,
    /// buildKey identifies this specific uploaded build.
    pub build_key: String,
    /// name is the app's display name.
    pub name: String,
    /// buildType is 1 for iOS or 2 for Android.
    pub build_type: i64,
    /// version is the app's version string.
    pub version: String,
    /// createdAt is Pgyer's upload-time string.
    pub created_at: String,
}
/// Settings for a single provider request.
pub struct Config {
    /// Provider base URL. Blank uses the manifest default.
    pub base_url: String,
    /// Timeout per attempt. Uses the manifest default.
    pub timeout: Duration,
    /// Maximum response size in bytes. Uses the manifest default.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://www.pgyer.com".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1048576,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
pub type Credentials = SecretString;
/// Bound uploaded app query. Construct once and share the HTTP client across calls.
pub struct ListUploadedAppsOperation {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    endpoint: String,
    max_response_bytes: usize,
}

impl ListUploadedAppsOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("pgyer", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Pgyer connection is missing")?;
        if entry.provider != "pgyer" {
            return Err("Pgyer project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid Pgyer API URL setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Pgyer timeout setting")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Pgyer response size setting")?
                }
                _ => return Err("unknown Pgyer setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid Pgyer credential fields".into());
                }
                fields
                    .get("api_key")
                    .and_then(serde_json::Value::as_str)
                    .filter(|value| !value.is_empty())
                    .map(Credentials::new)
                    .ok_or_else(|| "Missing Pgyer API token".into())
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(provider))?)
    }

    /// Construct a bounded, redirect-safe transport without contacting the provider.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let mut config = config;
        if config.base_url.is_empty() {
            config.base_url = "https://www.pgyer.com".into();
        }
        let defaults = Config::default();
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout;
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        let policy = if config
            .base_url
            .get(..7)
            .is_some_and(|scheme| scheme.eq_ignore_ascii_case("http://"))
        {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_base_url(
            credentials,
            http,
            config.max_response_bytes,
            &config.base_url,
        )
    }

    /// Bind the deployment origin, a caller-supplied transport and a positive byte limit.
    pub fn with_base_url(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
    ) -> Result<Self, ValidationError> {
        let origin = sdk::providerhttp::validate_base_url(base_url)?;
        let endpoint = origin;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Pgyer response size limit must be positive",
            ));
        }
        Ok(Self {
            credentials,
            endpoint,
            http,
            max_response_bytes,
        })
    }
}

impl Query for ListUploadedAppsOperation {
    type Input = ListUploadedAppsInput;
    type Output = UploadedAppPage;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListUploadedApps::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !(0..=10000).contains(&input.page) {
            return rejected("defect", FailureKind::Validation, "Invalid Pgyer page");
        }
        let token = match self.credentials.resolve(call) {
            Ok(token) if valid_key(token.reveal()) => token,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Pgyer API token",
                );
            }
        };
        let mut form = std::collections::BTreeMap::from([(
            "_api_key".to_owned(),
            vec![token.reveal().to_owned()],
        )]);
        if input.page != 0 {
            form.insert("page".into(), vec![input.page.to_string()]);
        }
        let request =
            ProviderHttpRequest::new("POST", format!("{}/apiv2/app/listMy", self.endpoint))
                .header("Accept", "application/json")
                .header("Content-Type", "application/x-www-form-urlencoded")
                .body(sdk::providerhttp::encode_query_values(&form));
        self.read_response(&request)
    }
}
impl ListUploadedAppsOperation {
    fn read_response(&self, request: &ProviderHttpRequest) -> QueryAttempt<UploadedAppPage> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Availability, "Pgyer request failed", 0.0),
        };
        let status = response.status();

        let delay = parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        if matches!(status, 408 | 429 | 500..) {
            return retry(
                if status == 429 {
                    FailureKind::RateLimit
                } else {
                    FailureKind::Availability
                },
                "Pgyer temporarily unavailable",
                delay,
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Pgyer response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(FailureKind::Availability, "Pgyer response interrupted", 0.0);
            }
        };
        if status != 200 {
            return rejected(
                "providerRejected",
                match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    400 | 404 => FailureKind::Validation,
                    _ => FailureKind::ProviderRejection,
                },
                "Pgyer rejected the request",
            );
        }
        decode_page(&body, delay).unwrap_or_else(invalid)
    }
}
/// Bind the uploaded app operation to its branch targets and validate the Step configuration.
pub fn new_list_uploaded_apps_step<Input>(
    config: QueryStepConfig<Input, ListUploadedAppsOperation>,
) -> Result<QueryStep<Input, ListUploadedAppsOperation>, ValidationError> {
    if config.connection.provider != r"pgyer" {
        return Err(ValidationError::new("Pgyer connection provider is invalid"));
    }
    QueryStep::new(config)
}

fn valid_key(key: &str) -> bool {
    !key.is_empty() && key.len() <= 512 && key.bytes().all(|c| c.is_ascii_graphic())
}
fn invalid() -> QueryAttempt<UploadedAppPage> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid Pgyer response",
    )
}
#[derive(Deserialize)]
#[serde(try_from = "WireFields")]
struct ProviderBuild {
    app_key: Option<String>,
    build_key: Option<String>,
    name: Option<String>,
    build_type: Option<i64>,
    version: Option<String>,
    created_at: Option<String>,
}
impl TryFrom<WireFields> for ProviderBuild {
    type Error = serde_json::Error;
    fn try_from(fields: WireFields) -> Result<Self, Self::Error> {
        Ok(Self {
            app_key: fields.optional("appkey")?,
            build_key: fields.optional("buildkey")?,
            name: fields.optional("buildname")?,
            build_type: fields.optional("buildtype")?,
            version: fields.optional("buildversion")?,
            created_at: fields.optional("buildcreated")?,
        })
    }
}

fn decode_page(body: &[u8], delay: f64) -> Option<QueryAttempt<UploadedAppPage>> {
    let fields: WireFields = serde_json::from_slice(body).ok()?;
    let code = fields.optional::<i64>("code").ok()??;
    let builds = fields.optional::<Vec<Option<ProviderBuild>>>("data").ok()?;
    if code != 0 {
        if code == 1098 {
            return Some(retry(
                FailureKind::RateLimit,
                "Pgyer hourly API limit reached",
                delay,
            ));
        }
        if matches!(code, 1003 | 1188) {
            return Some(retry(
                FailureKind::Availability,
                "Pgyer temporarily unavailable",
                delay,
            ));
        }
        let kind = match code {
            1001 | 1002 | 1055 => FailureKind::Authentication,
            1122 | 1124 => FailureKind::Authorization,
            _ => FailureKind::ProviderRejection,
        };
        return Some(rejected(
            "providerRejected",
            kind,
            "Pgyer rejected the request",
        ));
    }
    let builds = builds?;
    if builds.len() > 100 {
        return None;
    }
    let mut apps = Vec::with_capacity(builds.len());
    for build in builds {
        let build = build?;
        let app_key = build.app_key?;
        let build_key = build.build_key?;
        let name = build.name?;
        let build_type = build.build_type?;
        if app_key.is_empty()
            || build_key.is_empty()
            || name.is_empty()
            || !matches!(build_type, 1 | 2)
        {
            return None;
        }
        apps.push(UploadedApp {
            app_key,
            build_key,
            name,
            build_type,
            version: build.version.unwrap_or_default(),
            created_at: build.created_at.unwrap_or_default(),
        });
    }
    Some(QueryAttempt::branch(
        "listed",
        UploadedAppPage { apps },
        Receipt::default(),
        None,
    ))
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<UploadedAppPage> {
    QueryAttempt::branch(
        branch,
        UploadedAppPage::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"pgyer", "listUploadedApps", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<UploadedAppPage> {
    QueryAttempt::retry(
        Failure::new(kind, r"pgyer", "listUploadedApps", message),
        delay,
    )
}
