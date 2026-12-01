// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::{
    CredentialError, SecretString,
    projectconfig::{JsonObject, ProjectConfigError},
};

/// Webhook credentials resolved at request time.
#[derive(Clone)]
pub struct Credentials {
    /// Shared signing key resolved for the selected connection.
    pub signing_secret: SecretString,
}
pub(super) fn decode(fields: &JsonObject) -> Result<Credentials, String> {
    if fields.len() != 1 {
        return Err("Invalid webhook credential fields".into());
    }
    let token = fields
        .get("signing_secret")
        .and_then(|value| value.as_str())
        .filter(|s| !s.is_empty())
        .ok_or("Missing webhook signing secret")?;
    Ok(Credentials {
        signing_secret: SecretString::new(token),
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
