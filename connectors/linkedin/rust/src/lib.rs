// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! LinkedIn OpenID Connect member profile queries and change notifications.
mod credentials;
#[rustfmt::skip]
mod generated_definitions;
mod picture;
mod profile;
mod profile_events;
mod profile_trigger;
mod query;
#[rustfmt::skip]
mod generated_trigger_bindings;
pub use credentials::{Credentials, project_credentials};
pub use generated_trigger_bindings::{
    ProfileChangedTrigger, define_profile_changed_trigger_binding,
};
pub use profile::ProfileClaims;
pub use profile_events::{ProfileChangedEvent, ProfileChangedTriggerConfiguration};
pub use profile_trigger::{
    ProjectProfileChangedRoute, ProjectProfileTriggerRunner, new_profile_changed_trigger,
    new_project_profile_changed_trigger, new_project_profile_trigger_runner,
};
pub use query::*;

use dex_connectors_sdk as sdk;
use sdk::oauthtoken::ManifestCredentialRefreshDriver;
use sdk::providerhttp::{self, AddressPolicy, ProviderHttpClient};
use sdk::{CredentialProvider, ValidationError};
use std::sync::Arc;
use std::time::Duration;

/// Endpoint, per-request timeout and maximum body size for LinkedIn UserInfo.
pub struct Config {
    /// Absolute UserInfo URL. Blank selects the documented LinkedIn endpoint.
    pub user_info_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Delay between member profile polls. Defaults to fifteen minutes and must be at least one minute.
    pub poll_interval: Duration,
    /// Maximum bytes in a successful response. Defaults to 1 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            user_info_url: "https://api.linkedin.com/v2/userinfo".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1 << 20,
            poll_interval: Duration::from_secs(900),
        }
    }
}
/// A validated LinkedIn API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    poll_interval: Duration,
    poll_quota: profile_trigger::PollQuota,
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
        let key = sdk::projectconfig::ConnectionKey::new("linkedin", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("LinkedIn connection is missing")?;
        if entry.provider != "linkedin" {
            return Err("LinkedIn project connection provider differs".into());
        }
        let mut config = Config::default();
        let settings = entry.configuration.to_json_object()?;
        for (name, value) in settings {
            match name.as_str() {
                "pollInterval" | "userInfoUrl" | "timeout" | "maxResponseBytes"
                    if value.as_str() == Some("") => {}
                "userInfoUrl" => {
                    config.user_info_url = value
                        .as_str()
                        .ok_or("invalid LinkedIn API URL setting")?
                        .into()
                }
                "pollInterval" => {
                    config.poll_interval = Duration::from_nanos(
                        value.as_u64().ok_or("invalid LinkedIn poll interval")?,
                    );
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid LinkedIn timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid LinkedIn response size setting")?
                }
                _ => return Err("unknown LinkedIn setting".into()),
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
        if config.user_info_url.is_empty() {
            config.user_info_url = defaults.user_info_url
        }
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes
        }
        let policy = if config
            .user_info_url
            .get(..7)
            .is_some_and(|scheme| scheme.eq_ignore_ascii_case("http://"))
        {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_http_client(config, credentials, http)
    }
    /// Bind an HTTP client to a configured UserInfo endpoint for queries and polls.
    pub fn with_http_client(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        let endpoint = if config.user_info_url.is_empty() {
            defaults.user_info_url
        } else {
            config.user_info_url
        };
        providerhttp::validate_base_url(&endpoint)?;
        let url = url::Url::parse(&endpoint)
            .map_err(|_| ValidationError::new("Invalid LinkedIn UserInfo URL"))?;
        let loopback = match url.host() {
            Some(url::Host::Domain(name)) => name.eq_ignore_ascii_case("localhost"),
            Some(url::Host::Ipv4(ip)) => ip.is_loopback(),
            Some(url::Host::Ipv6(ip)) => ip.is_loopback(),
            None => false,
        };
        if !(url.scheme() == "https" || url.scheme() == "http" && loopback) {
            return Err(ValidationError::new(
                "LinkedIn requires HTTPS outside loopback",
            ));
        }
        let max_response_bytes = if config.max_response_bytes == 0 {
            defaults.max_response_bytes
        } else {
            config.max_response_bytes
        };
        let poll_interval = if config.poll_interval.is_zero() {
            defaults.poll_interval
        } else {
            config.poll_interval
        };
        if poll_interval < Duration::from_secs(60) {
            return Err(ValidationError::new(
                "LinkedIn poll interval must be at least one minute",
            ));
        }
        let declaration: serde_json::Value =
            serde_json::from_str(include_str!("generated_refresh_authorization.json"))
                .expect("generated LinkedIn authorization");
        let refresh = ManifestCredentialRefreshDriver::new(
            "LinkedIn",
            &declaration,
            http.clone(),
            Default::default(),
        )?;
        Ok(Self {
            endpoint,
            poll_interval,
            poll_quota: Default::default(),
            max_response_bytes,
            credentials,
            http,
            refresh,
        })
    }
}
