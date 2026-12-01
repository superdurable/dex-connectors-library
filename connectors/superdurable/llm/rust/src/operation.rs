// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    connection::GenerationConnection, generated_definitions, query_result::GenerationOutcome,
};
use dex_connectors_sdk::{
    Call, CredentialProvider, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep,
    QueryStepConfig, Receipt, Rfc3339NanoTimestamp, SecretString, ValidationError,
    textgen::{TextGenerationRequest, TextGenerationResponse},
};
use std::sync::Arc;

/// The manifest generateText Query. The credential source is consulted once per validated Execute attempt.
pub struct GenerateTextQuery {
    connection: GenerationConnection,
    credentials: Arc<dyn CredentialProvider<SecretString>>,
}

impl GenerateTextQuery {
    /// Open a named llm connection in the loaded project and read its current API key on each attempt.
    pub fn from_project(
        project: &dex_connectors_sdk::projectconfig::LoadedProject,
        name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        use dex_connectors_sdk::projectconfig::{ConnectionKey, ProjectCredentialProvider};
        let key = ConnectionKey::new("llm", name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("LLM project connection missing")?;
        if entry.provider != "llm" {
            return Err("LLM project connection provider differs".into());
        }
        let connection = GenerationConnection::from_configuration(serde_json::Value::Object(
            entry.configuration.to_json_object()?.into_iter().collect(),
        ))?;
        let credentials = ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("invalid LLM credential fields".into());
                }
                Ok(SecretString::new(
                    fields
                        .get("api_key")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("missing LLM API key")?,
                ))
            }),
            None,
        )?;
        Ok(Self::new(connection, Arc::new(credentials)))
    }

    /// Bind a validated provider connection to the credential source used by Dex Steps.
    pub fn new(
        connection: GenerationConnection,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
    ) -> Self {
        Self {
            connection,
            credentials,
        }
    }
}
impl Query for GenerateTextQuery {
    type Input = TextGenerationRequest;
    type Output = TextGenerationResponse;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GenerateText::definition()
    }
    fn invoke(&self, call: &Call<'_>, request: &Self::Input) -> QueryAttempt<Self::Output> {
        let mut receipt = Receipt {
            provider: self.connection.provider().to_owned(),
            ..Default::default()
        };
        if !call.is_in_step() {
            return GenerationOutcome::new("", receipt).reject(
                "defect",
                FailureKind::LocalDefect,
                "a Dex Step context is required",
            );
        }
        receipt.call_id = call.id.clone();
        receipt.observed_at = Rfc3339NanoTimestamp::now_utc();
        self.connection.invoke_with_credential(
            request,
            receipt,
            || self.credentials.resolve(call),
            |part| {
                call.write_text(part);
                Ok(())
            },
        )
    }
}

/// Build a generateText Step for an llm connection and its declared branch targets.
pub fn new_generate_text_step<I>(
    config: QueryStepConfig<I, GenerateTextQuery>,
) -> Result<QueryStep<I, GenerateTextQuery>, ValidationError> {
    if config.connection.provider != "llm" {
        return Err(ValidationError::new("LLM connection provider differs"));
    }
    QueryStep::new(config)
}
