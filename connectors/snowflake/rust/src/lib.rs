// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Snowflake SQL API operations for Dex Flows.

mod bindings;
mod cancellation;
mod credentials;
mod result;
mod result_partition;
mod result_values;
mod submission;
#[rustfmt::skip]
mod generated_definitions;

pub use bindings::{StatementParameter, TypedParameter};
pub use cancellation::*;
pub use credentials::Credentials;
pub use result::*;
pub use submission::*;

use dex_connectors_sdk as sdk;
use sdk::projectconfig::{
    ConnectionKey, LoadedProject, ProjectConfigError, ProjectCredentialProvider,
};
use sdk::providerhttp::{
    AddressPolicy, ProviderHttpClient, ProviderHttpRequest, ProviderHttpResponse,
};
use sdk::{Call, CredentialProvider, FailureKind, ValidationError};
use std::{
    sync::Arc,
    time::{Duration, SystemTime},
};

/// Snowflake account and SQL API settings.
#[derive(Default)]
pub struct Config {
    /// Account name or locator, with optional PrivateLink suffix.
    pub account_identifier: String,
    /// Warehouse override. Blank uses the user's default.
    pub warehouse: String,
    /// Role override. Blank uses the user's default.
    pub role: String,
    /// Default database for unqualified names.
    pub database: String,
    /// Default schema for unqualified names.
    pub schema: String,
    /// Snowflake statement timeout in seconds. Zero uses the manifest default.
    pub statement_timeout_seconds: u32,
    /// Maximum retained rows per partition. Zero uses the manifest default.
    pub max_rows: usize,
    /// Maximum encoded result row bytes. Zero uses the manifest default.
    pub max_response_bytes: usize,
}

/// Client binding with call-time credentials and an account-scoped endpoint.
pub struct Client {
    config: Config,
    endpoint: String,
    jwt_account: String,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
}

impl Client {
    /// Bind a connection in a Dex project using a redirect-safe HTTPS transport.
    pub fn from_project(
        project: &LoadedProject,
        name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let http = ProviderHttpClient::new(Duration::from_secs(20), AddressPolicy::PublicHttps)?;
        Self::from_project_with_transport(project, name, http)
    }

    /// Bind project settings with an injected transport, typically for replay tests.
    pub fn from_project_with_transport(
        project: &LoadedProject,
        name: &str,
        http: ProviderHttpClient,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = ConnectionKey::new("snowflake", name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Snowflake connection is missing")?;
        if entry.provider != "snowflake" {
            return Err("Snowflake project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            let text = || {
                value
                    .as_str()
                    .map(str::to_owned)
                    .ok_or("invalid Snowflake configuration text")
            };
            let integer = || {
                value
                    .as_u64()
                    .ok_or("invalid Snowflake configuration number")
            };
            match name.as_str() {
                "accountIdentifier" => config.account_identifier = text()?,
                "warehouse" => config.warehouse = text()?,
                "role" => config.role = text()?,
                "database" => config.database = text()?,
                "schema" => config.schema = text()?,
                "statementTimeoutSeconds" => {
                    config.statement_timeout_seconds = u32::try_from(integer()?)?
                }
                "maxRows" => config.max_rows = usize::try_from(integer()?)?,
                "maxResponseBytes" => config.max_response_bytes = usize::try_from(integer()?)?,
                _ => return Err("unknown Snowflake setting".into()),
            }
        }
        let credentials = ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| Credentials::decode(fields).map_err(|error| error.to_string())),
            None,
        )?;
        Ok(Self::with_http_client(config, Arc::new(credentials), http)?)
    }

    /// Construct a validated client without network access.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let http = ProviderHttpClient::new(Duration::from_secs(20), AddressPolicy::PublicHttps)?;
        Self::with_http_client(config, credentials, http)
    }

    /// Construct a client using the supplied HTTP transport and account settings.
    pub fn with_http_client(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let (endpoint, jwt_account) = account_endpoint(&config.account_identifier)?;
        if config.statement_timeout_seconds > 604800
            || config.max_rows > 100000
            || config.max_response_bytes > 16 << 20
        {
            return Err(ValidationError::new(
                "Snowflake configuration limit is out of range",
            ));
        }
        for identifier in [
            &config.database,
            &config.schema,
            &config.role,
            &config.warehouse,
        ] {
            if !identifier.is_empty() && !credentials::valid_identifier(identifier) {
                return Err(ValidationError::new("invalid Snowflake SQL context"));
            }
        }
        Ok(Self {
            config,
            endpoint,
            jwt_account,
            credentials,
            http,
        })
    }

    /// Bind asynchronous submission of a parameterized SQL statement.
    pub fn submit_statement(self: &Arc<Self>) -> SubmitStatementOperation {
        SubmitStatementOperation(self.clone())
    }

    /// Bind one read of a statement status or result partition.
    pub fn get_statement_result(self: &Arc<Self>) -> GetStatementResultOperation {
        GetStatementResultOperation(self.clone())
    }

    /// Bind cancellation of a previously submitted statement.
    pub fn cancel_statement(self: &Arc<Self>) -> CancelStatementOperation {
        CancelStatementOperation(self.clone())
    }

    fn send(
        &self,
        call: &Call<'_>,
        method: &str,
        path: &str,
        body: Option<Vec<u8>>,
    ) -> Result<ProviderHttpResponse, FailureKind> {
        let credentials = self.credentials.resolve(call).map_err(|error| {
            if let Some(error) = error.downcast_ref::<ProjectConfigError>() {
                return if error.is_retryable() {
                    FailureKind::Availability
                } else {
                    FailureKind::Authentication
                };
            }
            if error.is::<ValidationError>() || error.is::<sdk::ReauthorizationRequiredError>() {
                return FailureKind::Authentication;
            }
            FailureKind::Availability
        })?;
        let (token, token_type) = credentials
            .authorization(&self.jwt_account, SystemTime::now())
            .map_err(|_| FailureKind::Authentication)?;
        let mut request = ProviderHttpRequest::new(method, format!("{}{path}", self.endpoint))
            .header("Accept", "application/json")
            .header("Authorization", format!("Bearer {}", token.reveal()))
            .header("X-Snowflake-Authorization-Token-Type", token_type)
            .header("User-Agent", "dex-snowflake-connector/1.0");
        if let Some(body) = body {
            request = request
                .header("Content-Type", "application/json")
                .body(body);
        }
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Transport)
    }
}

fn account_endpoint(identifier: &str) -> Result<(String, String), ValidationError> {
    use std::sync::LazyLock;
    static ACCOUNT: LazyLock<regex::Regex> = LazyLock::new(|| {
        regex::Regex::new(r"^(?:[a-z][a-z0-9]*-[a-z][a-z0-9_]*|[a-z][a-z0-9]*(?:\.[a-z0-9]+(?:-[a-z0-9]+)*){0,2})$").expect("account pattern")
    });
    let identifier = identifier.to_ascii_lowercase();
    let account = identifier
        .strip_suffix(".privatelink")
        .unwrap_or(&identifier);
    let host = format!("{identifier}.snowflakecomputing.com");
    if host.len() > 253
        || identifier.contains("snowflakecomputing.com")
        || !ACCOUNT.is_match(account)
    {
        return Err(ValidationError::new("invalid Snowflake account identifier"));
    }
    let jwt_account = account
        .split('.')
        .next()
        .unwrap_or_default()
        .to_ascii_uppercase();
    Ok((format!("https://{host}"), jwt_account))
}
