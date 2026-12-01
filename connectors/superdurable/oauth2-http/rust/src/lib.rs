// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! OAuth 2.0 HTTP operations for Dex Flows.

mod config;
mod credentials;
mod exchange;
#[rustfmt::skip]
mod generated_definitions;
mod post_non_idempotent;
mod request;
mod send_request;

pub use config::Config;
pub use credentials::{Credentials, project_credentials};
pub use exchange::SendRequestOutput;
pub use post_non_idempotent::{PostNonIdempotentOperation, new_post_non_idempotent_step};
pub use request::{PostNonIdempotentInput, SendRequestInput};
pub use send_request::{SendRequestOperation, new_send_request_step};

use dex_connectors_sdk as sdk;
use sdk::oauthtoken::ManifestCredentialRefreshDriver;
use sdk::projectconfig::{ConnectionKey, LoadedProject, ProjectConfigError};
use sdk::providerhttp::{
    AddressPolicy, AddressRefusal, ProviderHttpClient, ProviderHttpError, ProviderTransportError,
};
use sdk::{Call, CredentialProvider, ValidationError};
use std::error::Error;
use std::sync::Arc;
use std::time::{Duration, Instant};
use url::Url;

const PROVIDER: &str = "oauth2-http";
const OPERATION_TIMEOUT: Duration = Duration::from_secs(25);

/// An immutable connection shared by its OAuth API operations.
pub struct Client {
    api_base: Url,
    max_body_bytes: usize,
    transport: ProviderHttpClient,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    refresh: ManifestCredentialRefreshDriver<Credentials>,
}

impl Client {
    /// Load the named project's settings and bind a renewable project credential provider.
    pub fn from_project(
        project: &LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn Error>> {
        let entry = project
            .connection_configuration(&ConnectionKey::new(PROVIDER, connection_name))
            .ok_or("OAuth HTTP project connection is missing")?;
        if entry.provider != PROVIDER {
            return Err("OAuth HTTP project connection provider differs".into());
        }
        let config = Config::from_settings(entry.configuration.to_json_object()?)?;
        Ok(Self::new(
            config,
            Arc::new(project_credentials(project, connection_name)?),
        )?)
    }

    /// Construct a redirect-safe client with the SDK's private-network HTTP address policy.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let config = config.validate()?;
        let transport = ProviderHttpClient::new(config.timeout, AddressPolicy::PrivateNetworkHttp)?;
        Self::bind(config, credentials, transport)
    }

    /// Bind a trusted supplied transport, such as an in-process provider fixture.
    ///
    /// A supplied SDK network client must use the connection's private-network HTTP policy.
    pub fn with_http_client(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        transport: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        if transport
            .address_policy()
            .is_some_and(|policy| policy != AddressPolicy::PrivateNetworkHttp)
        {
            return Err(ValidationError::new(
                "OAuth HTTP requires the private-network HTTP address policy",
            ));
        }
        Self::bind(config.validate()?, credentials, transport)
    }

    /// Bind the repeat-safe API request to this client.
    pub fn send_request(self: &Arc<Self>) -> SendRequestOperation {
        SendRequestOperation(self.clone())
    }

    /// Bind the POST operation that permits only one possibly effective send.
    pub fn post_non_idempotent(self: &Arc<Self>) -> PostNonIdempotentOperation {
        PostNonIdempotentOperation(self.clone())
    }

    fn plan_post<'a>(
        &self,
        input: &'a PostNonIdempotentInput,
    ) -> Result<request::RequestPlan<'a>, ValidationError> {
        request::RequestPlan::from_post(input, &self.api_base, self.max_body_bytes)
    }

    fn bind(
        config: config::ValidatedConfig,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        transport: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let authorization =
            serde_json::from_str(include_str!("generated_refresh_authorization.json"))
                .expect("generated OAuth HTTP authorization");
        let refresh = ManifestCredentialRefreshDriver::new(
            "OAuth 2.0 API",
            &authorization,
            transport.clone(),
            config.settings,
        )?;
        Ok(Self {
            api_base: config.api_base,
            max_body_bytes: config.max_body_bytes,
            transport,
            credentials,
            refresh,
        })
    }

    fn plan<'a>(
        &self,
        input: &'a SendRequestInput,
    ) -> Result<request::RequestPlan<'a>, ValidationError> {
        request::RequestPlan::from_input(input, &self.api_base, self.max_body_bytes)
    }

    fn resolve(&self, call: &Call<'_>) -> Result<Credentials, CredentialProblem> {
        let keys = sdk::resolve_credential(&*self.credentials, call, &self.refresh)
            .map_err(|error| CredentialProblem::classify(error.as_ref()))?;
        if keys.has_usable_access() {
            Ok(keys)
        } else {
            Err(CredentialProblem::Invalid)
        }
    }

    fn renew(&self, call: &Call<'_>) -> Result<Credentials, sdk::CredentialError> {
        sdk::resolve_credential_after_rejection(&*self.credentials, call, &self.refresh)
    }

    fn exchange(
        &self,
        call: &Call<'_>,
        plan: &request::RequestPlan<'_>,
        keys: &Credentials,
        deadline: Instant,
    ) -> Result<exchange::Exchange, ProviderHttpError> {
        let response = self
            .transport
            .send_traced_before(&plan.request(call, keys), deadline)?;
        let status = response.status();
        let headers = response.headers().clone();
        let mut bytes = response.read_prefix(self.max_body_bytes + 1).map_err(|_| {
            ProviderHttpError::Transport(ProviderTransportError {
                provably_not_sent: false,
                status: Some(status),
                headers: Some(headers.clone()),
            })
        })?;
        let truncated = bytes.len() > self.max_body_bytes;
        bytes.truncate(self.max_body_bytes);
        Ok(exchange::Exchange {
            status,
            headers,
            bytes,
            truncated,
        })
    }
}

enum CredentialProblem {
    Refused,
    Reauthorize,
    Invalid,
    Unavailable,
}

impl CredentialProblem {
    fn classify(error: &(dyn Error + 'static)) -> Self {
        if error.is::<AddressRefusal>()
            || matches!(
                error.downcast_ref::<ProviderHttpError>(),
                Some(ProviderHttpError::AddressRefusal(_))
            )
        {
            Self::Refused
        } else if sdk::is_reauthorization_required(error) {
            Self::Reauthorize
        } else if matches!(
            error.downcast_ref::<ProjectConfigError>(),
            Some(
                ProjectConfigError::ObjectNotFound
                    | ProjectConfigError::ConnectionNotSelected
                    | ProjectConfigError::BrokerRejected(_)
                    | ProjectConfigError::Invalid(_)
            )
        ) {
            Self::Invalid
        } else {
            Self::Unavailable
        }
    }
}
