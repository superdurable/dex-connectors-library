// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Bounded native MongoDB document queries for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod document_read;
mod models;
mod operations;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Database and result bounds used for both native reads.
pub struct Config {
    /// Database name in the selected connection.
    pub database: String,
    /// Maximum returned documents, default 100 and at most 1000.
    pub max_documents: usize,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            database: String::new(),
            max_documents: 100,
            timeout: Duration::from_secs(15),
            max_response_bytes: 1048576,
        }
    }
}
/// A validated MongoDB API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    config: Config,
    credentials: Arc<dyn CredentialProvider<SecretString>>,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and per-call account credentials.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("mongodb", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("MongoDB connection is missing")?;
        if entry.provider != "mongodb" {
            return Err("MongoDB project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "database" | "timeout" | "maxDocuments" | "maxResponseBytes"
                    if value.as_str() == Some("") => {}
                "database" => {
                    config.database = value
                        .as_str()
                        .ok_or("invalid MongoDB database setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid MongoDB timeout setting")?
                            as u64,
                    )
                }
                "maxDocuments" => {
                    config.max_documents = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid MongoDB document bound")?;
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid MongoDB response size setting")?
                }
                _ => return Err("unknown MongoDB setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid MongoDB credential fields".into());
                }
                fields
                    .get("connection_uri")
                    .and_then(serde_json::Value::as_str)
                    .map(SecretString::new)
                    .ok_or_else(|| "Missing MongoDB URI".into())
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(provider))?)
    }

    /// Validate read bounds and bind a rotating credential source. Zero limits use manifest defaults.
    pub fn new(
        mut config: Config,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout;
        }
        if config.max_documents == 0 {
            config.max_documents = defaults.max_documents;
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        if !valid_name(&config.database, false)
            || config.max_documents > 1000
            || config.max_response_bytes > (16 << 20)
        {
            return Err(ValidationError::new("Invalid MongoDB read settings"));
        }
        Ok(Self {
            config,
            credentials,
        })
    }
    /// Bind the native document find Query.
    pub fn find_documents(self: &Arc<Self>) -> FindDocumentsOperation {
        FindDocumentsOperation(self.clone())
    }
    /// Bind the read-only aggregation Query.
    pub fn aggregate_documents(self: &Arc<Self>) -> AggregateDocumentsOperation {
        AggregateDocumentsOperation(self.clone())
    }
}
fn valid_name(value: &str, collection: bool) -> bool {
    let mut bytes = value.bytes();
    bytes
        .next()
        .is_some_and(|c| c.is_ascii_alphabetic() || c == b'_')
        && bytes
            .all(|c| c.is_ascii_alphanumeric() || c == b'_' || c == b'-' || collection && c == b'.')
}
