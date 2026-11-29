// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the Bilibili authorized user from a Dex Query Step.

#[rustfmt::skip]
mod generated_definitions;
mod provider_fields;
use provider_fields::AccountFields as WireFields;

use hmac::{Hmac, Mac};
use sha2::Sha256;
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

/// The getAuthorizedUser query takes an empty object.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct GetAuthorizedUserInput {}
/// Application-scoped public profile of the authorized user.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct AuthorizedUser {
    /// Application-scoped user identifier.
    #[serde(rename = "openID")]
    pub open_id: String,
    /// Public nickname.
    pub name: String,
}
/// Settings for a single provider request.
pub struct Config {
    /// API host root. Defaults to the public Bilibili endpoint.
    pub base_url: String,
    /// Timeout per attempt. Uses the manifest default.
    pub timeout: Duration,
    /// Maximum response size in bytes. Uses the manifest default.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://member.bilibili.com".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 32768,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
#[derive(Clone)]
pub struct Credentials {
    /// Bilibili application client ID.
    pub client_id: String,
    /// Application secret used to sign each request.
    pub app_secret: SecretString,
    /// User access token with USER_INFO permission.
    pub access_token: SecretString,
}
/// Bound authorized user query. Construct once and share the HTTP client across calls.
pub struct GetAuthorizedUserOperation {
    base_url: String,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    max_response_bytes: usize,
    nonce: Arc<dyn Fn() -> Option<[u8; 16]> + Send + Sync>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
}

impl GetAuthorizedUserOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("bilibili", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Bilibili connection is missing")?;
        if entry.provider != "bilibili" {
            return Err("Bilibili project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid Bilibili API root")?.into()
                }
                "timeout" | "maxResponseBytes" if value.as_i64() == Some(0) => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n > 0)
                            .ok_or("invalid Bilibili timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Bilibili response size setting")?
                }
                _ => return Err("unknown Bilibili setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 3 {
                    return Err("Invalid Bilibili credential fields".into());
                }
                let field = |name: &str| {
                    fields
                        .get(name)
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing Bilibili credential")
                };
                Ok(Credentials {
                    client_id: field("clientID")?.into(),
                    app_secret: SecretString::new(field("appSecret")?),
                    access_token: SecretString::new(field("accessToken")?),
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

    /// Bind a caller-supplied transport and a host root and a positive byte limit.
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
                "Bilibili response size limit must be positive",
            ));
        }
        let base_url = sdk::providerhttp::validate_base_url(base_url)?;
        if base_url
            .split_once("://")
            .is_none_or(|(_, authority)| authority.contains('/'))
        {
            return Err(ValidationError::new("Bilibili API URL must be a host root"));
        }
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

impl Query for GetAuthorizedUserOperation {
    type Input = GetAuthorizedUserInput;
    type Output = AuthorizedUser;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetAuthorizedUser::definition()
    }

    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let account = match self.credentials.resolve(call) {
            Ok(account) if valid_credentials(&account) => account,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Bilibili credentials are unavailable or invalid",
                );
            }
        };
        let Some(nonce) = (self.nonce)() else {
            return retry(
                FailureKind::Transport,
                "Bilibili signing nonce is unavailable",
                0.0,
            );
        };
        let Ok(timestamp) = (self.clock)().duration_since(SystemTime::UNIX_EPOCH) else {
            return retry(
                FailureKind::Transport,
                "Bilibili signing time is unavailable",
                0.0,
            );
        };
        let request = signed_request(&self.base_url, &account, &nonce, timestamp.as_secs());
        self.read_response(&request)
    }
}
impl GetAuthorizedUserOperation {
    fn read_response(&self, request: &ProviderHttpRequest) -> QueryAttempt<AuthorizedUser> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Transport, "Bilibili request failed", 0.0),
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
                "Bilibili temporarily unavailable",
                delay,
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Bilibili response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(FailureKind::Transport, "Bilibili response interrupted", 0.0);
            }
        };
        if status != 200 {
            return rejected(
                "providerRejected",
                FailureKind::ProviderRejection,
                &format!("Bilibili rejected HTTP {status}"),
            );
        }
        let delay = parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        decode_profile(&body, delay).unwrap_or_else(invalid)
    }
}
/// Bind the authorized user query to its branch targets and validate the Step configuration.
pub fn new_get_authorized_user_step<Input>(
    config: QueryStepConfig<Input, GetAuthorizedUserOperation>,
) -> Result<QueryStep<Input, GetAuthorizedUserOperation>, ValidationError> {
    if config.connection.provider != r"bilibili" {
        return Err(ValidationError::new(
            "Bilibili connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

fn signed_request(
    base_url: &str,
    account: &Credentials,
    nonce: &[u8; 16],
    timestamp: u64,
) -> ProviderHttpRequest {
    let nonce = hex::encode(nonce);
    let timestamp = timestamp.to_string();
    let headers = [
        ("X-Bili-Accesskeyid", account.client_id.as_str()),
        ("X-Bili-Content-Md5", "d41d8cd98f00b204e9800998ecf8427e"),
        ("X-Bili-Signature-Method", "HMAC-SHA256"),
        ("X-Bili-Signature-Nonce", &nonce),
        ("X-Bili-Signature-Version", "2.0"),
        ("X-Bili-Timestamp", &timestamp),
    ];
    let canonical = headers
        .iter()
        .map(|(name, value)| format!("{}:{value}", name.to_ascii_lowercase()))
        .collect::<Vec<_>>()
        .join("\n");
    let mut signer = Hmac::<Sha256>::new_from_slice(account.app_secret.reveal().as_bytes())
        .expect("HMAC accepts keys of any length");
    signer.update(canonical.as_bytes());
    let mut request =
        ProviderHttpRequest::new("GET", format!("{base_url}/arcopen/fn/user/account/info"))
            .header("Accept", "application/json")
            .header("Content-Type", "application/json")
            .header("Access-Token", account.access_token.reveal())
            .header("Authorization", hex::encode(signer.finalize().into_bytes()));
    for (name, value) in headers {
        request = request.header(name, value);
    }
    request
}

fn valid_credentials(account: &Credentials) -> bool {
    [
        &account.client_id,
        account.app_secret.reveal(),
        account.access_token.reveal(),
    ]
    .iter()
    .all(|value| {
        (1..=4096).contains(&value.len()) && value.bytes().all(|ch| (33..=126).contains(&ch))
    })
}
fn invalid() -> QueryAttempt<AuthorizedUser> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid Bilibili response",
    )
}
fn decode_profile(body: &[u8], delay: f64) -> Option<QueryAttempt<AuthorizedUser>> {
    let envelope: WireFields = serde_json::from_str(std::str::from_utf8(body).ok()?).ok()?;
    let code = envelope.integer("code").ok()??;
    let profile = envelope
        .optional::<WireFields>("data")
        .ok()?
        .unwrap_or_default();
    let open_id = profile
        .optional::<String>("openid")
        .ok()?
        .unwrap_or_default();
    let name = profile.optional::<String>("name").ok()?.unwrap_or_default();
    Some(match code {
        0 if !open_id.is_empty() && !name.is_empty() => QueryAttempt::branch(
            "found",
            AuthorizedUser { open_id, name },
            Receipt::default(),
            None,
        ),
        0 => invalid(),
        127009 | 127306 => retry(
            FailureKind::RateLimit,
            "Bilibili rate limited the query",
            delay,
        ),
        4010 | 4011 | 122009 | 122010 | 123002 | 127039 => retry(
            FailureKind::Availability,
            "Bilibili is temporarily unavailable",
            delay,
        ),
        _ => rejected(
            "providerRejected",
            FailureKind::ProviderRejection,
            &format!("Bilibili rejected code {code}"),
        ),
    })
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<AuthorizedUser> {
    QueryAttempt::branch(
        branch,
        AuthorizedUser::default(),
        Receipt::default(),
        Some(Failure::new(
            kind,
            r"bilibili",
            "getAuthorizedUser",
            message,
        )),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<AuthorizedUser> {
    QueryAttempt::retry(
        Failure::new(kind, r"bilibili", "getAuthorizedUser", message),
        delay,
    )
}
