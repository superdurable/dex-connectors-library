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

/// SQL Server transport encryption and server certificate policy.
#[derive(Clone, Copy, Default, Eq, PartialEq)]
pub enum Encryption {
    /// Require full-session encryption and validate the server certificate.
    #[default]
    Mandatory,
    /// Establish and verify TLS before the TDS handshake.
    Strict,
    /// Encrypt traffic while accepting the presented server certificate.
    TrustServerCertificate,
    /// Allow plaintext on a loopback connection.
    Disable,
}

impl Encryption {
    /// Parse an encryption mode accepted by the connector manifest.
    pub fn parse(value: &str) -> Result<Self, ValidationError> {
        match value {
            "mandatory" => Ok(Self::Mandatory),
            "strict" => Ok(Self::Strict),
            "trust-server-certificate" => Ok(Self::TrustServerCertificate),
            "disable" => Ok(Self::Disable),
            _ => Err(ValidationError::new("Invalid SQL Server encrypt setting")),
        }
    }
}

/// Non-secret settings for a SQL Server role and database.
pub struct Config {
    /// One SQL Server DNS name or IP address without the port or instance name.
    pub host: String,
    /// TCP port. Zero selects 1433.
    pub port: u16,
    /// SQL Server database name.
    pub database: String,
    /// SQL Server login role name.
    pub user: String,
    /// TLS policy. The default is mandatory.
    pub encrypt: Encryption,
    /// Connection, TLS and authentication deadline. Zero selects ten seconds.
    pub connect_timeout: Duration,
    /// Per-statement SQL Server timeout. Zero selects five seconds. The minimum is 1ms.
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
            port: 1433,
            database: String::new(),
            user: String::new(),
            encrypt: Encryption::Mandatory,
            connect_timeout: Duration::from_secs(10),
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
        validate_host(&config.host)?;
        for name in [&config.database, &config.user] {
            if name.trim().is_empty()
                || name.encode_utf16().count() > 128
                || name.chars().any(char::is_control)
            {
                return Err(ValidationError::new(
                    "SQL Server database and user must be nonblank and contain no controls",
                ));
            }
        }
        if config.user.contains('\\') {
            return Err(ValidationError::new(
                "SQL Server requires a SQL authentication user",
            ));
        }
        if config.encrypt == Encryption::Disable && !is_loopback(&config.host) {
            return Err(ValidationError::new(
                "SQL Server encrypt disable requires loopback",
            ));
        }
        if config.statement_timeout < Duration::from_millis(1)
            || config.statement_timeout.as_nanos().div_ceil(1_000_000) > i32::MAX as u128
        {
            return Err(ValidationError::new(
                "SQL Server statementTimeout is outside the server's millisecond range",
            ));
        }
        if config.connect_timeout.as_nanos() > i64::MAX as u128
            || config.max_rows > MAXIMUM_ROWS
            || config.max_response_bytes > MAXIMUM_RESPONSE_BYTES
        {
            return Err(ValidationError::new(
                "SQL Server connectTimeout, maxRows, or maxResponseBytes is out of range",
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
        let key = ConnectionKey::new("microsoft-sql-server", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("SQL Server connection configuration is missing")?;
        if entry.provider != "microsoft-sql-server" {
            return Err("SQL Server connection provider differs".into());
        }
        let mut config = Config::default();
        for (field, value) in entry.configuration.to_json_object()? {
            if value.is_null() || value.as_str() == Some("") {
                continue;
            }
            let invalid = || ValidationError::new(format!("Invalid SQL Server {field} setting"));
            match field.as_str() {
                "host" => config.host = value.as_str().ok_or_else(invalid)?.into(),
                "port" => config.port = u16::try_from(value.as_u64().ok_or_else(invalid)?)?,
                "database" => config.database = value.as_str().ok_or_else(invalid)?.into(),
                "user" => config.user = value.as_str().ok_or_else(invalid)?.into(),
                "encrypt" => {
                    config.encrypt = Encryption::parse(value.as_str().ok_or_else(invalid)?)?
                }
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
                    return Err("Invalid SQL Server credential fields".into());
                }
                Ok(Credentials {
                    password: SecretString::new(
                        fields
                            .get("password")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing SQL Server password")?,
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
                "SQL Server connection credentials are unavailable",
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
                "SQL Server connection credentials are temporarily unavailable",
            )),
        }
    }
}

pub(crate) fn is_loopback(host: &str) -> bool {
    host == "localhost"
        || host
            .parse::<IpAddr>()
            .is_ok_and(|address| address.is_loopback())
}

fn validate_host(host: &str) -> Result<(), ValidationError> {
    if host.is_empty()
        || host.len() > 253
        || host
            .chars()
            .any(|character| character.is_control() || character.is_whitespace())
        || host.contains([
            ',', '=', ';', '\\', '\'', '"', '/', '?', '#', '&', '[', ']', '@', '%', '{', '}',
        ])
        || host.contains(':') && host.parse::<IpAddr>().is_err()
    {
        return Err(ValidationError::new(
            "SQL Server host must name one server without a port or instance",
        ));
    }
    Ok(())
}
