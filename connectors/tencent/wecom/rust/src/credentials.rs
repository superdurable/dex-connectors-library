// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::{
    CredentialError, SecretString,
    projectconfig::{JsonObject, ProjectConfigError},
};

/// Private material associated with the selected WeCom sender method.
#[derive(Clone)]
pub enum Credentials {
    /// Webhook of one internal WeCom group.
    GroupRobot {
        /// Private key from the robot webhook's query string.
        webhook_key: SecretString,
    },
    /// WeCom self-built application credentials.
    Application {
        /// Corporate ID of the WeCom organization.
        corp_id: String,
        /// Application's decimal agent ID.
        agent_id: String,
        /// Private application secret.
        corp_secret: SecretString,
    },
}
pub(super) fn decode(fields: &JsonObject) -> Result<Credentials, String> {
    for (name, value) in fields {
        if !matches!(
            name.as_str(),
            "auth_method" | "webhook_key" | "corp_id" | "agent_id" | "corp_secret"
        ) || !(value.is_string() || value.is_null())
        {
            return Err("Invalid WeCom credential material".into());
        }
    }
    let field = |key: &str| {
        fields
            .get(key)
            .and_then(serde_json::Value::as_str)
            .unwrap_or("")
    };
    let required = |key: &str| {
        let value = field(key);
        if value.is_empty() {
            Err("Missing WeCom credential material")
        } else {
            Ok(value)
        }
    };
    match field("auth_method") {
        "" | "group-robot" => Ok(Credentials::GroupRobot {
            webhook_key: SecretString::new(required("webhook_key")?),
        }),
        "application" => Ok(Credentials::Application {
            corp_id: required("corp_id")?.into(),
            agent_id: required("agent_id")?.into(),
            corp_secret: SecretString::new(required("corp_secret")?),
        }),
        _ => Err("Invalid WeCom sender method".into()),
    }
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
