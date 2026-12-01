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
    "client_id",
    "client_secret",
    "tenant_id",
];

/// Private credentials for delegated or app-only Outlook Mail access.
#[derive(Clone)]
pub struct Credentials {
    /// Authorization method ID from the connector manifest.
    pub auth_method: String,
    /// Access token for provider requests.
    pub access_token: SecretString,
    /// Refresh token for the Microsoft identity platform exchange.
    pub refresh_token: SecretString,
    /// OAuth application client ID.
    pub client_id: String,
    /// OAuth application secret.
    pub client_secret: SecretString,
    /// Entra tenant GUID or verified domain for app-only access.
    pub tenant_id: String,
}

impl ManifestCredential for Credentials {
    fn credential_field_names() -> &'static [&'static str] {
        FIELDS
    }

    fn credential_value(&self, name: &str) -> String {
        match name {
            "access_token" => self.access_token.reveal(),
            "refresh_token" => self.refresh_token.reveal(),
            "client_id" => &self.client_id,
            "client_secret" => self.client_secret.reveal(),
            "tenant_id" => &self.tenant_id,
            _ => "",
        }
        .to_owned()
    }

    fn with_credential_value(&self, name: &str, value: String) -> Self {
        let mut changed = self.clone();
        match name {
            "access_token" => changed.access_token = SecretString::new(value),
            "refresh_token" => changed.refresh_token = SecretString::new(value),
            "client_id" => changed.client_id = value,
            "client_secret" => changed.client_secret = SecretString::new(value),
            "tenant_id" => changed.tenant_id = value,
            _ => {}
        }
        changed
    }

    fn auth_method_id(&self) -> Option<&str> {
        Some(&self.auth_method)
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

fn decode(fields: &JsonObject, method: &str) -> Result<Credentials, String> {
    if fields
        .keys()
        .any(|name| name != "auth_method" && !FIELDS.contains(&name.as_str()))
    {
        return Err("Unexpected Outlook Mail credential field".into());
    }
    let text = |name| match fields.get(name) {
        None | Some(serde_json::Value::Null) => Ok(""),
        Some(value) => value
            .as_str()
            .ok_or_else(|| "Invalid Outlook Mail credential field".to_owned()),
    };
    let stored = text("auth_method")?;
    if !stored.is_empty() && !method.is_empty() && stored != method {
        return Err("Outlook Mail credential method differs from the connection".into());
    }
    let auth_method = if stored.is_empty() { method } else { stored };
    Ok(Credentials {
        auth_method: auth_method.into(),
        access_token: SecretString::new(text("access_token")?),
        refresh_token: SecretString::new(text("refresh_token")?),
        client_id: text("client_id")?.into(),
        client_secret: SecretString::new(text("client_secret")?),
        tenant_id: text("tenant_id")?.into(),
    })
}
