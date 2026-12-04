// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Google Search Console queries for Dex Flows.
mod credentials;
#[rustfmt::skip]
mod generated_definitions;
mod models;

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
    /// API origin used for properties, sitemaps and search analytics.
    pub base_url: String,
    /// Independent API origin used for URL inspection.
    pub inspection_base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://www.googleapis.com".into(),
            inspection_base_url: "https://searchconsole.googleapis.com".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1 << 20,
        }
    }
}
/// A validated Google Search Console API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    sites_endpoint: String,
    inspection_endpoint: String,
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
        let key = sdk::projectconfig::ConnectionKey::new("google-search-console", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Google Search Console connection is missing")?;
        if entry.provider != "google-search-console" {
            return Err("Google Search Console project connection provider differs".into());
        }
        let mut config = Config::default();
        let settings = entry.configuration.to_json_object()?;
        for (name, value) in settings {
            match name.as_str() {
                "baseUrl" | "inspectionBaseUrl" | "timeout" | "maxResponseBytes"
                    if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid Google Search Console API URL setting")?
                        .into()
                }
                "inspectionBaseUrl" => {
                    config.inspection_base_url = value
                        .as_str()
                        .ok_or("invalid Google Search Console URL Inspection API origin")?
                        .into();
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Google Search Console timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Google Search Console response size setting")?
                }
                _ => return Err("unknown Google Search Console setting".into()),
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
        if config.inspection_base_url.is_empty() {
            config.inspection_base_url = defaults.inspection_base_url;
        }
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes
        }
        let policy = if [&config.base_url, &config.inspection_base_url]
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
            &config.base_url,
            &config.inspection_base_url,
            config.max_response_bytes,
            credentials,
            http,
        )
    }
    /// Supply the transport used for both token exchanges and bounded Search Console reads.
    pub fn with_http_client(
        base_url: &str,
        inspection_base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let sites_endpoint = providerhttp::validate_base_url(base_url)?;
        let inspection_endpoint = providerhttp::validate_base_url(inspection_base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Google Search Console response size limit must be positive",
            ));
        }
        let declaration: serde_json::Value =
            serde_json::from_str(include_str!("generated_refresh_authorization.json"))
                .expect("generated Google Search Console authorization");
        let refresh = ManifestCredentialRefreshDriver::new(
            "Google Search Console",
            &declaration,
            http.clone(),
            Default::default(),
        )?;
        Ok(Self {
            sites_endpoint,
            inspection_endpoint,
            max_response_bytes,
            credentials,
            http,
            refresh,
        })
    }
    /// Bind the listSites query.
    pub fn list_sites(self: &Arc<Self>) -> ListSitesOperation {
        ListSitesOperation(self.clone())
    }
    /// Bind the getSite query.
    pub fn get_site(self: &Arc<Self>) -> GetSiteOperation {
        GetSiteOperation(self.clone())
    }
    /// Bind the querySearchAnalytics query.
    pub fn query_search_analytics(self: &Arc<Self>) -> QuerySearchAnalyticsOperation {
        QuerySearchAnalyticsOperation(self.clone())
    }
    /// Bind the listSitemaps query.
    pub fn list_sitemaps(self: &Arc<Self>) -> ListSitemapsOperation {
        ListSitemapsOperation(self.clone())
    }
    /// Bind the getSitemap query.
    pub fn get_sitemap(self: &Arc<Self>) -> GetSitemapOperation {
        GetSitemapOperation(self.clone())
    }
    /// Bind the inspectURL query.
    pub fn inspect_url(self: &Arc<Self>) -> InspectURLOperation {
        InspectURLOperation(self.clone())
    }
    fn request<Output: Default>(
        &self,
        call: &Call<'_>,
        url: String,
        payload: Option<serde_json::Value>,
        operation: &str,
    ) -> Result<Vec<u8>, Box<QueryAttempt<Output>>> {
        let failure =
            |kind, message| Failure::new(kind, "google-search-console", operation, message);
        let branch = |id, kind, message| Box::new(rejected(operation, id, kind, message));
        let retry =
            |kind, message, delay| Box::new(QueryAttempt::retry(failure(kind, message), delay));
        let credentials = sdk::resolve_credential(&*self.credentials, call, &self.refresh)
            .map_err(|error| {
                if sdk::is_reauthorization_required(&*error) {
                    branch(
                        "defect",
                        FailureKind::Authentication,
                        "Google Search Console OAuth credentials are unavailable or invalid",
                    )
                } else {
                    retry(
                        FailureKind::Transport,
                        "Google Search Console request failed",
                        0.0,
                    )
                }
            })?;
        let token = credentials.access_token.reveal();
        if token.is_empty() || !providerhttp::is_header_safe_credential(token) {
            return Err(branch(
                "defect",
                FailureKind::Authentication,
                "Google Search Console OAuth credentials are unavailable or invalid",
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
                "Google Search Console request failed",
                0.0,
            )
        })?;
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let body = providerhttp::read_bounded_body(&mut response, self.max_response_bytes);
        if body.as_ref().is_ok_and(|bytes| {
            [
                token,
                credentials.refresh_token.reveal(),
                credentials.oauth_client_secret.reveal(),
            ]
            .into_iter()
            .any(|secret| !secret.is_empty() && contains_credential(bytes, secret))
        }) {
            return Err(branch(
                "defect",
                FailureKind::Authentication,
                "Google Search Console OAuth credentials are unavailable or invalid",
            ));
        }
        match status {
            429 => {
                return Err(retry(
                    FailureKind::RateLimit,
                    "Google Search Console rate limited the request",
                    delay,
                ));
            }
            408 | 500.. => {
                return Err(retry(
                    FailureKind::Availability,
                    "Google Search Console is temporarily unavailable",
                    delay,
                ));
            }
            _ => {}
        }
        if operation == "listSites" && status != 200 {
            return Err(branch(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Google rejected the site listing",
            ));
        }
        let body = body.map_err(|error| match error {
            ProviderHttpError::BodyTooLarge(_) => branch(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "Google Search Console response exceeded the configured limit",
            ),
            _ => retry(
                FailureKind::Transport,
                "Google Search Console response was interrupted",
                0.0,
            ),
        })?;
        match status {
            404 if operation != "listSites" => {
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
        Ok(body)
    }
}
fn contains_credential(mut body: &[u8], token: &str) -> bool {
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
        Some(Failure::new(
            kind,
            "google-search-console",
            if operation == "listSites" {
                operation
            } else {
                "read"
            },
            message,
        )),
    )
}

/// Invoke the Search Console listSites query through a Dex Step.
pub struct ListSitesOperation(Arc<Client>);
impl Query for ListSitesOperation {
    type Input = ListSitesInput;
    type Output = SitesPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListSites::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some((url, body)) = reads::list_sites_request(&self.0, input) else {
            return rejected(
                "listSites",
                "defect",
                FailureKind::Validation,
                "Invalid Search Console input",
            );
        };
        let data = match self.0.request(call, url, body, "listSites") {
            Ok(data) => data,
            Err(attempt) => return *attempt,
        };
        match reads::list_sites_response(&data, input) {
            Some(value) => QueryAttempt::branch("listed", value, Receipt::default(), None),
            None => rejected(
                "listSites",
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid Search Console response",
            ),
        }
    }
}
/// Bind listSites to its configured Step and branch targets.
pub fn new_list_sites_step<I>(
    config: QueryStepConfig<I, ListSitesOperation>,
) -> Result<QueryStep<I, ListSitesOperation>, ValidationError> {
    if config.connection.provider != "google-search-console" {
        return Err(ValidationError::new(
            "Google Search Console connection provider differs",
        ));
    }
    QueryStep::new(config)
}

/// Invoke the Search Console getSite query through a Dex Step.
pub struct GetSiteOperation(Arc<Client>);
impl Query for GetSiteOperation {
    type Input = GetSiteInput;
    type Output = Site;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetSite::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some((url, body)) = reads::get_site_request(&self.0, input) else {
            return rejected(
                "getSite",
                "defect",
                FailureKind::Validation,
                "Invalid Search Console input",
            );
        };
        let data = match self.0.request(call, url, body, "getSite") {
            Ok(data) => data,
            Err(attempt) => return *attempt,
        };
        match reads::get_site_response(&data, input) {
            Some(value) => QueryAttempt::branch("found", value, Receipt::default(), None),
            None => rejected(
                "getSite",
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid Search Console response",
            ),
        }
    }
}
/// Bind getSite to its configured Step and branch targets.
pub fn new_get_site_step<I>(
    config: QueryStepConfig<I, GetSiteOperation>,
) -> Result<QueryStep<I, GetSiteOperation>, ValidationError> {
    if config.connection.provider != "google-search-console" {
        return Err(ValidationError::new(
            "Google Search Console connection provider differs",
        ));
    }
    QueryStep::new(config)
}

/// Invoke the Search Console querySearchAnalytics query through a Dex Step.
pub struct QuerySearchAnalyticsOperation(Arc<Client>);
impl Query for QuerySearchAnalyticsOperation {
    type Input = QuerySearchAnalyticsInput;
    type Output = SearchAnalyticsResult;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::QuerySearchAnalytics::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some((url, body)) = reads::query_search_analytics_request(&self.0, input) else {
            return rejected(
                "querySearchAnalytics",
                "defect",
                FailureKind::Validation,
                "Invalid Search Console input",
            );
        };
        let data = match self.0.request(call, url, body, "querySearchAnalytics") {
            Ok(data) => data,
            Err(attempt) => return *attempt,
        };
        match reads::query_search_analytics_response(&data, input) {
            Some(value) => QueryAttempt::branch("queried", value, Receipt::default(), None),
            None => rejected(
                "querySearchAnalytics",
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid Search Console response",
            ),
        }
    }
}
/// Bind querySearchAnalytics to its configured Step and branch targets.
pub fn new_query_search_analytics_step<I>(
    config: QueryStepConfig<I, QuerySearchAnalyticsOperation>,
) -> Result<QueryStep<I, QuerySearchAnalyticsOperation>, ValidationError> {
    if config.connection.provider != "google-search-console" {
        return Err(ValidationError::new(
            "Google Search Console connection provider differs",
        ));
    }
    QueryStep::new(config)
}

/// Invoke the Search Console listSitemaps query through a Dex Step.
pub struct ListSitemapsOperation(Arc<Client>);
impl Query for ListSitemapsOperation {
    type Input = ListSitemapsInput;
    type Output = SitemapsPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListSitemaps::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some((url, body)) = reads::list_sitemaps_request(&self.0, input) else {
            return rejected(
                "listSitemaps",
                "defect",
                FailureKind::Validation,
                "Invalid Search Console input",
            );
        };
        let data = match self.0.request(call, url, body, "listSitemaps") {
            Ok(data) => data,
            Err(attempt) => return *attempt,
        };
        match reads::list_sitemaps_response(&data, input) {
            Some(value) => QueryAttempt::branch("listed", value, Receipt::default(), None),
            None => rejected(
                "listSitemaps",
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid Search Console response",
            ),
        }
    }
}
/// Bind listSitemaps to its configured Step and branch targets.
pub fn new_list_sitemaps_step<I>(
    config: QueryStepConfig<I, ListSitemapsOperation>,
) -> Result<QueryStep<I, ListSitemapsOperation>, ValidationError> {
    if config.connection.provider != "google-search-console" {
        return Err(ValidationError::new(
            "Google Search Console connection provider differs",
        ));
    }
    QueryStep::new(config)
}

/// Invoke the Search Console getSitemap query through a Dex Step.
pub struct GetSitemapOperation(Arc<Client>);
impl Query for GetSitemapOperation {
    type Input = GetSitemapInput;
    type Output = Sitemap;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetSitemap::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some((url, body)) = reads::get_sitemap_request(&self.0, input) else {
            return rejected(
                "getSitemap",
                "defect",
                FailureKind::Validation,
                "Invalid Search Console input",
            );
        };
        let data = match self.0.request(call, url, body, "getSitemap") {
            Ok(data) => data,
            Err(attempt) => return *attempt,
        };
        match reads::get_sitemap_response(&data, input) {
            Some(value) => QueryAttempt::branch("found", value, Receipt::default(), None),
            None => rejected(
                "getSitemap",
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid Search Console response",
            ),
        }
    }
}
/// Bind getSitemap to its configured Step and branch targets.
pub fn new_get_sitemap_step<I>(
    config: QueryStepConfig<I, GetSitemapOperation>,
) -> Result<QueryStep<I, GetSitemapOperation>, ValidationError> {
    if config.connection.provider != "google-search-console" {
        return Err(ValidationError::new(
            "Google Search Console connection provider differs",
        ));
    }
    QueryStep::new(config)
}

/// Invoke the Search Console inspectURL query through a Dex Step.
pub struct InspectURLOperation(Arc<Client>);
impl Query for InspectURLOperation {
    type Input = InspectURLInput;
    type Output = URLInspectionResult;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::InspectURL::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some((url, body)) = reads::inspect_url_request(&self.0, input) else {
            return rejected(
                "inspectURL",
                "defect",
                FailureKind::Validation,
                "Invalid Search Console input",
            );
        };
        let data = match self.0.request(call, url, body, "inspectURL") {
            Ok(data) => data,
            Err(attempt) => return *attempt,
        };
        match reads::inspect_url_response(&data, input) {
            Some(value) => QueryAttempt::branch("inspected", value, Receipt::default(), None),
            None => rejected(
                "inspectURL",
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid Search Console response",
            ),
        }
    }
}
/// Bind inspectURL to its configured Step and branch targets.
pub fn new_inspect_url_step<I>(
    config: QueryStepConfig<I, InspectURLOperation>,
) -> Result<QueryStep<I, InspectURLOperation>, ValidationError> {
    if config.connection.provider != "google-search-console" {
        return Err(ValidationError::new(
            "Google Search Console connection provider differs",
        ));
    }
    QueryStep::new(config)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn credentials_in_nested_json_strings_are_detected_before_projection() {
        assert!(contains_credential(
            br#"{"siteEntry":[{"siteUrl":"https://example.com/private-token/"}]}"#,
            "private-token"
        ));
        assert!(contains_credential(
            br#"{"inspectionResult":{"indexStatusResult":{"verdict":"private\u002dtoken"}}}"#,
            "private-token"
        ));
        assert!(!contains_credential(
            br#"{"path":"https://example.com/sitemap.xml"}"#,
            "private-token"
        ));
    }
}
