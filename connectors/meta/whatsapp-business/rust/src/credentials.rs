// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::{
    CredentialError, SecretString,
    projectconfig::{JsonObject, ProjectConfigError},
};

/// System-user credentials resolved at request time.
#[derive(Clone)]
pub struct Credentials {
    /// Private Meta access token associated with the selected account.
    pub access_token: SecretString,
}
pub(super) fn decode(fields: &JsonObject) -> Result<Credentials, String> {
    if fields.len() != 1 {
        return Err("Invalid WhatsApp Business credential fields".into());
    }
    let token = fields
        .get("access_token")
        .and_then(|value| value.as_str())
        .filter(|s| !s.is_empty())
        .ok_or("Missing WhatsApp Business access token")?;
    Ok(Credentials {
        access_token: SecretString::new(token),
    })
}
pub(super) fn terminal(error: &CredentialError) -> bool {
    dex_connectors_sdk::is_reauthorization_required(error.as_ref())
        || matches!(
            error.downcast_ref::<ProjectConfigError>(),
            Some(
                ProjectConfigError::ObjectNotFound
                    | ProjectConfigError::ConnectionNotSelected
                    | ProjectConfigError::BrokerRejected(_)
                    | ProjectConfigError::Invalid(_)
            )
        )
}
