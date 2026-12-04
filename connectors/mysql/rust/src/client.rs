// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::failure::DatabaseFailure;
use dex_connectors_sdk::{
    self as sdk, Call, CredentialProvider, FailureKind, SecretString, ValidationError,
    projectconfig::{ConnectionKey, LoadedProject, ProjectConfigError, ProjectCredentialProvider},
};
use std::{net::IpAddr, sync::Arc, time::Duration};

const MAXIMUM_RESPONSE_BYTES: usize = 16 << 20;
const MAXIMUM_ROWS: usize = 100_000;

/// TLS policy for a MySQL connection.
#[derive(Clone, Copy, Default, Eq, PartialEq)]
pub enum SslMode {
    /// Require encrypted transport.
    #[default]
    Require,
    /// Require TLS and verify the certificate chain.
    VerifyCa,
    /// Require TLS and verify the certificate chain and host identity.
    VerifyIdentity,
    /// Use plaintext for a loopback server or a Unix-domain socket.
    Disable,
}

impl SslMode {
    fn parse(value: &str) -> Result<Self, ValidationError> {
        match value {
            "required" => Ok(Self::Require),
            "verify-ca" => Ok(Self::VerifyCa),
            "verify-identity" => Ok(Self::VerifyIdentity),
            "disabled" => Ok(Self::Disable),
            _ => Err(ValidationError::new("Invalid MySQL sslMode")),
        }
    }
}

/// Non-secret settings for a MySQL role and database.
pub struct Config {
    /// A single DNS name, IP address, or absolute Unix-socket path.
    pub host: String,
    /// TCP or Unix socket port. Zero selects 3306.
    pub port: u16,
    /// MySQL database name.
    pub database: String,
    /// MySQL login role name.
    pub user: String,
    /// TLS policy. The default is required.
    pub ssl_mode: SslMode,
    /// Connection, TLS and authentication deadline. Zero selects five seconds.
    pub connect_timeout: Duration,
    /// Per-statement MySQL timeout. Zero selects five seconds. The minimum is 1ms.
    pub statement_timeout: Duration,
    /// Maximum returned row count, up to 100,000. Zero selects 1,000.
    pub max_rows: usize,
    /// Maximum JSON row bytes, up to 16 MiB. Zero selects 1 MiB.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            host: String::new(),
            port: 3306,
            database: String::new(),
            user: String::new(),
            ssl_mode: SslMode::Require,
            connect_timeout: Duration::from_secs(5),
            statement_timeout: Duration::from_secs(5),
            max_rows: 1000,
            max_response_bytes: 1 << 20,
        }
    }
}

/// Password resolved for an operation. Keep it outside Flow input and state.
#[derive(Clone)]
pub struct Credentials {
    /// Secret password for the configured login role.
    pub password: SecretString,
}

/// Binds non-secret settings to a credential provider, opening a fresh session per operation.
pub struct Client {
    pub(crate) config: Config,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
}

impl Client {
    /// Validate settings and bind a credential provider without opening a connection.
    ///
    /// Returns a validation error for an invalid or incomplete configuration.
    pub fn new(
        mut config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        if config.port == 0 {
            config.port = defaults.port;
        }
        if config.connect_timeout.is_zero() {
            config.connect_timeout = defaults.connect_timeout;
        }
        if config.statement_timeout.is_zero() {
            config.statement_timeout = defaults.statement_timeout;
        }
        if config.max_rows == 0 {
            config.max_rows = defaults.max_rows;
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        if config.host.is_empty()
            || config.host.trim() != config.host
            || config.host.contains([',', '"', '\'', ' ', '\\'])
            || config.host.contains("://")
            || config.host.chars().any(char::is_control)
        {
            return Err(ValidationError::new(
                "MySQL host must name one server or socket path",
            ));
        }
        for name in [&config.database, &config.user] {
            if name.trim().is_empty() || name.chars().any(char::is_control) {
                return Err(ValidationError::new(
                    "MySQL database and user must be nonblank and contain no controls",
                ));
            }
        }
        if config.ssl_mode == SslMode::Disable
            && !config.host.starts_with('/')
            && config.host != "localhost"
            && !config
                .host
                .parse::<IpAddr>()
                .is_ok_and(|address| address.is_loopback())
        {
            return Err(ValidationError::new(
                "MySQL sslMode disabled requires loopback or a Unix socket",
            ));
        }
        if config.host.starts_with('/') && config.ssl_mode != SslMode::Disable {
            return Err(ValidationError::new(
                "MySQL Unix sockets require sslMode disabled",
            ));
        }
        if !config.host.starts_with('/')
            && (config
                .host
                .contains(['/', '?', '#', '&', '[', ']', '@', '%'])
                || config.host.contains(':') && config.host.parse::<IpAddr>().is_err())
        {
            return Err(ValidationError::new(
                "MySQL host must name one server without a port",
            ));
        }
        if config.statement_timeout < Duration::from_millis(1)
            || config.statement_timeout.as_nanos().div_ceil(1_000_000) > i32::MAX as u128
        {
            return Err(ValidationError::new(
                "MySQL statementTimeout is outside the server's millisecond range",
            ));
        }
        if config.connect_timeout.as_nanos() > i64::MAX as u128
            || config.max_rows > MAXIMUM_ROWS
            || config.max_response_bytes > MAXIMUM_RESPONSE_BYTES
        {
            return Err(ValidationError::new(
                "MySQL connectTimeout, maxRows, or maxResponseBytes is out of range",
            ));
        }
        Ok(Self {
            config,
            credentials,
        })
    }

    /// Bind a connection created through Dex Web. The password resolves at call time.
    ///
    /// Returns an error for missing or invalid configuration.
    pub fn from_project(
        project: &LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = ConnectionKey::new("mysql", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("MySQL connection configuration is missing")?;
        if entry.provider != "mysql" {
            return Err("MySQL connection provider differs".into());
        }
        let mut config = Config::default();
        for (field, value) in entry.configuration.to_json_object()? {
            if value.is_null() || value.as_str() == Some("") {
                continue;
            }
            let invalid = || ValidationError::new(format!("Invalid MySQL {field} setting"));
            match field.as_str() {
                "host" => config.host = value.as_str().ok_or_else(invalid)?.into(),
                "port" => config.port = u16::try_from(value.as_u64().ok_or_else(invalid)?)?,
                "database" => config.database = value.as_str().ok_or_else(invalid)?.into(),
                "user" => config.user = value.as_str().ok_or_else(invalid)?.into(),
                "sslMode" => config.ssl_mode = SslMode::parse(value.as_str().ok_or_else(invalid)?)?,
                "connectTimeout" | "statementTimeout" => {
                    let timeout = Duration::from_nanos(value.as_u64().ok_or_else(invalid)?);
                    if field == "connectTimeout" {
                        config.connect_timeout = timeout;
                    } else {
                        config.statement_timeout = timeout;
                    }
                }
                "maxRows" => {
                    config.max_rows = usize::try_from(value.as_u64().ok_or_else(invalid)?)?
                }
                "maxResponseBytes" => {
                    config.max_response_bytes =
                        usize::try_from(value.as_u64().ok_or_else(invalid)?)?;
                }
                _ => return Err(invalid().into()),
            }
        }
        let credentials = ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid MySQL credential fields".into());
                }
                Ok(Credentials {
                    password: SecretString::new(
                        fields
                            .get("password")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing MySQL password")?,
                    ),
                })
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(credentials))?)
    }

    pub(crate) fn password(&self, call: &Call<'_>) -> Result<Credentials, DatabaseFailure> {
        let unavailable = || {
            DatabaseFailure::defect(
                FailureKind::Authentication,
                "MySQL connection credentials are unavailable",
            )
        };
        match self.credentials.resolve(call) {
            Ok(credentials) if !credentials.password.reveal().is_empty() => Ok(credentials),
            Ok(_) => Err(unavailable()),
            Err(error)
                if sdk::is_reauthorization_required(error.as_ref())
                    || matches!(
                        error.downcast_ref::<ProjectConfigError>(),
                        Some(
                            ProjectConfigError::ObjectNotFound
                                | ProjectConfigError::Invalid(_)
                                | ProjectConfigError::ConnectionNotSelected
                                | ProjectConfigError::BrokerRejected(_)
                        )
                    ) =>
            {
                Err(unavailable())
            }
            Err(_) => Err(DatabaseFailure::retry(
                FailureKind::Availability,
                "MySQL connection credentials are temporarily unavailable",
            )),
        }
    }
}
