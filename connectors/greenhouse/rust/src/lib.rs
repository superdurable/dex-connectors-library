// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Greenhouse candidate queries for Dex Flows.
mod credentials;
#[rustfmt::skip]
mod generated_definitions;
mod candidates;
mod provider_fields;
pub use candidates::{
    CandidateProfile, CandidateProfilesPage, GetCandidateInput, ListCandidatesInput,
};
pub use credentials::{Credentials, project_credentials};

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

/// Endpoint, per-request timeout and maximum body size used by both queries.
pub struct Config {
    /// Harvest v3 API endpoint. Blank selects the public Greenhouse API.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://harvest.greenhouse.io/v3".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1 << 20,
        }
    }
}
/// A validated Greenhouse API binding, shared by its operations. Construction performs no network I/O.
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
        let key = sdk::projectconfig::ConnectionKey::new("greenhouse", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Greenhouse connection is missing")?;
        if entry.provider != "greenhouse" {
            return Err("Greenhouse project connection provider differs".into());
        }
        let mut config = Config::default();
        let settings = entry.configuration.to_json_object()?;
        for (name, value) in settings {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid Greenhouse API URL setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Greenhouse timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Greenhouse response size setting")?
                }
                _ => return Err("unknown Greenhouse setting".into()),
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
    /// Supply the transport used for both token exchanges and bounded candidate reads.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        if !endpoint.ends_with("/v3") {
            return Err(ValidationError::new(
                "Greenhouse Harvest URL must end in /v3",
            ));
        }
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Greenhouse response size limit must be positive",
            ));
        }
        let declaration: serde_json::Value =
            serde_json::from_str(include_str!("generated_refresh_authorization.json"))
                .expect("generated Greenhouse authorization");
        let refresh = ManifestCredentialRefreshDriver::new(
            "Greenhouse",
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
    /// Bind the single-candidate lookup.
    pub fn get_candidate(self: &Arc<Self>) -> GetCandidateOperation {
        GetCandidateOperation(self.clone())
    }
    /// Bind the paginated candidate query.
    pub fn list_candidates(self: &Arc<Self>) -> ListCandidatesOperation {
        ListCandidatesOperation(self.clone())
    }
    fn request<Output: Default>(
        &self,
        call: &Call<'_>,
        suffix: &str,
        operation: &str,
    ) -> Result<(Vec<u8>, String), Box<QueryAttempt<Output>>> {
        let failure = |kind, message| Failure::new(kind, "greenhouse", operation, message);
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
                        "Greenhouse access token is unavailable or invalid",
                    )
                } else {
                    retry(FailureKind::Transport, "Greenhouse request failed", 0.0)
                }
            })?;
        let token = credentials.access_token.reveal();
        if credentials.client_id.is_empty() || !providerhttp::is_header_safe_credential(token) {
            return Err(branch(
                "defect",
                FailureKind::Authentication,
                "Greenhouse access token is unavailable or invalid",
            ));
        }
        let send = |token: &str| {
            let request = ProviderHttpRequest::new("GET", format!("{}{suffix}", self.endpoint))
                .header("Accept", "application/json")
                .header("Authorization", format!("Bearer {token}"));
            let mut response = self
                .http
                .send_traced(&request)
                .map_err(|_| retry(FailureKind::Transport, "Greenhouse request failed", 0.0))?;
            let status = response.status();
            let delay = providerhttp::parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            let link = response.headers().get("Link").unwrap_or("").to_owned();
            let body = providerhttp::read_bounded_body(&mut response, self.max_response_bytes);
            if candidates::link_contains_token(&link, token)
                || body
                    .as_ref()
                    .is_ok_and(|bytes| contains_access_token(bytes, token))
            {
                return Err(branch(
                    "defect",
                    FailureKind::Authentication,
                    "Greenhouse access token is unavailable or invalid",
                ));
            }
            Ok((status, delay, link, body))
        };
        let mut exchange = send(token)?;
        if exchange.0 == 401 && self.credentials.supports_refresh_after_rejection() {
            match sdk::resolve_credential_after_rejection(&*self.credentials, call, &self.refresh) {
                Ok(next) if providerhttp::is_header_safe_credential(next.access_token.reveal()) => {
                    exchange = send(next.access_token.reveal())?;
                }
                Ok(_) => {}
                Err(err) if sdk::is_reauthorization_required(&*err) => {}
                Err(_) => {
                    return Err(retry(
                        FailureKind::Transport,
                        "Greenhouse request failed",
                        0.0,
                    ));
                }
            }
        }
        let (status, delay, link, body) = exchange;
        match status {
            429 => {
                return Err(retry(
                    FailureKind::RateLimit,
                    "Greenhouse rate limited the request",
                    delay,
                ));
            }
            408 | 500.. => {
                return Err(retry(
                    FailureKind::Availability,
                    "Greenhouse is temporarily unavailable",
                    delay,
                ));
            }
            404 if operation == "getCandidate" => {
                return Err(branch(
                    "notFound",
                    FailureKind::NotFound,
                    "Greenhouse did not expose the candidate",
                ));
            }
            status if status != 200 => {
                return Err(Box::new(QueryAttempt::branch(
                    "providerRejected",
                    Output::default(),
                    Receipt::default(),
                    Some(Failure::new(
                        FailureKind::ProviderRejection,
                        "greenhouse",
                        operation,
                        format!("Greenhouse rejected HTTP {status}"),
                    )),
                )));
            }
            _ => {}
        }
        let body = body.map_err(|error| match error {
            ProviderHttpError::BodyTooLarge(_) => branch(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "Greenhouse response exceeded the configured limit",
            ),
            _ => retry(
                FailureKind::Transport,
                "Greenhouse response was interrupted",
                0.0,
            ),
        })?;
        Ok((body, link))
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
        Some(Failure::new(kind, "greenhouse", operation, message)),
    )
}
/// Read one candidate by its positive Harvest ID.
pub struct GetCandidateOperation(Arc<Client>);
impl Query for GetCandidateOperation {
    type Input = GetCandidateInput;
    type Output = CandidateProfile;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetCandidate::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.candidate_id <= 0 {
            return rejected(
                "getCandidate",
                "defect",
                FailureKind::Validation,
                "candidate ID must be positive",
            );
        }
        let suffix = format!(
            "/candidates?fields=id%2Cfirst_name%2Clast_name&ids={}&per_page=1",
            input.candidate_id
        );
        let (body, _) = match self.0.request(call, &suffix, "getCandidate") {
            Ok(data) => data,
            Err(attempt) => return *attempt,
        };
        match candidates::read_candidate(&body, input.candidate_id) {
            Some(Some(profile)) => QueryAttempt::branch("found", profile, Receipt::default(), None),
            Some(None) => rejected(
                "getCandidate",
                "notFound",
                FailureKind::NotFound,
                "Greenhouse did not expose the candidate",
            ),
            None => rejected(
                "getCandidate",
                "invalidResponse",
                FailureKind::Protocol,
                "Greenhouse returned invalid candidate JSON",
            ),
        }
    }
}
/// List one page of candidates using a page size or opaque cursor.
pub struct ListCandidatesOperation(Arc<Client>);
impl Query for ListCandidatesOperation {
    type Input = ListCandidatesInput;
    type Output = CandidateProfilesPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListCandidates::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(suffix) = candidates::page_path(input) else {
            return rejected(
                "listCandidates",
                "defect",
                FailureKind::Validation,
                "page size or cursor is invalid",
            );
        };
        let (body, link) = match self.0.request(call, &suffix, "listCandidates") {
            Ok(data) => data,
            Err(attempt) => return *attempt,
        };
        match candidates::read_page(&body, &link, &self.0.endpoint) {
            Some(page) => QueryAttempt::branch("listed", page, Receipt::default(), None),
            None => rejected(
                "listCandidates",
                "invalidResponse",
                FailureKind::Protocol,
                "Greenhouse returned an invalid candidate page",
            ),
        }
    }
}

/// Bind the GetCandidate query to its configured Dex Step and branch targets.
pub fn new_get_candidate_step<Input>(
    config: QueryStepConfig<Input, GetCandidateOperation>,
) -> Result<QueryStep<Input, GetCandidateOperation>, ValidationError> {
    if config.connection.provider != "greenhouse" {
        return Err(ValidationError::new(
            "Greenhouse connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bind the ListCandidates query to its configured Dex Step and branch targets.
pub fn new_list_candidates_step<Input>(
    config: QueryStepConfig<Input, ListCandidatesOperation>,
) -> Result<QueryStep<Input, ListCandidatesOperation>, ValidationError> {
    if config.connection.provider != "greenhouse" {
        return Err(ValidationError::new(
            "Greenhouse connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
