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
use serde_json::Value;
use std::sync::Arc;

const FIELDS: &[&str] = &[
    "access_token",
    "oauth_client_id",
    "oauth_client_secret",
    "refresh_token",
];

/// Private Microsoft Graph OAuth material for the authorized To Do account.
#[derive(Clone)]
pub struct Credentials {
    /// Current delegated Graph access token.
    pub access_token: SecretString,
    /// Entra application client ID.
    pub oauth_client_id: String,
    /// Entra application client secret.
    pub oauth_client_secret: SecretString,
    /// Rotating OAuth refresh token.
    pub refresh_token: SecretString,
}

impl ManifestCredential for Credentials {
    fn auth_method_id(&self) -> Option<&str> {
        None
    }
    fn credential_field_names() -> &'static [&'static str] {
        FIELDS
    }

    fn credential_value(&self, name: &str) -> String {
        match name {
            "access_token" => self.access_token.reveal(),
            "oauth_client_id" => &self.oauth_client_id,
            "oauth_client_secret" => self.oauth_client_secret.reveal(),
            "refresh_token" => self.refresh_token.reveal(),
            _ => "",
        }
        .into()
    }

    fn with_credential_value(&self, name: &str, value: String) -> Self {
        let mut updated = self.clone();
        match name {
            "access_token" => updated.access_token = SecretString::new(value),
            "oauth_client_id" => updated.oauth_client_id = value,
            "oauth_client_secret" => updated.oauth_client_secret = SecretString::new(value),
            "refresh_token" => updated.refresh_token = SecretString::new(value),
            _ => {}
        }
        updated
    }
}

impl Credentials {
    pub(crate) fn reflects(&self, document: &Value) -> bool {
        let private = [
            self.access_token.reveal(),
            self.oauth_client_secret.reveal(),
            self.refresh_token.reveal(),
        ];
        let contains = |text: &str| {
            private
                .iter()
                .any(|secret| !secret.is_empty() && text.contains(secret))
        };
        let mut pending = vec![document];
        while let Some(value) = pending.pop() {
            match value {
                Value::String(text) if contains(text) => return true,
                Value::Array(items) => pending.extend(items),
                Value::Object(entries) => {
                    if entries.keys().any(|key| contains(key)) {
                        return true;
                    }
                    pending.extend(entries.values());
                }
                _ => {}
            }
        }
        false
    }
}

pub(crate) fn project_credentials(
    project: &LoadedProject,
    key: ConnectionKey,
) -> Result<RefreshingProjectCredentialProvider<Credentials>, ProjectConfigError> {
    RefreshingProjectCredentialProvider::new(
        project.connections().clone(),
        key,
        Arc::new(|fields| decode(fields, false)),
        Arc::new(|credentials: &Credentials| {
            Ok(FIELDS
                .iter()
                .map(|&field| (field.into(), credentials.credential_value(field).into()))
                .collect())
        }),
        Some(Arc::new(|fields| decode(fields, true))),
    )
}

fn decode(fields: &JsonObject, shared: bool) -> Result<Credentials, String> {
    if fields.keys().any(|field| !FIELDS.contains(&field.as_str())) {
        return Err("Unexpected Microsoft To Do credential field".into());
    }
    let text = |field: &str, required: bool| match fields.get(field) {
        Some(Value::String(value)) if !required || !value.is_empty() => Ok(value.as_str()),
        None | Some(Value::Null) if !required => Ok(""),
        _ => Err("Missing or invalid Microsoft To Do credential field".to_owned()),
    };
    Ok(Credentials {
        access_token: SecretString::new(text("access_token", true)?),
        oauth_client_id: text("oauth_client_id", true)?.into(),
        oauth_client_secret: SecretString::new(text("oauth_client_secret", !shared)?),
        refresh_token: SecretString::new(text("refresh_token", !shared)?),
    })
}
