// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read and manage Basecamp resources from Dex Steps.

#[rustfmt::skip]
mod generated_definitions;
mod credentials;
mod resource_actions;
mod resource_json;
mod resource_models;
mod resource_queries;
pub use resource_actions::*;
pub use resource_models::*;
pub use resource_queries::*;
mod provider_fields;
pub use credentials::{Credentials, project_credentials};
use provider_fields::BalanceFields as WireFields;
use sdk::oauthtoken::ManifestCredentialRefreshDriver;

use std::sync::Arc;
use std::time::{Duration, SystemTime};

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{
    AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, parse_retry_after,
    read_bounded_body,
};
use sdk::{
    Call, CredentialProvider, Failure, FailureKind, Query, QueryAttempt, QueryDefinition,
    QueryStep, QueryStepConfig, Receipt, ValidationError,
};
use serde::{Deserialize, Serialize};

/// Select a page of authorized accounts.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListAccountsInput {
    /// offset is the zero-based number of accounts to skip; zero starts at the first account.
    #[serde(skip_serializing_if = "is_zero")]
    pub offset: i64,
    /// limit is the maximum account count; zero uses the provider default of 100.
    #[serde(skip_serializing_if = "is_zero")]
    pub limit: i64,
}
/// One offset-based page of authorized accounts.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct AccountsPage {
    /// accounts contains the visible customer accounts.
    pub accounts: Vec<Account>,
    /// offset is the zero-based offset used for this request.
    pub offset: i64,
    /// limit is the maximum account count used for this request.
    pub limit: i64,
    /// total is the provider's full account count.
    pub total: i64,
}
/// Public account identity and display name.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Account {
    /// id is the Basecamp account's numeric identifier.
    pub id: String,
    /// company is the customer account's display name.
    pub company: String,
}
fn is_zero(value: &i64) -> bool {
    *value == 0
}
/// Settings for a single provider request.
pub struct Config {
    /// Provider base URL. Blank uses the manifest default.
    pub base_url: String,
    /// Basecamp 3 resource API origin. Blank uses the manifest default.
    pub api_base_url: String,
    /// Timeout per attempt. Uses the manifest default.
    pub timeout: Duration,
    /// Maximum response size in bytes. Uses the manifest default.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://launchpad.37signals.com".into(),
            api_base_url: "https://3.basecampapi.com".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1048576,
        }
    }
}

struct ExchangeFailure {
    status: u16,
    kind: FailureKind,
    message: &'static str,
    delay: f64,
}
impl ExchangeFailure {
    fn new(kind: FailureKind, message: &'static str) -> Self {
        Self {
            status: 0,
            kind,
            message,
            delay: 0.0,
        }
    }
}

struct BasecampHttpClient {
    refresh: ManifestCredentialRefreshDriver<Credentials>,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    endpoint: String,
    max_response_bytes: usize,
}

impl BasecampHttpClient {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
        resources: bool,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("basecamp", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Basecamp connection is missing")?;
        if entry.provider != "basecamp" {
            return Err("Basecamp project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "apiBaseUrl" | "timeout" | "maxResponseBytes"
                    if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid Basecamp API URL setting")?
                        .into()
                }
                "apiBaseUrl" => {
                    config.api_base_url = value
                        .as_str()
                        .ok_or("invalid Basecamp resource API URL setting")?
                        .into();
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Basecamp timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Basecamp response size setting")?
                }
                _ => return Err("unknown Basecamp setting".into()),
            }
        }
        let provider = project_credentials(project, connection_name)?;
        Ok(Self::new(config, Arc::new(provider), resources)?)
    }

    /// Construct a bounded, redirect-safe transport without contacting the provider.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        resources: bool,
    ) -> Result<Self, ValidationError> {
        let mut config = config;
        if config.base_url.is_empty() {
            config.base_url = "https://launchpad.37signals.com".into();
        }
        if !config.api_base_url.is_empty() {
            sdk::providerhttp::validate_base_url(&config.api_base_url)?;
        }
        sdk::providerhttp::validate_base_url(&config.base_url)?;
        let defaults = Config::default();
        let endpoint = if resources {
            if config.api_base_url.is_empty() {
                &defaults.api_base_url
            } else {
                &config.api_base_url
            }
        } else {
            &config.base_url
        };
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout;
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        let policy = if endpoint
            .get(..7)
            .is_some_and(|scheme| scheme.eq_ignore_ascii_case("http://"))
        {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_base_url(credentials, http, config.max_response_bytes, endpoint)
    }

    /// Bind the deployment origin, a caller-supplied transport and a positive byte limit.
    pub fn with_base_url(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
    ) -> Result<Self, ValidationError> {
        let endpoint = sdk::providerhttp::validate_base_url(base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Basecamp response size limit must be positive",
            ));
        }
        let declaration =
            serde_json::from_str(include_str!("generated_refresh_authorization.json"))
                .expect("generated Basecamp authorization");
        let refresh = ManifestCredentialRefreshDriver::new(
            "Basecamp",
            &declaration,
            http.clone(),
            Default::default(),
        )?;
        Ok(Self {
            refresh,
            credentials,
            endpoint,
            http,
            max_response_bytes,
        })
    }
    fn exchange(
        &self,
        call: &Call<'_>,
        method: &str,
        path: &str,
        payload: Option<Vec<u8>>,
    ) -> Result<(u16, Vec<u8>), ExchangeFailure> {
        self.exchange_before(call, method, path, payload, None)
    }
    fn exchange_before(
        &self,
        call: &Call<'_>,
        method: &str,
        path: &str,
        payload: Option<Vec<u8>>,
        deadline: Option<std::time::Instant>,
    ) -> Result<(u16, Vec<u8>), ExchangeFailure> {
        let credentials = sdk::resolve_credential(&*self.credentials, call, &self.refresh)
            .map_err(|error| {
                if sdk::is_reauthorization_required(&*error) {
                    ExchangeFailure::new(
                        FailureKind::Authentication,
                        "Basecamp connection needs authorization",
                    )
                } else {
                    ExchangeFailure::new(
                        FailureKind::Transport,
                        "Basecamp credential resolution failed",
                    )
                }
            })?;
        let token = credentials.access_token.reveal();
        if !sdk::providerhttp::is_header_safe_credential(token)
            || (method != "GET"
                && (credentials.oauth_client_id.is_empty()
                    || credentials.oauth_client_secret.reveal().is_empty()
                    || credentials.refresh_token.reveal().is_empty()))
        {
            return Err(ExchangeFailure::new(
                FailureKind::Authentication,
                "Invalid Basecamp credentials",
            ));
        }
        let mut request = ProviderHttpRequest::new(method, format!("{}{path}", self.endpoint))
            .header("Accept", "application/json")
            .header("User-Agent", "Dex Connector (support@superdurable.io)")
            .header("Authorization", format!("Bearer {token}"));
        if let Some(payload) = payload {
            request = request
                .header("Content-Type", "application/json")
                .body(payload);
        }
        let mut response = match deadline {
            Some(end) => self.http.send_traced_before(&request, end),
            None => self.http.send_traced(&request),
        }
        .map_err(|_| ExchangeFailure::new(FailureKind::Transport, "Basecamp request failed"))?;
        let status = response.status();
        let delay = parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let body = read_bounded_body(&mut response, self.max_response_bytes);
        let temporary_write_refusal = method != "GET" && matches!(status, 429 | 503);
        if !temporary_write_refusal
            && body
                .as_ref()
                .is_ok_and(|value| contains_access_token(value, token))
        {
            return Err(ExchangeFailure::new(
                FailureKind::Authentication,
                "Basecamp response contained a credential",
            ));
        }
        if status == 429 {
            return Err(ExchangeFailure {
                status,
                kind: FailureKind::RateLimit,
                message: "Basecamp rate limited the request",
                delay,
            });
        }
        if status == 408 || status >= 500 {
            return Err(ExchangeFailure {
                status,
                kind: FailureKind::Availability,
                message: "Basecamp is temporarily unavailable",
                delay,
            });
        }
        let body = body.map_err(|error| match error {
            ProviderHttpError::BodyTooLarge(_) => ExchangeFailure::new(
                FailureKind::ResponseTooLarge,
                "Basecamp response exceeded the configured limit",
            ),
            _ => ExchangeFailure::new(FailureKind::Transport, "Basecamp response was interrupted"),
        })?;
        Ok((status, body))
    }
    fn read<O: Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        path: &str,
        singular: bool,
        decode: impl FnOnce(&[u8]) -> Option<O>,
    ) -> QueryAttempt<O> {
        let (status, body) = match self.exchange(call, "GET", path, None) {
            Ok(response) => response,
            Err(error) => {
                return match error.kind {
                    FailureKind::Authentication => {
                        rejected(operation, "defect", error.kind, error.message)
                    }
                    FailureKind::ResponseTooLarge => {
                        rejected(operation, "invalidResponse", error.kind, error.message)
                    }
                    _ => retry(operation, error.kind, error.message, error.delay),
                };
            }
        };
        if singular && status == 404 {
            return rejected(
                operation,
                "notFound",
                FailureKind::NotFound,
                "Basecamp resource does not exist",
            );
        }
        if status != 200 {
            return rejected(
                operation,
                "providerRejected",
                FailureKind::ProviderRejection,
                "Basecamp rejected the account request",
            );
        }
        match decode(&body) {
            Some(output) => QueryAttempt::branch(
                if singular { "found" } else { "listed" },
                output,
                Receipt::default(),
                None,
            ),
            None => rejected(
                operation,
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid Basecamp response",
            ),
        }
    }
}
/// Bound account query. Construct once and share the HTTP client across calls.
pub struct ListAccountsOperation {
    client: BasecampHttpClient,
}
impl ListAccountsOperation {
    /// Bind the Launchpad API settings and project credential storage for the named connection.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        Ok(Self {
            client: BasecampHttpClient::from_project(project, connection_name, false)?,
        })
    }
    /// Construct the bounded OAuth account reader from the deployment configuration.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        Ok(Self {
            client: BasecampHttpClient::new(config, credentials, false)?,
        })
    }
    /// Bind a Launchpad origin, caller-provided HTTP transport and positive response byte limit.
    pub fn with_base_url(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
    ) -> Result<Self, ValidationError> {
        Ok(Self {
            client: BasecampHttpClient::with_base_url(
                credentials,
                http,
                max_response_bytes,
                base_url,
            )?,
        })
    }
}
impl Query for ListAccountsOperation {
    type Input = ListAccountsInput;
    type Output = AccountsPage;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListAccounts::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.offset < 0 || !(0..=100).contains(&input.limit) {
            return rejected(
                "listAccounts",
                "defect",
                FailureKind::Validation,
                "Invalid Basecamp offset or limit",
            );
        }
        let limit = if input.limit == 0 { 100 } else { input.limit };
        self.client
            .read(call, "listAccounts", "/authorization.json", false, |body| {
                decode_page(body, input.offset, limit)
            })
    }
}
/// Bind the account operation to its branch targets and validate the Step configuration.
pub fn new_list_accounts_step<Input>(
    config: QueryStepConfig<Input, ListAccountsOperation>,
) -> Result<QueryStep<Input, ListAccountsOperation>, ValidationError> {
    if config.connection.provider != r"basecamp" {
        return Err(ValidationError::new(
            "Basecamp connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

fn contains_access_token(body: &[u8], token: &str) -> bool {
    if body
        .windows(token.len())
        .any(|window| window == token.as_bytes())
    {
        return true;
    }
    if !body.contains(&b'\\') {
        return false;
    }
    let wire = resource_json::provider_json(body);
    let mut body = wire.as_bytes();
    while let Some(start) = body.iter().position(|&byte| byte == b'"') {
        let mut strings =
            serde_json::Deserializer::from_slice(&body[start..]).into_iter::<String>();
        let Some(Ok(value)) = strings.next() else {
            return false;
        };
        if value.contains(token) {
            return true;
        }
        body = &body[start + strings.byte_offset()..];
    }
    false
}

fn decode_page(body: &[u8], offset: i64, limit: i64) -> Option<AccountsPage> {
    let fields: WireFields = serde_json::from_slice(body).ok()?;
    let entries = fields.optional::<Vec<WireFields>>("accounts").ok()??;
    let mut seen = std::collections::HashSet::new();
    let mut accounts = Vec::new();
    let mut total = 0;
    for account in entries {
        let product = account
            .optional::<String>("product")
            .ok()?
            .unwrap_or_default();
        let id = account.optional::<i64>("id").ok()?.unwrap_or_default();
        let company = account.optional::<String>("name").ok()?.unwrap_or_default();
        if product != "bc3" {
            continue;
        }
        if !(1..=9_007_199_254_740_991).contains(&id) || company.is_empty() || !seen.insert(id) {
            return None;
        }
        if total >= offset && total - offset < limit {
            accounts.push(Account {
                id: id.to_string(),
                company,
            });
        }
        total += 1;
    }
    Some(AccountsPage {
        accounts,
        offset,
        limit,
        total,
    })
}
fn rejected<O: Default>(
    operation: &str,
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<O> {
    QueryAttempt::branch(
        branch,
        O::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"basecamp", operation, message)),
    )
}

fn retry<O>(operation: &str, kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<O> {
    QueryAttempt::retry(Failure::new(kind, r"basecamp", operation, message), delay)
}
