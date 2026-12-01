// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::SecretString;
use dex_connectors_sdk::oauthtoken::ManifestCredential;
use dex_connectors_sdk::projectconfig::{
    ConnectionKey, JsonObject, LoadedProject, ProjectConfigError,
    RefreshingProjectCredentialProvider,
};
use std::sync::Arc;

pub(crate) const API_TOKEN: &str = "api-token";
pub(crate) const OAUTH: &str = "pipedrive-oauth";
const FIELDS: &[&str] = &[
    "api_token",
    "oauth_client_id",
    "oauth_client_secret",
    "access_token",
    "refresh_token",
    "api_domain",
];

/// Private credentials for a selected Pipedrive company.
#[derive(Clone)]
pub enum Credentials {
    /// Personal API token sent to the configured Pipedrive endpoint.
    ApiToken(SecretString),
    /// OAuth application credentials and the company endpoint supplied by Pipedrive.
    OAuth {
        /// Client ID of the OAuth application.
        client_id: String,
        /// Client secret used only for renewal.
        client_secret: SecretString,
        /// Access token sent only to the selected company endpoint.
        access_token: SecretString,
        /// Refresh token used only for renewal.
        refresh_token: SecretString,
        /// Company endpoint issued by OAuth, refreshed if absent.
        api_domain: String,
    },
}

impl Credentials {
    pub(crate) fn token(&self) -> &str {
        match self {
            Self::ApiToken(token) => token.reveal(),
            Self::OAuth { access_token, .. } => access_token.reveal(),
        }
    }

    pub(crate) fn method(&self) -> &'static str {
        match self {
            Self::ApiToken(_) => API_TOKEN,
            Self::OAuth { .. } => OAUTH,
        }
    }
}

impl ManifestCredential for Credentials {
    fn credential_field_names() -> &'static [&'static str] {
        FIELDS
    }

    fn credential_value(&self, name: &str) -> String {
        match (self, name) {
            (Self::ApiToken(token), "api_token") => token.reveal(),
            (Self::OAuth { client_id, .. }, "oauth_client_id") => client_id,
            (Self::OAuth { client_secret, .. }, "oauth_client_secret") => client_secret.reveal(),
            (Self::OAuth { access_token, .. }, "access_token") => access_token.reveal(),
            (Self::OAuth { refresh_token, .. }, "refresh_token") => refresh_token.reveal(),
            (Self::OAuth { api_domain, .. }, "api_domain") => api_domain,
            _ => "",
        }
        .to_owned()
    }

    fn with_credential_value(&self, name: &str, value: String) -> Self {
        let mut updated = self.clone();
        match (&mut updated, name) {
            (Self::ApiToken(token), "api_token") => *token = SecretString::new(value),
            (Self::OAuth { client_id, .. }, "oauth_client_id") => *client_id = value,
            (Self::OAuth { client_secret, .. }, "oauth_client_secret") => {
                *client_secret = SecretString::new(value)
            }
            (Self::OAuth { access_token, .. }, "access_token") => {
                *access_token = SecretString::new(value)
            }
            (Self::OAuth { refresh_token, .. }, "refresh_token") => {
                *refresh_token = SecretString::new(value)
            }
            (Self::OAuth { api_domain, .. }, "api_domain") => *api_domain = value,
            _ => {}
        }
        updated
    }

    fn auth_method_id(&self) -> Option<&str> {
        Some(self.method())
    }
}

pub(crate) fn project_credentials(
    project: &LoadedProject,
    key: ConnectionKey,
    expected_method: &str,
) -> Result<RefreshingProjectCredentialProvider<Credentials>, ProjectConfigError> {
    let expected_method = expected_method.to_owned();
    let decoder = Arc::new(move |fields: &JsonObject| decode_credentials(fields, &expected_method));
    RefreshingProjectCredentialProvider::new(
        project.connections().clone(),
        key,
        decoder.clone(),
        Arc::new(|credentials: &Credentials| {
            let mut fields: JsonObject = FIELDS
                .iter()
                .filter_map(|&name| {
                    let value = credentials.credential_value(name);
                    (!value.is_empty()).then(|| (name.to_owned(), value.into()))
                })
                .collect();
            fields.insert("auth_method".into(), credentials.method().into());
            Ok(fields)
        }),
        Some(decoder),
    )
}

fn decode_credentials(fields: &JsonObject, expected_method: &str) -> Result<Credentials, String> {
    let text = |name| match fields.get(name) {
        None | Some(serde_json::Value::Null) => Ok(""),
        Some(value) => value.as_str().ok_or("invalid Pipedrive credential field"),
    };
    let method = match text("auth_method")? {
        "" if !expected_method.is_empty() => expected_method,
        "" => API_TOKEN,
        method if expected_method.is_empty() || expected_method == method => method,
        _ => return Err("Pipedrive credential method differs from the connection".into()),
    };
    let secret = |name| text(name).map(SecretString::new);
    match method {
        API_TOKEN => Ok(Credentials::ApiToken(secret("api_token")?)),
        OAUTH => Ok(Credentials::OAuth {
            client_id: text("oauth_client_id")?.to_owned(),
            client_secret: secret("oauth_client_secret")?,
            access_token: secret("access_token")?,
            refresh_token: secret("refresh_token")?,
            api_domain: text("api_domain")?.to_owned(),
        }),
        _ => Err("invalid Pipedrive credential method".into()),
    }
}
