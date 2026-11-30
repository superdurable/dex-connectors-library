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
/// Google OAuth or Workspace delegated credentials. Secret fields are never serialized into a Flow.
#[derive(Clone)]
pub struct Credentials {
    /// Manifest authorization method. Empty selects Google OAuth.
    pub auth_method: String,
    /// OAuth Web application client ID.
    pub oauth_client_id: String,
    /// OAuth Web application client secret.
    pub oauth_client_secret: SecretString,
    /// Access token used for Forms API reads.
    pub access_token: SecretString,
    /// Refresh token for the interactive consent grant.
    pub refresh_token: SecretString,
    /// Google service account key JSON for the delegated grant.
    pub service_account_key: SecretString,
    /// Workspace user on whose behalf the service account acts.
    pub delegated_user: String,
}
impl Default for Credentials {
    fn default() -> Self {
        Self {
            auth_method: String::new(),
            oauth_client_id: String::new(),
            oauth_client_secret: SecretString::new(""),
            access_token: SecretString::new(""),
            refresh_token: SecretString::new(""),
            service_account_key: SecretString::new(""),
            delegated_user: String::new(),
        }
    }
}
impl ManifestCredential for Credentials {
    fn credential_field_names() -> &'static [&'static str] {
        &[
            "oauth_client_id",
            "oauth_client_secret",
            "access_token",
            "refresh_token",
            "service_account_key",
            "delegated_user",
        ]
    }
    fn credential_value(&self, name: &str) -> String {
        match name {
            "oauth_client_id" => &self.oauth_client_id,
            "oauth_client_secret" => self.oauth_client_secret.reveal(),
            "access_token" => self.access_token.reveal(),
            "refresh_token" => self.refresh_token.reveal(),
            "service_account_key" => self.service_account_key.reveal(),
            "delegated_user" => &self.delegated_user,
            _ => "",
        }
        .to_owned()
    }
    fn with_credential_value(&self, name: &str, value: String) -> Self {
        let mut next = self.clone();
        match name {
            "oauth_client_id" => next.oauth_client_id = value,
            "oauth_client_secret" => next.oauth_client_secret = SecretString::new(value),
            "access_token" => next.access_token = SecretString::new(value),
            "refresh_token" => next.refresh_token = SecretString::new(value),
            "service_account_key" => next.service_account_key = SecretString::new(value),
            "delegated_user" => next.delegated_user = value,
            _ => {}
        };
        next
    }
    fn auth_method_id(&self) -> Option<&str> {
        Some(if self.auth_method.is_empty() {
            "google-oauth"
        } else {
            &self.auth_method
        })
    }
}
impl Credentials {
    pub(super) fn contains_secret(&self, value: &str) -> bool {
        [
            &self.oauth_client_secret,
            &self.access_token,
            &self.refresh_token,
            &self.service_account_key,
        ]
        .iter()
        .map(|key| key.reveal())
        .any(|key| !key.is_empty() && value.contains(key))
    }
    pub(super) fn can_read(&self) -> bool {
        matches!(
            self.auth_method.as_str(),
            "" | "google-oauth" | "workspace-domain-delegation"
        ) && dex_connectors_sdk::providerhttp::is_header_safe_credential(self.access_token.reveal())
    }
}
/// Bind the named connection to project-managed token refresh and atomic persistence.
pub fn project_credentials(
    project: &LoadedProject,
    name: &str,
) -> Result<RefreshingProjectCredentialProvider<Credentials>, ProjectConfigError> {
    RefreshingProjectCredentialProvider::new(
        project.connections().clone(),
        ConnectionKey::new("google-forms", name),
        Arc::new(|fields| decode(fields, false)),
        Arc::new(|keys: &Credentials| {
            let mut values = JsonObject::new();
            values.insert("auth_method".into(), keys.auth_method_id().unwrap().into());
            for name in Credentials::credential_field_names() {
                let value = keys.credential_value(name);
                if !value.is_empty() {
                    values.insert((*name).into(), value.into());
                }
            }
            Ok(values)
        }),
        Some(Arc::new(|fields| decode(fields, true))),
    )
}
fn decode(fields: &JsonObject, shared: bool) -> Result<Credentials, String> {
    let mut keys = Credentials::default();
    for (name, value) in fields {
        if name != "auth_method" && !Credentials::credential_field_names().contains(&name.as_str())
        {
            return Err("unexpected Google Forms credential field".into());
        }
        if value.is_null() {
            continue;
        }
        let value = value
            .as_str()
            .ok_or("invalid Google Forms credential field")?;
        if name == "auth_method" {
            keys.auth_method = value.into();
        } else {
            keys = keys.with_credential_value(name, value.into());
        }
    }
    let valid = match keys.auth_method_id() {
        Some("google-oauth") => {
            keys.service_account_key = SecretString::new("");
            keys.delegated_user.clear();
            !keys.oauth_client_id.is_empty()
                && !keys.access_token.reveal().is_empty()
                && (shared
                    || (!keys.oauth_client_secret.reveal().is_empty()
                        && !keys.refresh_token.reveal().is_empty()))
        }
        Some("workspace-domain-delegation") => {
            keys.oauth_client_id.clear();
            keys.oauth_client_secret = SecretString::new("");
            keys.refresh_token = SecretString::new("");
            !keys.delegated_user.is_empty()
                && if shared {
                    !keys.access_token.reveal().is_empty()
                } else {
                    !keys.service_account_key.reveal().is_empty()
                }
        }
        _ => false,
    };
    if !valid {
        return Err("incomplete Google Forms credentials".into());
    }
    Ok(keys)
}
