// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Credentials, credentials::project_credentials};
use dex_connectors_sdk::{
    Call, CredentialProvider, Failure, FailureKind, QueryAttempt, Receipt, ValidationError,
    is_reauthorization_required,
    oauthtoken::ManifestCredentialRefreshDriver,
    projectconfig::{ConnectionKey, LoadedProject},
    providerhttp::{
        self, AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
    },
    resolve_credential,
};
use serde_json::Value;
use std::{
    collections::HashSet,
    error::Error,
    sync::Arc,
    time::{Duration, SystemTime},
};

pub(crate) const ID: &str = "microsoft-todo";
pub(crate) const PROVIDER: &str = "microsoft";
const BASE: &str = "https://graph.microsoft.com";
const ROOT: &str = "/v1.0";
const MAX_PAGES: usize = 20;
const MAX_ITEMS: usize = 2000;

#[derive(Default)]
/// Maximum bytes retained for one Graph provider response.
pub struct Config {
    /// Maximum body bytes. Zero selects the manifest default.
    pub max_response_bytes: usize,
}

/// Microsoft To Do client with bounded collection reads and credential resolution per query.
pub struct Client {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    requests: ProviderHttpClient,
    refresh: ManifestCredentialRefreshDriver<Credentials>,
    limit: usize,
}

impl Client {
    /// Open the selected Dex project connection with the production Graph transport.
    pub fn from_project(project: &LoadedProject, name: &str) -> Result<Self, Box<dyn Error>> {
        let key = ConnectionKey::new(ID, name);
        let selected = project
            .connection_configuration(&key)
            .ok_or("Microsoft To Do connection is missing")?;
        if selected.provider != PROVIDER
            || !matches!(selected.auth_method_id.as_str(), "" | "oauth2")
        {
            return Err("Microsoft To Do connection identity differs".into());
        }
        let mut config = Config::default();
        for (key, value) in selected.configuration.to_json_object()? {
            match (key.as_str(), value) {
                ("maxResponseBytes", Value::Null) => {}
                ("maxResponseBytes", value) if value.as_str() == Some("") => {}
                ("maxResponseBytes", value) => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|bytes| usize::try_from(bytes).ok())
                        .ok_or("Invalid Microsoft To Do response limit")?;
                }
                _ => return Err("Unexpected Microsoft To Do configuration field".into()),
            }
        }
        Ok(Self::new(
            config,
            Arc::new(project_credentials(project, key)?),
        )?)
    }

    /// Construct the client with public HTTPS only for Graph requests and token exchanges.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        Self::with_http_clients(
            config,
            credentials,
            ProviderHttpClient::new(Duration::from_secs(15), AddressPolicy::PublicHttps)?,
            ProviderHttpClient::new(Duration::from_secs(8), AddressPolicy::PublicHttps)?,
        )
    }

    /// Inject Graph and OAuth transports, including synthetic transports for integration tests.
    pub fn with_http_clients(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        requests: ProviderHttpClient,
        tokens: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let auth: Value =
            serde_json::from_str(include_str!("generated_refresh_authorization.json"))
                .expect("generated Microsoft To Do authorization");
        Ok(Self {
            credentials,
            requests,
            refresh: ManifestCredentialRefreshDriver::new(
                "Microsoft",
                &auth,
                tokens,
                Default::default(),
            )?,
            limit: if config.max_response_bytes == 0 {
                1 << 20
            } else {
                config.max_response_bytes
            },
        })
    }

    pub(crate) fn read_one(&self, call: &Call<'_>, path: &str) -> Result<Value, ReadFailure> {
        let credential = self.credential(call)?;
        self.read(&credential, &format!("{BASE}{ROOT}{path}"))
    }

    pub(crate) fn read_collection(
        &self,
        call: &Call<'_>,
        path: &str,
    ) -> Result<Vec<Value>, ReadFailure> {
        let credential = self.credential(call)?;
        let graph_path = format!("{ROOT}{path}");
        let mut target = format!("{BASE}{graph_path}");
        let mut seen = HashSet::new();
        let mut entries = Vec::new();
        for _ in 0..MAX_PAGES {
            if !seen.insert(target.clone()) {
                return Err(ReadFailure::malformed());
            }
            let mut envelope = self.read(&credential, &target)?;
            let next = match &envelope["@odata.nextLink"] {
                Value::Null => "",
                Value::String(link) => link,
                _ => return Err(ReadFailure::malformed()),
            }
            .to_owned();
            let Value::Array(items) = envelope["value"].take() else {
                return Err(ReadFailure::malformed());
            };
            if entries.len() + items.len() > MAX_ITEMS {
                return Err(ReadFailure::too_large());
            }
            entries.extend(items);
            if next.is_empty() {
                return Ok(entries);
            }
            let parsed = url::Url::parse(&next).map_err(|_| ReadFailure::malformed())?;
            if !next.starts_with(&format!("{BASE}/"))
                || next.contains('#')
                || parsed.path() != graph_path
            {
                return Err(ReadFailure::malformed());
            }
            target = next;
        }
        Err(ReadFailure::too_large())
    }

    fn credential(&self, call: &Call<'_>) -> Result<Credentials, ReadFailure> {
        let credential = resolve_credential(self.credentials.as_ref(), call, &self.refresh)
            .map_err(|error| {
                if is_reauthorization_required(error.as_ref()) {
                    ReadFailure::auth()
                } else {
                    ReadFailure::transport()
                }
            })?;
        if !providerhttp::is_header_safe_credential(credential.access_token.reveal()) {
            return Err(ReadFailure::auth());
        }
        Ok(credential)
    }

    fn read(&self, credentials: &Credentials, target: &str) -> Result<Value, ReadFailure> {
        let request = ProviderHttpRequest::new("GET", target)
            .header(
                "Authorization",
                format!("Bearer {}", credentials.access_token.reveal()),
            )
            .header("Accept", "application/json");
        let mut response = self
            .requests
            .send_traced(&request)
            .map_err(|_| ReadFailure::transport())?;
        let status = response.status();
        if matches!(status, 408 | 429 | 500..) {
            let delay = providerhttp::parse_retry_after(
                response.headers().get("Retry-After").unwrap_or_default(),
                SystemTime::now(),
            );
            return Err(ReadFailure {
                branch: "",
                kind: FailureKind::Availability,
                delay,
            });
        }
        if status == 404 {
            return Err(ReadFailure::new("notFound", FailureKind::NotFound));
        }
        if status != 200 {
            return Err(ReadFailure::new(
                "providerRejected",
                FailureKind::ProviderRejection,
            ));
        }
        let body =
            providerhttp::read_bounded_body(&mut response, self.limit).map_err(
                |error| match error {
                    ProviderHttpError::BodyTooLarge(_) => ReadFailure::too_large(),
                    _ => ReadFailure::transport(),
                },
            )?;
        let value: Value = serde_json::from_slice(&body).map_err(|_| ReadFailure::malformed())?;
        if !value.is_object() || credentials.reflects(&value) {
            return Err(ReadFailure::malformed());
        }
        Ok(value)
    }
}

pub(crate) struct ReadFailure {
    branch: &'static str,
    kind: FailureKind,
    delay: f64,
}

impl ReadFailure {
    fn new(branch: &'static str, kind: FailureKind) -> Self {
        Self {
            branch,
            kind,
            delay: 0.0,
        }
    }
    pub(crate) fn invalid_input() -> Self {
        Self::new("defect", FailureKind::Validation)
    }
    pub(crate) fn malformed() -> Self {
        Self::new("invalidResponse", FailureKind::Protocol)
    }
    fn too_large() -> Self {
        Self::new("invalidResponse", FailureKind::ResponseTooLarge)
    }
    fn auth() -> Self {
        Self::new("defect", FailureKind::Authentication)
    }
    fn transport() -> Self {
        Self::new("", FailureKind::Transport)
    }

    pub(crate) fn attempt<O: Default>(self, operation: &str) -> QueryAttempt<O> {
        let failure = Failure::new(
            self.kind,
            ID,
            operation,
            "Microsoft To Do request did not complete",
        );
        if self.branch.is_empty() {
            return QueryAttempt::retry(failure, self.delay);
        }
        let branch = if self.branch == "notFound" && operation == "listTaskLists" {
            "providerRejected"
        } else {
            self.branch
        };
        QueryAttempt::branch(branch, O::default(), Receipt::default(), Some(failure))
    }
}
