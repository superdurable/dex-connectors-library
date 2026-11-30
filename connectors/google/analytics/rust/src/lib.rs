// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Google Analytics 4 Data and Admin API queries for Dex Flows.
mod credentials;
#[rustfmt::skip]
mod generated_definitions;
mod models;
mod provider_fields;
mod reads;
pub use credentials::{Credentials, project_credentials};
pub use models::*;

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

/// Endpoint, per-request timeout and maximum body size used by all queries.
pub struct Config {
    /// Data API origin used for standard and realtime reports.
    pub data_base_url: String,
    /// Admin API origin used for properties, audiences and streams.
    pub admin_base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 2 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            data_base_url: "https://analyticsdata.googleapis.com".into(),
            admin_base_url: "https://analyticsadmin.googleapis.com".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 2 << 20,
        }
    }
}
/// A validated Google Analytics API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    data_endpoint: String,
    admin_endpoint: String,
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
        let key = sdk::projectconfig::ConnectionKey::new("google-analytics-4", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Google Analytics connection is missing")?;
        if entry.provider != "google-analytics-4" {
            return Err("Google Analytics project connection provider differs".into());
        }
        let mut config = Config::default();
        let settings = entry.configuration.to_json_object()?;
        for (name, value) in settings {
            match name.as_str() {
                "dataBaseUrl" | "adminBaseUrl" | "timeout" | "maxResponseBytes"
                    if value.as_str() == Some("") => {}
                "dataBaseUrl" => {
                    config.data_base_url = value
                        .as_str()
                        .ok_or("invalid Google Analytics API URL setting")?
                        .into()
                }
                "adminBaseUrl" => {
                    config.admin_base_url = value
                        .as_str()
                        .ok_or("invalid Google Analytics Admin API origin")?
                        .into();
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Google Analytics timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Google Analytics response size setting")?
                }
                _ => return Err("unknown Google Analytics setting".into()),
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
        if config.data_base_url.is_empty() {
            config.data_base_url = defaults.data_base_url
        }
        if config.admin_base_url.is_empty() {
            config.admin_base_url = defaults.admin_base_url;
        }
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes
        }
        let policy = if [&config.data_base_url, &config.admin_base_url]
            .iter()
            .any(|url| {
                url.get(..7)
                    .is_some_and(|s| s.eq_ignore_ascii_case("http://"))
            }) {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_http_client(
            &config.data_base_url,
            &config.admin_base_url,
            config.max_response_bytes,
            credentials,
            http,
        )
    }
    /// Supply the transport used for both token exchanges and bounded GA4 reads.
    pub fn with_http_client(
        data_base_url: &str,
        admin_base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let data_endpoint = providerhttp::validate_base_url(data_base_url)?;
        let admin_endpoint = providerhttp::validate_base_url(admin_base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Google Analytics response size limit must be positive",
            ));
        }
        let declaration: serde_json::Value =
            serde_json::from_str(include_str!("generated_refresh_authorization.json"))
                .expect("generated Google Analytics authorization");
        let refresh = ManifestCredentialRefreshDriver::new(
            "Google Analytics",
            &declaration,
            http.clone(),
            Default::default(),
        )?;
        Ok(Self {
            data_endpoint,
            admin_endpoint,
            max_response_bytes,
            credentials,
            http,
            refresh,
        })
    }
    /// Bind the GA4 runReport query.
    pub fn run_report(self: &Arc<Self>) -> RunReportOperation {
        RunReportOperation(self.clone())
    }
    /// Bind the GA4 getProperty query.
    pub fn get_property(self: &Arc<Self>) -> GetPropertyOperation {
        GetPropertyOperation(self.clone())
    }
    /// Bind the GA4 listAudiences query.
    pub fn list_audiences(self: &Arc<Self>) -> ListAudiencesOperation {
        ListAudiencesOperation(self.clone())
    }
    /// Bind the GA4 listProperties query.
    pub fn list_properties(self: &Arc<Self>) -> ListPropertiesOperation {
        ListPropertiesOperation(self.clone())
    }
    /// Bind the GA4 listDataStreams query.
    pub fn list_data_streams(self: &Arc<Self>) -> ListDataStreamsOperation {
        ListDataStreamsOperation(self.clone())
    }
    /// Bind the GA4 runRealtimeReport query.
    pub fn run_realtime_report(self: &Arc<Self>) -> RunRealtimeReportOperation {
        RunRealtimeReportOperation(self.clone())
    }
    fn request<Output: Default>(
        &self,
        call: &Call<'_>,
        url: String,
        payload: Option<serde_json::Value>,
        operation: &str,
    ) -> Result<Vec<u8>, Box<QueryAttempt<Output>>> {
        let failure = |kind, message| Failure::new(kind, "google-analytics-4", operation, message);
        let branch = |id, kind, message| {
            Box::new(QueryAttempt::branch(
                id,
                Output::default(),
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
                        "Google Analytics OAuth credentials are unavailable or invalid",
                    )
                } else {
                    retry(
                        FailureKind::Transport,
                        "Google Analytics request failed",
                        0.0,
                    )
                }
            })?;
        let token = credentials.access_token.reveal();
        if credentials.oauth_client_id.is_empty()
            || credentials.oauth_client_secret.reveal().is_empty()
            || credentials.refresh_token.reveal().is_empty()
            || !providerhttp::is_header_safe_credential(token)
        {
            return Err(branch(
                "defect",
                FailureKind::Authentication,
                "Google Analytics OAuth credentials are unavailable or invalid",
            ));
        }
        let mut request =
            ProviderHttpRequest::new(if payload.is_some() { "POST" } else { "GET" }, url)
                .header("Accept", "application/json")
                .header("Authorization", format!("Bearer {token}"))
                .header("User-Agent", "Dex Connector (https://superdurable.io)");
        if let Some(body) = payload {
            request = request
                .header("Content-Type", "application/json")
                .body(body.to_string().into_bytes());
        }
        let mut response = self.http.send_traced(&request).map_err(|_| {
            retry(
                FailureKind::Transport,
                "Google Analytics request failed",
                0.0,
            )
        })?;
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let body = providerhttp::read_bounded_body(&mut response, self.max_response_bytes);
        if body
            .as_ref()
            .is_ok_and(|bytes| contains_access_token(bytes, token))
        {
            return Err(branch(
                "defect",
                FailureKind::Authentication,
                "Google Analytics OAuth credentials are unavailable or invalid",
            ));
        }
        match status {
            429 => {
                return Err(retry(
                    FailureKind::RateLimit,
                    "Google Analytics rate limited the request",
                    delay,
                ));
            }
            408 | 500.. => {
                return Err(retry(
                    FailureKind::Availability,
                    "Google Analytics is temporarily unavailable",
                    delay,
                ));
            }
            404 if operation == "getProperty" => {
                return Err(branch(
                    "notFound",
                    FailureKind::NotFound,
                    "Google did not find the property",
                ));
            }
            200 => {}
            _ => {
                return Err(Box::new(rejected(
                    operation,
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    &format!("Google rejected HTTP {status}"),
                )));
            }
        }
        let body = body.map_err(|error| match error {
            ProviderHttpError::BodyTooLarge(_) => branch(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "Google Analytics response exceeded the configured limit",
            ),
            _ => retry(
                FailureKind::Transport,
                "Google Analytics response was interrupted",
                0.0,
            ),
        })?;
        Ok(body)
    }
}
fn contains_access_token(mut body: &[u8], token: &str) -> bool {
    if body
        .windows(token.len())
        .any(|window| window == token.as_bytes())
    {
        return true;
    }
    if !body.contains(&b'\\') {
        return false;
    }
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

fn rejected<Output: Default>(
    operation: &str,
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<Output> {
    QueryAttempt::branch(
        branch,
        Output::default(),
        Receipt::default(),
        Some(Failure::new(kind, "google-analytics-4", operation, message)),
    )
}

/// Invoke the GA4 runReport query through a Dex Step.
pub struct RunReportOperation(Arc<Client>);
impl Query for RunReportOperation {
    type Input = RunReportInput;
    type Output = ReportPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::RunReport::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some((url, body)) = reads::run_report_request(&self.0, input) else {
            return rejected(
                "runReport",
                "defect",
                FailureKind::Validation,
                "Invalid GA4 input",
            );
        };
        let data = match self.0.request(call, url, body, "runReport") {
            Ok(data) => data,
            Err(attempt) => return *attempt,
        };
        match reads::run_report_response(&data, input) {
            Some(value) => QueryAttempt::branch("reported", value, Receipt::default(), None),
            None => rejected(
                "runReport",
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid GA4 response",
            ),
        }
    }
}
/// Bind runReport to its configured Step and branch targets.
pub fn new_run_report_step<I>(
    config: QueryStepConfig<I, RunReportOperation>,
) -> Result<QueryStep<I, RunReportOperation>, ValidationError> {
    if config.connection.provider != "google-analytics-4" {
        return Err(ValidationError::new(
            "Google Analytics connection provider differs",
        ));
    }
    QueryStep::new(config)
}

/// Invoke the GA4 getProperty query through a Dex Step.
pub struct GetPropertyOperation(Arc<Client>);
impl Query for GetPropertyOperation {
    type Input = GetPropertyInput;
    type Output = Property;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetProperty::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some((url, body)) = reads::get_property_request(&self.0, input) else {
            return rejected(
                "getProperty",
                "defect",
                FailureKind::Validation,
                "Invalid GA4 input",
            );
        };
        let data = match self.0.request(call, url, body, "getProperty") {
            Ok(data) => data,
            Err(attempt) => return *attempt,
        };
        match reads::get_property_response(&data, input) {
            Some(value) => QueryAttempt::branch("found", value, Receipt::default(), None),
            None => rejected(
                "getProperty",
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid GA4 response",
            ),
        }
    }
}
/// Bind getProperty to its configured Step and branch targets.
pub fn new_get_property_step<I>(
    config: QueryStepConfig<I, GetPropertyOperation>,
) -> Result<QueryStep<I, GetPropertyOperation>, ValidationError> {
    if config.connection.provider != "google-analytics-4" {
        return Err(ValidationError::new(
            "Google Analytics connection provider differs",
        ));
    }
    QueryStep::new(config)
}

/// Invoke the GA4 listAudiences query through a Dex Step.
pub struct ListAudiencesOperation(Arc<Client>);
impl Query for ListAudiencesOperation {
    type Input = ListAudiencesInput;
    type Output = AudiencesPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListAudiences::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some((url, body)) = reads::list_audiences_request(&self.0, input) else {
            return rejected(
                "listAudiences",
                "defect",
                FailureKind::Validation,
                "Invalid GA4 input",
            );
        };
        let data = match self.0.request(call, url, body, "listAudiences") {
            Ok(data) => data,
            Err(attempt) => return *attempt,
        };
        match reads::list_audiences_response(&data, input) {
            Some(value) => QueryAttempt::branch("listed", value, Receipt::default(), None),
            None => rejected(
                "listAudiences",
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid GA4 response",
            ),
        }
    }
}
/// Bind listAudiences to its configured Step and branch targets.
pub fn new_list_audiences_step<I>(
    config: QueryStepConfig<I, ListAudiencesOperation>,
) -> Result<QueryStep<I, ListAudiencesOperation>, ValidationError> {
    if config.connection.provider != "google-analytics-4" {
        return Err(ValidationError::new(
            "Google Analytics connection provider differs",
        ));
    }
    QueryStep::new(config)
}

/// Invoke the GA4 listProperties query through a Dex Step.
pub struct ListPropertiesOperation(Arc<Client>);
impl Query for ListPropertiesOperation {
    type Input = ListPropertiesInput;
    type Output = PropertiesPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListProperties::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some((url, body)) = reads::list_properties_request(&self.0, input) else {
            return rejected(
                "listProperties",
                "defect",
                FailureKind::Validation,
                "Invalid GA4 input",
            );
        };
        let data = match self.0.request(call, url, body, "listProperties") {
            Ok(data) => data,
            Err(attempt) => return *attempt,
        };
        match reads::list_properties_response(&data, input) {
            Some(value) => QueryAttempt::branch("listed", value, Receipt::default(), None),
            None => rejected(
                "listProperties",
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid GA4 response",
            ),
        }
    }
}
/// Bind listProperties to its configured Step and branch targets.
pub fn new_list_properties_step<I>(
    config: QueryStepConfig<I, ListPropertiesOperation>,
) -> Result<QueryStep<I, ListPropertiesOperation>, ValidationError> {
    if config.connection.provider != "google-analytics-4" {
        return Err(ValidationError::new(
            "Google Analytics connection provider differs",
        ));
    }
    QueryStep::new(config)
}

/// Invoke the GA4 listDataStreams query through a Dex Step.
pub struct ListDataStreamsOperation(Arc<Client>);
impl Query for ListDataStreamsOperation {
    type Input = ListDataStreamsInput;
    type Output = DataStreamsPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListDataStreams::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some((url, body)) = reads::list_data_streams_request(&self.0, input) else {
            return rejected(
                "listDataStreams",
                "defect",
                FailureKind::Validation,
                "Invalid GA4 input",
            );
        };
        let data = match self.0.request(call, url, body, "listDataStreams") {
            Ok(data) => data,
            Err(attempt) => return *attempt,
        };
        match reads::list_data_streams_response(&data, input) {
            Some(value) => QueryAttempt::branch("listed", value, Receipt::default(), None),
            None => rejected(
                "listDataStreams",
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid GA4 response",
            ),
        }
    }
}
/// Bind listDataStreams to its configured Step and branch targets.
pub fn new_list_data_streams_step<I>(
    config: QueryStepConfig<I, ListDataStreamsOperation>,
) -> Result<QueryStep<I, ListDataStreamsOperation>, ValidationError> {
    if config.connection.provider != "google-analytics-4" {
        return Err(ValidationError::new(
            "Google Analytics connection provider differs",
        ));
    }
    QueryStep::new(config)
}

/// Invoke the GA4 runRealtimeReport query through a Dex Step.
pub struct RunRealtimeReportOperation(Arc<Client>);
impl Query for RunRealtimeReportOperation {
    type Input = RunRealtimeReportInput;
    type Output = ReportPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::RunRealtimeReport::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some((url, body)) = reads::run_realtime_report_request(&self.0, input) else {
            return rejected(
                "runRealtimeReport",
                "defect",
                FailureKind::Validation,
                "Invalid GA4 input",
            );
        };
        let data = match self.0.request(call, url, body, "runRealtimeReport") {
            Ok(data) => data,
            Err(attempt) => return *attempt,
        };
        match reads::run_realtime_report_response(&data, input) {
            Some(value) => QueryAttempt::branch("reported", value, Receipt::default(), None),
            None => rejected(
                "runRealtimeReport",
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid GA4 response",
            ),
        }
    }
}
/// Bind runRealtimeReport to its configured Step and branch targets.
pub fn new_run_realtime_report_step<I>(
    config: QueryStepConfig<I, RunRealtimeReportOperation>,
) -> Result<QueryStep<I, RunRealtimeReportOperation>, ValidationError> {
    if config.connection.provider != "google-analytics-4" {
        return Err(ValidationError::new(
            "Google Analytics connection provider differs",
        ));
    }
    QueryStep::new(config)
}
