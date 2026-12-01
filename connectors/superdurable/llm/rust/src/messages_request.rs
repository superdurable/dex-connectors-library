// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Anthropic Messages request bodies for the native API and compatible gateways.

use crate::schema_constraints::describe_constraints;
use dex_connectors_sdk::{
    ValidationError,
    go_json::to_go_json_string,
    textgen::{ModelIdRule, TextGenerationRequest},
};
use serde_json::{Value, json};

/// Selects the capabilities accepted by the configured Messages endpoint.
#[derive(Clone, Copy, PartialEq, Eq)]
pub enum MessagesProvider {
    /// Claude API with model-specific generation controls and native schema support.
    Anthropic,
    /// Compatible endpoint using system instructions for structured output.
    Compatible,
}

/// Encode the provider request after validating its selected model and generation settings.
pub fn encode_messages_request(
    request: &TextGenerationRequest,
    connection_model: &str,
    provider: MessagesProvider,
) -> Result<Value, ValidationError> {
    request.validate_portable_request()?;
    let model = ModelIdRule::Body.resolve(&request.model, connection_model)?;
    let (min_temperature, efforts) = model_settings(&model, provider);
    let turns: Vec<_> = request
        .messages
        .iter()
        .map(|turn| json!({"role":turn.role,"content":turn.text}))
        .collect();
    let max_tokens = if request.max_output_tokens == 0 {
        16000
    } else {
        request.max_output_tokens
    };
    let mut body = json!({"model":model,"max_tokens":max_tokens,"stream":true,"messages":turns});
    if let Some(temperature) = request.temperature {
        if !(min_temperature..=1.0).contains(&temperature) {
            return Err(ValidationError::new(
                "temperature is unsupported for the selected model",
            ));
        }
        body["temperature"] = temperature.into();
    }
    if !request.reasoning_effort.is_empty() {
        if !efforts.contains(&request.reasoning_effort.as_str()) {
            return Err(ValidationError::new(
                "model does not accept this reasoning effort",
            ));
        }
        body["output_config"] = json!({"effort":request.reasoning_effort});
    }
    let mut system = request.instructions.clone();
    if let Some(output) = &request.structured_output {
        let mut schema = json!(output.schema);
        if provider == MessagesProvider::Compatible {
            let encoded = to_go_json_string(&schema)
                .map_err(|_| ValidationError::new("invalid structured output schema"))?;
            if !system.is_empty() {
                system.push_str("\n\n");
            }
            system.push_str(&format!("Respond with only one JSON object, without Markdown code fences, that matches the JSON Schema named \"{}\"",output.name));
            if !output.description.is_empty() {
                system.push_str(&format!(" ({})", output.description));
            }
            system.push_str(":\n");
            system.push_str(&encoded);
        } else {
            describe_constraints(&mut schema, false)?;
            if !output.description.is_empty()
                && schema["description"].as_str().unwrap_or("").is_empty()
            {
                schema["description"] = output.description.clone().into();
            }
            body["output_config"]["format"] = json!({"type":"json_schema","schema":schema});
        }
    }
    if !system.is_empty() {
        body["system"] = system.into();
    }
    Ok(body)
}

fn model_settings(model: &str, provider: MessagesProvider) -> (f64, &'static [&'static str]) {
    if provider == MessagesProvider::Compatible {
        return (0.0, &[]);
    }
    let base = model
        .rsplit_once('-')
        .filter(|(_, date)| date.len() == 8 && date.bytes().all(|byte| byte.is_ascii_digit()))
        .map_or(model, |(base, _)| base);
    match (model, base) {
        ("claude-opus-4-6" | "claude-sonnet-4-6", _) => (0.0, &["low", "medium", "high", "max"]),
        ("claude-mythos-preview", _) => (1.0, &["low", "medium", "high", "max"]),
        (_, "claude-opus-4-5") => (0.0, &["low", "medium", "high"]),
        (_, "claude-sonnet-4-5" | "claude-haiku-4-5") => (0.0, &[]),
        _ => (1.0, &["low", "medium", "high", "xhigh", "max"]),
    }
}
