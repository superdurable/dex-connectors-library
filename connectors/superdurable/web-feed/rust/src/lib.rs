// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read public feeds, sitemaps and web pages from durable Dex Query Steps.
use dex_connectors_sdk as sdk;
use std::{
    sync::Arc,
    time::{Duration, SystemTime},
};
mod document;
mod feeds;
mod fetch;
#[allow(dead_code)]
mod generated_definitions;
mod html;
mod models;
mod operations;
mod sitemap;
pub use fetch::{SiteResponse, SiteTransport};
pub use models::*;
pub use operations::*;

/// Limits for a Web Feeds connection. Defaults match the connector manifest.
#[derive(Clone)]
pub struct Config {
    /// Absolute timeout of each GET including its body.
    pub timeout: Duration,
    /// Maximum bytes for complete documents, including decoded gzip content.
    pub max_document_bytes: usize,
    /// Maximum HTML prefix bytes used by discovery and metadata reads.
    pub max_page_bytes: usize,
    /// Printable HTTP User-Agent sent to the public site.
    pub user_agent: String,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            timeout: Duration::from_secs(15),
            max_document_bytes: 10485760,
            max_page_bytes: 1048576,
            user_agent: "Mozilla/5.0 (compatible; DexWebFeed; +https://connectors.superdurable.io)"
                .into(),
        }
    }
}
impl Config {
    fn validate(&self) -> Result<(), sdk::ValidationError> {
        if self.timeout < Duration::from_secs(1)
            || !(1024..=268435456).contains(&self.max_document_bytes)
            || !(1024..=67108864).contains(&self.max_page_bytes)
            || self.user_agent.is_empty()
            || !fetch::safe_header(&self.user_agent, 256)
        {
            return Err(sdk::ValidationError::new(
                "Web Feeds connection settings are outside the supported bounds",
            ));
        }
        Ok(())
    }
}
/// A reusable connection to public HTTP documents. Each redirect and resolved address is checked.
pub struct Client {
    config: Config,
    transport: Arc<dyn SiteTransport>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
}
impl Client {
    /// Bind the built-in public-HTTPS transport with the configured limits.
    pub fn new(config: Config) -> Result<Self, sdk::ValidationError> {
        config.validate()?;
        let transport = Arc::new(fetch::PublicTransport::new(&config));
        Self::with_transport(config, transport, SystemTime::now)
    }
    /// Bind a trusted transport and UTC clock. Production transports must check every DNS answer before dialing.
    pub fn with_transport(
        config: Config,
        transport: Arc<dyn SiteTransport>,
        clock: impl Fn() -> SystemTime + Send + Sync + 'static,
    ) -> Result<Self, sdk::ValidationError> {
        config.validate()?;
        Ok(Self {
            config,
            transport,
            clock: Arc::new(clock),
        })
    }
    /// Bind the named, credential-free Web Feeds connection from a loaded Dex project.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let entry = project
            .connection_configuration(&sdk::projectconfig::ConnectionKey::new("web-feed", name))
            .ok_or("Web Feeds connection is missing")?;
        if entry.provider != "web-feed" {
            return Err("Unexpected connection provider".into());
        }
        let mut config = Config::default();
        for (key, value) in entry.configuration.to_json_object()? {
            match key.as_str() {
                "timeout" => {
                    config.timeout = Duration::from_nanos(value.as_u64().ok_or("Invalid timeout")?)
                }
                "maxDocumentBytes" => {
                    config.max_document_bytes =
                        usize::try_from(value.as_u64().ok_or("Invalid document limit")?)?
                }
                "maxPageBytes" => {
                    config.max_page_bytes =
                        usize::try_from(value.as_u64().ok_or("Invalid page limit")?)?
                }
                "userAgent" => {
                    config.user_agent = value.as_str().ok_or("Invalid User-Agent")?.into()
                }
                _ => return Err("Unknown Web Feeds connection setting".into()),
            }
        }
        Ok(Self::new(config)?)
    }
}
