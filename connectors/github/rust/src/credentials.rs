// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::{
    SecretString,
    oauthtoken::ManifestCredential,
    projectconfig::{
        ConnectionKey, JsonObject, LoadedProject, ProjectConfigError,
        RefreshingProjectCredentialProvider,
    },
};
use std::sync::Arc;

const FIELDS: &[&str] = &[
    "access_token",
    "refresh_token",
    "oauth_client_id",
    "oauth_client_secret",
];

/// Private credentials for GitHub OAuth access.
#[derive(Clone)]
pub struct Credentials {
    /// Authorization method ID from the connector manifest.
    pub auth_method: String,
    /// Access token for provider requests.
    pub access_token: SecretString,
    /// Refresh token for the GitHub OAuth exchange.
    pub refresh_token: SecretString,
    /// OAuth application client ID.
    pub oauth_client_id: String,
    /// OAuth application secret.
    pub oauth_client_secret: SecretString,
}

impl ManifestCredential for Credentials {
    fn credential_field_names() -> &'static [&'static str] {
        FIELDS
    }

    fn credential_value(&self, name: &str) -> String {
        match name {
            "access_token" => self.access_token.reveal(),
            "refresh_token" => self.refresh_token.reveal(),
            "oauth_client_id" => &self.oauth_client_id,
            "oauth_client_secret" => self.oauth_client_secret.reveal(),
            _ => "",
        }
        .to_owned()
    }

    fn with_credential_value(&self, name: &str, value: String) -> Self {
        let mut changed = self.clone();
        match name {
            "access_token" => changed.access_token = SecretString::new(value),
            "refresh_token" => changed.refresh_token = SecretString::new(value),
            "oauth_client_id" => changed.oauth_client_id = value,
            "oauth_client_secret" => changed.oauth_client_secret = SecretString::new(value),
            _ => {}
        }
        changed
    }

    fn auth_method_id(&self) -> Option<&str> {
        Some(if self.auth_method.is_empty() {
            "github-oauth"
        } else {
            &self.auth_method
        })
    }
}

pub(crate) fn project_credentials(
    project: &LoadedProject,
    key: ConnectionKey,
    selected_method: &str,
) -> Result<RefreshingProjectCredentialProvider<Credentials>, ProjectConfigError> {
    let method = selected_method.to_owned();
    let decoder = Arc::new(move |fields: &JsonObject| decode(fields, &method));
    RefreshingProjectCredentialProvider::new(
        project.connections().clone(),
        key,
        decoder.clone(),
        Arc::new(|credentials: &Credentials| {
            let mut values: JsonObject = FIELDS
                .iter()
                .map(|&name| (name.to_owned(), credentials.credential_value(name).into()))
                .collect();
            values.insert("auth_method".into(), credentials.auth_method.clone().into());
            Ok(values)
        }),
        Some(decoder),
    )
}

/// Reports whether the method grants repo, which the issue writes require.
pub(crate) fn can_write_issues(auth_method: &str) -> bool {
    matches!(auth_method, "github-oauth-repository" | "github-oauth-projects")
}

fn decode(fields: &JsonObject, method: &str) -> Result<Credentials, String> {
    if fields
        .keys()
        .any(|name| name != "auth_method" && !FIELDS.contains(&name.as_str()))
    {
        return Err("Unexpected GitHub credential field".into());
    }
    let text = |name| match fields.get(name) {
        None | Some(serde_json::Value::Null) => Ok(""),
        Some(value) => value
            .as_str()
            .ok_or_else(|| "Invalid GitHub credential field".to_owned()),
    };
    let stored = text("auth_method")?;
    if !stored.is_empty() && !method.is_empty() && stored != method {
        return Err("GitHub credential method differs from the connection".into());
    }
    let auth_method = if stored.is_empty() { method } else { stored };
    if !matches!(
        auth_method,
        "" | "github-oauth" | "github-oauth-repository" | "github-oauth-projects"
    ) {
        return Err("Unknown GitHub authorization method".into());
    }
    Ok(Credentials {
        auth_method: auth_method.into(),
        access_token: SecretString::new(text("access_token")?),
        refresh_token: SecretString::new(text("refresh_token")?),
        oauth_client_id: text("oauth_client_id")?.into(),
        oauth_client_secret: SecretString::new(text("oauth_client_secret")?),
    })
}

impl Credentials {
    pub(crate) fn reflects(&self, text: &str) -> bool {
        [
            &self.access_token,
            &self.oauth_client_secret,
            &self.refresh_token,
        ]
        .iter()
        .map(|value| value.reveal())
        .any(|secret| !secret.is_empty() && text.contains(secret))
    }
}
