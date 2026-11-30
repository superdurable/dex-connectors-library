// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Manage Elasticsearch documents and indices through Dex Steps.
#[rustfmt::skip]
mod generated_definitions;
mod create_document;
pub use create_document::*;
mod models;
mod operations;
mod wire;
pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{self, AddressPolicy, ProviderHttpClient};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Private HTTP Basic credentials resolved for the current Dex call.
#[derive(Clone)]
pub struct Credentials {
    /// Internal Elasticsearch username.
    pub username: String,
    /// Password used only for HTTP Basic authentication.
    pub password: SecretString,
}
/// Connection settings for the Elasticsearch REST API.
pub struct Config {
    /// REST endpoint of the selected cluster.
    pub cluster_url: String,
    /// Maximum document body in bytes. Zero selects 1 MiB.
    pub max_document_bytes: usize,
    /// Per-request timeout. Zero selects fifteen seconds.
    pub timeout: Duration,
    /// Maximum response body size in bytes. Zero selects 4 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            cluster_url: String::new(),
            max_document_bytes: 1048576,
            timeout: Duration::from_secs(15),
            max_response_bytes: 4194304,
        }
    }
}
impl Config {
    fn validate(mut self) -> Result<Self, ValidationError> {
        let defaults = Self::default();
        self.cluster_url = providerhttp::validate_base_url(&self.cluster_url)?;
        if self.max_document_bytes == 0 {
            self.max_document_bytes = defaults.max_document_bytes;
        }
        if self.timeout.is_zero() {
            self.timeout = defaults.timeout;
        }
        if self.max_response_bytes == 0 {
            self.max_response_bytes = defaults.max_response_bytes;
        }
        Ok(self)
    }
}
/// A project-scoped API client with reusable HTTP connections and per-call credentials.
pub struct Client {
    config: Config,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    public_http: ProviderHttpClient,
    local_http: ProviderHttpClient,
}
impl Client {
    /// Validate settings and use the SDK transport for public HTTPS and explicit loopback HTTP URLs.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let config = config.validate()?;
        let public_http = ProviderHttpClient::new(config.timeout, AddressPolicy::PublicHttps)?;
        let local_http =
            ProviderHttpClient::new(config.timeout, AddressPolicy::PrivateNetworkHttp)?;
        Ok(Self {
            config,
            credentials,
            public_http,
            local_http,
        })
    }
    /// Bind a custom HTTP client for both public and loopback requests.
    pub fn with_http_client(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        Ok(Self {
            config: config.validate()?,
            credentials,
            public_http: http.clone(),
            local_http: http,
        })
    }
    /// Load the named Elasticsearch connection and resolve its current credentials on each dispatch.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("elasticsearch", name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("missing Elasticsearch connection")?;
        if entry.provider != "elasticsearch" {
            return Err("unexpected Elasticsearch provider".into());
        }
        let mut config = Config::default();
        for (field, value) in entry.configuration.to_json_object()? {
            match field.as_str() {
                "timeout" | "maxResponseBytes" | "maxDocumentBytes"
                    if value.as_str() == Some("") => {}
                "clusterUrl" => {
                    config.cluster_url = value.as_str().ok_or("invalid cluster URL")?.into()
                }
                "maxDocumentBytes" => {
                    config.max_document_bytes =
                        value.as_u64().ok_or("invalid document limit")?.try_into()?
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(value.as_u64().ok_or("invalid timeout")?)
                }
                "maxResponseBytes" => {
                    config.max_response_bytes =
                        value.as_u64().ok_or("invalid response limit")?.try_into()?
                }
                _ => return Err("unknown Elasticsearch configuration field".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("invalid Elasticsearch credential fields".into());
                }
                Ok(Credentials {
                    username: fields
                        .get("username")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("missing username")?
                        .into(),
                    password: SecretString::new(
                        fields
                            .get("password")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("missing password")?,
                    ),
                })
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(provider))?)
    }
    /// Bind the UpdateDocument operation to this connection.
    pub fn update_document(self: &Arc<Self>) -> UpdateDocumentOperation {
        UpdateDocumentOperation(self.clone())
    }
    /// Bind the CreateDocument operation to this connection.
    pub fn create_document(self: &Arc<Self>) -> CreateDocumentOperation {
        CreateDocumentOperation(self.clone())
    }
    /// Bind the IndexDocument operation to this connection.
    pub fn index_document(self: &Arc<Self>) -> IndexDocumentOperation {
        IndexDocumentOperation(self.clone())
    }
    /// Bind the DeleteDocument operation to this connection.
    pub fn delete_document(self: &Arc<Self>) -> DeleteDocumentOperation {
        DeleteDocumentOperation(self.clone())
    }
    /// Bind the GetDocument operation to this connection.
    pub fn get_document(self: &Arc<Self>) -> GetDocumentOperation {
        GetDocumentOperation(self.clone())
    }
    /// Bind the SearchDocuments operation to this connection.
    pub fn search_documents(self: &Arc<Self>) -> SearchDocumentsOperation {
        SearchDocumentsOperation(self.clone())
    }
    /// Bind the CreateIndex operation to this connection.
    pub fn create_index(self: &Arc<Self>) -> CreateIndexOperation {
        CreateIndexOperation(self.clone())
    }
    /// Bind the DeleteIndex operation to this connection.
    pub fn delete_index(self: &Arc<Self>) -> DeleteIndexOperation {
        DeleteIndexOperation(self.clone())
    }
    /// Bind the GetIndex operation to this connection.
    pub fn get_index(self: &Arc<Self>) -> GetIndexOperation {
        GetIndexOperation(self.clone())
    }
    /// Bind the ListIndices operation to this connection.
    pub fn list_indices(self: &Arc<Self>) -> ListIndicesOperation {
        ListIndicesOperation(self.clone())
    }
}
