// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! FreshBooks invoice queries for Dex Flows.
mod credentials;
#[rustfmt::skip]
mod generated_definitions;
mod invoices;
mod provider_fields;
pub use credentials::{Credentials, project_credentials};
pub use invoices::{GetInvoiceInput, Invoice, InvoicePage, ListInvoicesInput};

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
    /// Accounting API endpoint. Blank selects the public FreshBooks API.
    pub base_url: String,
    /// HTTPS callback registered with the FreshBooks application, sent with every token refresh.
    pub redirect_uri: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://api.freshbooks.com".into(),
            redirect_uri: String::new(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1 << 20,
        }
    }
}
/// A validated FreshBooks API binding, shared by its operations. Construction performs no network I/O.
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
        let key = sdk::projectconfig::ConnectionKey::new("freshbooks", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("FreshBooks connection is missing")?;
        if entry.provider != "freshbooks" {
            return Err("FreshBooks project connection provider differs".into());
        }
        let mut config = Config::default();
        let settings = entry.configuration.to_json_object()?;
        for (name, value) in settings {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid FreshBooks API URL setting")?
                        .into()
                }
                "redirectUri" => {
                    config.redirect_uri = value
                        .as_str()
                        .ok_or("invalid FreshBooks redirect URI")?
                        .into();
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid FreshBooks timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid FreshBooks response size setting")?
                }
                _ => return Err("unknown FreshBooks setting".into()),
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
            &config.redirect_uri,
            config.max_response_bytes,
            credentials,
            http,
        )
    }
    /// Supply the transport used for both token exchanges and bounded invoice reads.
    pub fn with_http_client(
        base_url: &str,
        redirect_uri: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        validate_redirect_uri(redirect_uri)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "FreshBooks response size limit must be positive",
            ));
        }
        let mut declaration: serde_json::Value =
            serde_json::from_str(include_str!("generated_refresh_authorization.json"))
                .expect("generated FreshBooks authorization");
        declaration["oauth2"]["refresh"]["additionalParameters"] =
            serde_json::json!({"redirect_uri":redirect_uri});
        let refresh = ManifestCredentialRefreshDriver::new(
            "FreshBooks",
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
    /// Bind the single-invoice lookup.
    pub fn get_invoice(self: &Arc<Self>) -> GetInvoiceOperation {
        GetInvoiceOperation(self.clone())
    }
    /// Bind the paginated invoice query.
    pub fn list_invoices(self: &Arc<Self>) -> ListInvoicesOperation {
        ListInvoicesOperation(self.clone())
    }
    fn request<Output: Default>(
        &self,
        call: &Call<'_>,
        suffix: &str,
        operation: &str,
    ) -> Result<Vec<u8>, Box<QueryAttempt<Output>>> {
        let failure = |kind, message| Failure::new(kind, "freshbooks", operation, message);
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
                        "FreshBooks OAuth credentials are unavailable or invalid",
                    )
                } else {
                    retry(FailureKind::Transport, "FreshBooks request failed", 0.0)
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
                "FreshBooks OAuth credentials are unavailable or invalid",
            ));
        }
        let request = ProviderHttpRequest::new("GET", format!("{}{suffix}", self.endpoint))
            .header("Accept", "application/json")
            .header("Authorization", format!("Bearer {token}"));
        let mut response = self
            .http
            .send_traced(&request)
            .map_err(|_| retry(FailureKind::Transport, "FreshBooks request failed", 0.0))?;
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
                "FreshBooks OAuth credentials are unavailable or invalid",
            ));
        }
        match status {
            429 => {
                return Err(retry(
                    FailureKind::RateLimit,
                    "FreshBooks rate limited the request",
                    delay,
                ));
            }
            408 | 500.. => {
                return Err(retry(
                    FailureKind::Availability,
                    "FreshBooks is temporarily unavailable",
                    delay,
                ));
            }
            _ => {}
        }
        let body = body.map_err(|error| match error {
            ProviderHttpError::BodyTooLarge(_) => branch(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "FreshBooks response exceeded the configured limit",
            ),
            _ => retry(
                FailureKind::Transport,
                "FreshBooks response was interrupted",
                0.0,
            ),
        })?;
        match status {
            404 if operation == "getInvoice" => Err(Box::new(QueryAttempt::branch(
                "missing",
                Output::default(),
                Receipt::default(),
                None,
            ))),
            404 => Err(branch(
                "missing",
                FailureKind::NotFound,
                "FreshBooks did not find the account",
            )),
            200 => Ok(body),
            _ => Err(Box::new(QueryAttempt::branch(
                "providerRejected",
                Output::default(),
                Receipt::default(),
                Some(Failure::new(
                    FailureKind::ProviderRejection,
                    "freshbooks",
                    operation,
                    format!("FreshBooks rejected HTTP {status}"),
                )),
            ))),
        }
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

fn validate_redirect_uri(endpoint: &str) -> Result<(), ValidationError> {
    if url::Url::parse(endpoint).is_ok_and(|url| {
        url.scheme() == "https"
            && url.query().is_none()
            && url.host().is_some()
            && url.username().is_empty()
            && url.password().is_none()
            && url.fragment().is_none()
    }) {
        Ok(())
    } else {
        Err(ValidationError::new("Invalid FreshBooks redirect URI"))
    }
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
        Some(Failure::new(kind, "freshbooks", operation, message)),
    )
}
/// Read one invoice by its numeric ID.
pub struct GetInvoiceOperation(Arc<Client>);
impl Query for GetInvoiceOperation {
    type Input = GetInvoiceInput;
    type Output = Invoice;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetInvoice::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !invoices::valid_account(&input.account_id) || input.invoice_id <= 0 {
            return rejected(
                "getInvoice",
                "defect",
                FailureKind::Validation,
                "FreshBooks account ID or invoice ID is invalid",
            );
        }
        let path = format!(
            "/accounting/account/{}/invoices/invoices/{}",
            input.account_id, input.invoice_id
        );
        let body = match self.0.request(call, &path, "getInvoice") {
            Ok(body) => body,
            Err(attempt) => return *attempt,
        };
        match invoices::read_invoice(&body, input) {
            Some(result) => QueryAttempt::branch("found", result, Receipt::default(), None),
            None => rejected(
                "getInvoice",
                "invalidResponse",
                FailureKind::Protocol,
                "FreshBooks returned invalid invoice JSON",
            ),
        }
    }
}
/// List up to 100 invoices on a one-based page.
pub struct ListInvoicesOperation(Arc<Client>);
impl Query for ListInvoicesOperation {
    type Input = ListInvoicesInput;
    type Output = InvoicePage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListInvoices::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let page = if input.page == 0 { 1 } else { input.page };
        if !invoices::valid_account(&input.account_id) || !(1..=10000).contains(&page) {
            return rejected(
                "listInvoices",
                "defect",
                FailureKind::Validation,
                "FreshBooks account ID or page is invalid",
            );
        }
        let path = format!(
            "/accounting/account/{}/invoices/invoices?page={page}&per_page=100",
            input.account_id
        );
        let body = match self.0.request(call, &path, "listInvoices") {
            Ok(body) => body,
            Err(attempt) => return *attempt,
        };
        match invoices::read_page(&body, &input.account_id, page) {
            Some(result) => QueryAttempt::branch("listed", result, Receipt::default(), None),
            None => rejected(
                "listInvoices",
                "invalidResponse",
                FailureKind::Protocol,
                "FreshBooks returned invalid invoice page JSON",
            ),
        }
    }
}

/// Bind the GetInvoice query to its configured Dex Step and branch targets.
pub fn new_get_invoice_step<Input>(
    config: QueryStepConfig<Input, GetInvoiceOperation>,
) -> Result<QueryStep<Input, GetInvoiceOperation>, ValidationError> {
    if config.connection.provider != "freshbooks" {
        return Err(ValidationError::new(
            "FreshBooks connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bind the ListInvoices query to its configured Dex Step and branch targets.
pub fn new_list_invoices_step<Input>(
    config: QueryStepConfig<Input, ListInvoicesOperation>,
) -> Result<QueryStep<Input, ListInvoicesOperation>, ValidationError> {
    if config.connection.provider != "freshbooks" {
        return Err(ValidationError::new(
            "FreshBooks connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
