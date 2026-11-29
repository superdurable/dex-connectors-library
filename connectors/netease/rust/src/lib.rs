// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the NetEase user profile from a Dex Query Step.

#[rustfmt::skip]
mod generated_definitions;
mod provider_fields;
use provider_fields::AccountFields as WireFields;

use sha1::{Digest, Sha1};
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

/// Select the Yunxin IM user whose profile should be read.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct GetUserProfileInput {
    /// IM account ID provided at registration.
    #[serde(rename = "accountId", default)]
    pub account_id: String,
}
/// Public identity of the requested Yunxin IM account.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct GetUserProfileOutput {
    /// Registered IM account ID.
    #[serde(rename = "accountId")]
    pub account_id: String,
    /// Public nickname, empty when absent.
    pub name: String,
}
/// Settings for a single provider request.
pub struct Config {
    /// API base URL. Defaults to the public NetEase endpoint.
    pub base_url: String,
    /// Timeout per attempt. Uses the manifest default.
    pub timeout: Duration,
    /// Maximum response size in bytes. Uses the manifest default.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://open.yunxinapi.com".into(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 262144,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
#[derive(Clone)]
pub struct Credentials {
    /// Secret application key sent in the AppKey header.
    pub app_key: SecretString,
    /// Application secret used to sign each request.
    pub app_secret: SecretString,
}
/// Bound user profile query. Construct once and share the HTTP client across calls.
pub struct GetUserProfileOperation {
    base_url: String,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    max_response_bytes: usize,
    nonce: Arc<dyn Fn() -> Option<[u8; 16]> + Send + Sync>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
}

impl GetUserProfileOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("netease", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("NetEase connection is missing")?;
        if entry.provider != "netease" {
            return Err("NetEase project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid NetEase API root")?.into()
                }
                "timeout" | "maxResponseBytes" if value.as_i64() == Some(0) => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n > 0)
                            .ok_or("invalid NetEase timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid NetEase response size setting")?
                }
                _ => return Err("unknown NetEase setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("Invalid NetEase credential fields".into());
                }
                let field = |name: &str| {
                    fields
                        .get(name)
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing NetEase credential")
                };
                Ok(Credentials {
                    app_key: SecretString::new(field("app_key")?),
                    app_secret: SecretString::new(field("app_secret")?),
                })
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
        let policy = if config.base_url.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_http_client(
            &config.base_url,
            credentials,
            http,
            config.max_response_bytes,
        )
    }

    /// Bind a caller-supplied transport and a base URL and a positive byte limit.
    pub fn with_http_client(
        base_url: &str,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
    ) -> Result<Self, ValidationError> {
        Self::with_signing_sources(
            base_url,
            credentials,
            http,
            max_response_bytes,
            Arc::new(|| {
                let mut nonce = [0u8; 16];
                getrandom::fill(&mut nonce).ok()?;
                Some(nonce)
            }),
            Arc::new(SystemTime::now),
        )
    }

    /// Bind signing sources along with the HTTP transport. A missing nonce retries before dispatch.
    pub fn with_signing_sources(
        base_url: &str,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        nonce: Arc<dyn Fn() -> Option<[u8; 16]> + Send + Sync>,
        clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "NetEase response size limit must be positive",
            ));
        }
        let base_url = sdk::providerhttp::validate_base_url(base_url)?;
        Ok(Self {
            base_url,
            nonce,
            clock,
            credentials,
            http,
            max_response_bytes,
        })
    }
}

impl Query for GetUserProfileOperation {
    type Input = GetUserProfileInput;
    type Output = GetUserProfileOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetUserProfile::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let id = &input.account_id;
        if id.is_empty() || id.len() > 128 || id.trim() != id || id.contains(['/', '?', '#']) {
            return rejected("defect", FailureKind::Validation, "account ID is invalid");
        }
        let account = match self.credentials.resolve(call) {
            Ok(account) if valid_credentials(&account) => account,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "NetEase credentials are unavailable or invalid",
                );
            }
        };
        let Some(nonce) = (self.nonce)() else {
            return retry(
                FailureKind::Availability,
                "NetEase signing nonce is unavailable",
                0.0,
            );
        };
        let Ok(timestamp) = (self.clock)().duration_since(SystemTime::UNIX_EPOCH) else {
            return retry(
                FailureKind::Availability,
                "NetEase signing time is unavailable",
                0.0,
            );
        };
        let request = signed_request(&self.base_url, id, &account, &nonce, timestamp.as_secs());
        self.read_response(&request, id)
    }
}
impl GetUserProfileOperation {
    fn read_response(
        &self,
        request: &ProviderHttpRequest,
        account_id: &str,
    ) -> QueryAttempt<GetUserProfileOutput> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Availability, "NetEase request failed", 0.0),
        };
        let status = response.status();

        if matches!(status, 408 | 429 | 500..) {
            let delay = parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            return retry(
                if status == 429 {
                    FailureKind::RateLimit
                } else {
                    FailureKind::Availability
                },
                "NetEase temporarily unavailable",
                delay,
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "NetEase response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "NetEase response interrupted",
                    0.0,
                );
            }
        };
        let delay = parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        decode_profile(&body, status, account_id, delay).unwrap_or_else(invalid)
    }
}
/// Bind the user profile query to its branch targets and validate the Step configuration.
pub fn new_get_user_profile_step<Input>(
    config: QueryStepConfig<Input, GetUserProfileOperation>,
) -> Result<QueryStep<Input, GetUserProfileOperation>, ValidationError> {
    if config.connection.provider != r"netease" {
        return Err(ValidationError::new(
            "NetEase connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

fn signed_request(
    base_url: &str,
    account_id: &str,
    account: &Credentials,
    nonce: &[u8; 16],
    timestamp: u64,
) -> ProviderHttpRequest {
    let nonce = hex::encode(nonce);
    let timestamp = timestamp.to_string();
    let mut signer = Sha1::new();
    signer.update(account.app_secret.reveal());
    signer.update(&nonce);
    signer.update(&timestamp);
    let mut path = String::new();
    for byte in account_id.bytes() {
        if byte.is_ascii_alphanumeric() || b"-_.~$&+:=@".contains(&byte) {
            path.push(byte as char);
        } else {
            use std::fmt::Write;
            write!(&mut path, "%{byte:02X}").expect("write to string");
        }
    }
    ProviderHttpRequest::new("GET", format!("{base_url}/im/v2/users/{path}"))
        .header("Appkey", account.app_key.reveal())
        .header("Nonce", nonce)
        .header("Curtime", timestamp)
        .header("Checksum", hex::encode(signer.finalize()))
        .header("Accept", "application/json")
        .header("Content-Type", "application/json")
}

fn valid_credentials(account: &Credentials) -> bool {
    [account.app_key.reveal(), account.app_secret.reveal()]
        .iter()
        .all(|value| {
            (1..=512).contains(&value.len()) && value.bytes().all(|ch| (33..=126).contains(&ch))
        })
}

fn invalid() -> QueryAttempt<GetUserProfileOutput> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid NetEase response",
    )
}
fn decode_profile(
    body: &[u8],
    status: u16,
    account_id: &str,
    delay: f64,
) -> Option<QueryAttempt<GetUserProfileOutput>> {
    let envelope: WireFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let code = envelope.integer("code").ok()??;
    let data = envelope
        .optional::<WireFields>("data")
        .ok()?
        .unwrap_or_default();
    let returned_id = data
        .optional::<String>("account_id")
        .ok()?
        .unwrap_or_default();
    let name = data.optional::<String>("name").ok()?.unwrap_or_default();
    Some(match code {
        0 => invalid(),
        200 if status == 200 && (returned_id.is_empty() || returned_id == account_id) => {
            QueryAttempt::branch(
                "fetched",
                GetUserProfileOutput {
                    account_id: account_id.into(),
                    name,
                },
                Receipt::default(),
                None,
            )
        }
        200 => invalid(),
        102404 | 103404 => rejected(
            "notFound",
            FailureKind::ProviderRejection,
            "Yunxin account or profile does not exist",
        ),
        429 => retry(
            FailureKind::RateLimit,
            "Yunxin rate limited the request",
            delay,
        ),
        500 => retry(
            FailureKind::Availability,
            "Yunxin is temporarily unavailable",
            delay,
        ),
        414 => rejected(
            "providerRejected",
            FailureKind::Authentication,
            "Yunxin rejected authentication or request parameters",
        ),
        _ => rejected(
            "providerRejected",
            FailureKind::ProviderRejection,
            "Yunxin rejected the profile request",
        ),
    })
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<GetUserProfileOutput> {
    QueryAttempt::branch(
        branch,
        GetUserProfileOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"netease", "getUserProfile", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<GetUserProfileOutput> {
    QueryAttempt::retry(
        Failure::new(kind, r"netease", "getUserProfile", message),
        delay,
    )
}
