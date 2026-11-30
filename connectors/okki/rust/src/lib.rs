// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Okki customer field query for Dex Flows.
mod credentials;
#[rustfmt::skip]
mod generated_definitions;
mod dictionary;
mod provider_fields;
pub use credentials::{Credentials, project_credentials};
pub use dictionary::{CustomerField, CustomerFields, ListCustomerFieldsInput};

use dex_connectors_sdk as sdk;
use sdk::oauthtoken::ManifestCredentialRefreshDriver;
use sdk::providerhttp::{
    self, AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
};
use sdk::{
    Call, CredentialProvider, Failure, FailureKind, Query, QueryAttempt, QueryDefinition,
    QueryStep, QueryStepConfig, Receipt, ValidationError,
};
use std::sync::Arc;
use std::time::{Duration, SystemTime};

/// Endpoint, per-request timeout and maximum body size for the field dictionary.
pub struct Config {
    /// OKKI API origin. Blank selects the official company API endpoint.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://api-sandbox.xiaoman.cn".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1 << 20,
        }
    }
}
/// A validated Okki API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    refresh: ManifestCredentialRefreshDriver<Credentials>,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and coordinated token renewal.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("okki", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Okki connection is missing")?;
        if entry.provider != "okki" {
            return Err("Okki project connection provider differs".into());
        }
        let mut config = Config::default();
        let settings = entry.configuration.to_json_object()?;
        for (name, value) in settings {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid Okki API URL setting")?.into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Okki timeout setting")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Okki response size setting")?
                }
                _ => return Err("unknown Okki setting".into()),
            }
        }
        Ok(Self::new(
            config,
            Arc::new(project_credentials(project, connection_name)?),
        )?)
    }
    /// Construct a client with a redirect-safe transport and renewable credentials.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let mut config = config;
        let defaults = Config::default();
        if config.base_url.is_empty() {
            config.base_url = defaults.base_url
        }
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes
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
        Self::with_http_client(
            &config.base_url,
            config.max_response_bytes,
            credentials,
            http,
        )
    }
    /// Supply the transport used for both token exchanges and bounded field dictionary reads.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        let url =
            url::Url::parse(&endpoint).map_err(|_| ValidationError::new("Invalid OKKI URL"))?;
        if !matches!(url.path(), "" | "/") || url.query().is_some() || url.fragment().is_some() {
            return Err(ValidationError::new("OKKI base URL must be an origin"));
        }
        let endpoint = endpoint.trim_end_matches('/').to_owned();
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Okki response size limit must be positive",
            ));
        }
        let declaration: serde_json::Value =
            serde_json::from_str(include_str!("generated_refresh_authorization.json"))
                .expect("generated Okki authorization");
        let refresh = ManifestCredentialRefreshDriver::new(
            "Okki",
            &declaration,
            http.clone(),
            Default::default(),
        )?;
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
            refresh,
        })
    }
    /// Read the configured company's field definitions.
    pub fn list_customer_fields(self: &Arc<Self>) -> ListCustomerFieldsOperation {
        ListCustomerFieldsOperation(self.clone())
    }
    fn request(&self, call: &Call<'_>) -> Result<Vec<u8>, Box<QueryAttempt<CustomerFields>>> {
        let operation = "listCustomerFields";
        let failure = |kind, message| Failure::new(kind, "okki", operation, message);
        let branch = |id, kind, message| {
            Box::new(QueryAttempt::branch(
                id,
                CustomerFields::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            ))
        };
        let retry =
            |kind, message, delay| Box::new(QueryAttempt::retry(failure(kind, message), delay));
        let credentials = sdk::resolve_credential(&*self.credentials, call, &self.refresh)
            .map_err(|error| {
                if sdk::is_reauthorization_required(&*error) {
                    branch(
                        "defect",
                        FailureKind::Authentication,
                        "Okki access token is unavailable or invalid",
                    )
                } else {
                    retry(FailureKind::Transport, "Okki request failed", 0.0)
                }
            })?;
        let token = credentials.access_token.reveal();
        if !credentials.has_client_credentials() || !valid_token(token) {
            return Err(branch(
                "defect",
                FailureKind::Authentication,
                "Okki access token is unavailable or invalid",
            ));
        }
        let send = |token: &str| -> Result<_, Box<QueryAttempt<CustomerFields>>> {
            let request = ProviderHttpRequest::new(
                "GET",
                format!("{}/v1/company/fields?type=company", self.endpoint),
            )
            .header("Accept", "application/json")
            .header("Authorization", token);
            let mut response = self
                .http
                .send_traced(&request)
                .map_err(|_| retry(FailureKind::Transport, "Okki request failed", 0.0))?;
            let status = response.status();
            let delay = providerhttp::parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            let body = providerhttp::read_bounded_body(&mut response, self.max_response_bytes);
            Ok((status, delay, body))
        };
        let mut exchange = send(token)?;
        if exchange.0 == 401 && self.credentials.supports_refresh_after_rejection() {
            match sdk::resolve_credential_after_rejection(&*self.credentials, call, &self.refresh) {
                Ok(next) if valid_token(next.access_token.reveal()) => {
                    exchange = send(next.access_token.reveal())?;
                }
                Ok(_) => {}
                Err(err) if sdk::is_reauthorization_required(&*err) => {}
                Err(_) => {
                    return Err(retry(FailureKind::Transport, "Okki request failed", 0.0));
                }
            }
        }
        let (status, delay, body) = exchange;
        match status {
            429 => {
                return Err(retry(
                    FailureKind::RateLimit,
                    "Okki rate limited the request",
                    delay,
                ));
            }
            408 | 500.. => {
                return Err(retry(
                    FailureKind::Availability,
                    "Okki is temporarily unavailable",
                    delay,
                ));
            }
            _ => {}
        }
        let body = body.map_err(|error| match error {
            ProviderHttpError::BodyTooLarge(_) => branch(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "Okki response exceeded the configured limit",
            ),
            _ => retry(FailureKind::Transport, "Okki response was interrupted", 0.0),
        })?;
        if status != 200 {
            return Err(branch(
                "providerRejected",
                FailureKind::ProviderRejection,
                "OKKI rejected the request",
            ));
        }
        Ok(body)
    }
}
fn valid_token(token: &str) -> bool {
    !token.is_empty() && token.len() <= 8192 && token.bytes().all(|c| (33..=126).contains(&c))
}

/// Read the OKKI company field dictionary.
pub struct ListCustomerFieldsOperation(Arc<Client>);
impl Query for ListCustomerFieldsOperation {
    type Input = ListCustomerFieldsInput;
    type Output = CustomerFields;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListCustomerFields::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let bytes = match self.0.request(call) {
            Ok(bytes) => bytes,
            Err(attempt) => return *attempt,
        };
        let failure = |kind, message| Failure::new(kind, "okki", "listCustomerFields", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                CustomerFields::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        match dictionary::parse(&bytes) {
            Some((500.., _)) => QueryAttempt::retry(
                failure(FailureKind::Availability, "OKKI reported a transient error"),
                0.0,
            ),
            Some((200, Some(fields))) => {
                QueryAttempt::branch("listed", fields, Receipt::default(), None)
            }
            Some((code, _)) if code != 200 => failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "OKKI rejected the query",
            ),
            _ => failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid OKKI field dictionary",
            ),
        }
    }
}

/// Bind the ListCustomerFields query to its configured Dex Step and branch targets.
pub fn new_list_customer_fields_step<Input>(
    config: QueryStepConfig<Input, ListCustomerFieldsOperation>,
) -> Result<QueryStep<Input, ListCustomerFieldsOperation>, ValidationError> {
    if config.connection.provider != "okki" {
        return Err(ValidationError::new("Okki connection provider is invalid"));
    }
    QueryStep::new(config)
}
