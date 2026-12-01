// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::schema_constraints::describe_constraints;
use dex_connectors_sdk::{
    ValidationError,
    textgen::{ModelIdRule, TextGenerationRequest},
};
use serde_json::{Value, json};

/// Build a Responses request with the selected model and its supported settings.
/// The body disables storage. Non-streaming models omit the stream field.
pub fn encode_responses_request(
    request: &TextGenerationRequest,
    connection_model: &str,
) -> Result<Value, ValidationError> {
    request.validate_portable_request()?;
    let model = ModelIdRule::Body.resolve(&request.model, connection_model)?;
    let (efforts, temperature, stream) = family(&model);
    let effort = request.reasoning_effort.as_str();
    if !effort.is_empty() && !efforts.contains(&effort) {
        return Err(ValidationError::new(
            "model does not accept this reasoning effort",
        ));
    }
    let messages: Vec<_> = request
        .messages
        .iter()
        .map(|turn| json!({"role":turn.role,"content":turn.text}))
        .collect();
    let mut body = json!({"model":model,"input":messages,"store":false});
    if stream {
        body["stream"] = true.into();
    }
    if !request.instructions.is_empty() {
        body["instructions"] = request.instructions.clone().into();
    }
    if request.max_output_tokens != 0 {
        body["max_output_tokens"] = request.max_output_tokens.into();
    }
    if let Some(value) = request.temperature {
        let accepts = match temperature {
            Temperature::Never => false,
            Temperature::Range => true,
            Temperature::RequiresNone => effort == "none",
            Temperature::DefaultOrNone => effort.is_empty() || effort == "none",
        };
        if !accepts || !(0.0..=2.0).contains(&value) {
            return Err(ValidationError::new(
                "temperature is unsupported for the selected model and reasoning effort",
            ));
        }
        body["temperature"] = value.into();
    }
    if !effort.is_empty() {
        body["reasoning"] = json!({"effort":effort});
    }
    if let Some(output) = &request.structured_output {
        let mut schema = json!(output.schema);
        if model
            .strip_prefix("ft:")
            .is_some_and(|suffix| !suffix.is_empty())
        {
            describe_constraints(&mut schema, true)?;
        }
        let mut format =
            json!({"type":"json_schema","name":output.name,"schema":schema,"strict":true});
        if !output.description.is_empty() {
            format["description"] = output.description.clone().into();
        }
        body["text"] = json!({"format":format});
    }
    Ok(body)
}

enum Temperature {
    Range,
    Never,
    RequiresNone,
    DefaultOrNone,
}

fn family(model: &str) -> (&'static [&'static str], Temperature, bool) {
    let base = model
        .len()
        .checked_sub(11)
        .and_then(|start| {
            model
                .get(start..)
                .filter(|suffix| {
                    suffix.bytes().enumerate().all(|(i, b)| {
                        if matches!(i, 0 | 5 | 8) {
                            b == b'-'
                        } else {
                            b.is_ascii_digit()
                        }
                    })
                })
                .map(|_| &model[..start])
        })
        .unwrap_or(model);
    match base {
        "gpt-6-astra" => (
            &["low", "medium", "high", "xhigh", "max"],
            Temperature::Never,
            true,
        ),
        "gpt-6-sol" | "gpt-6-luna" => (
            &["none", "low", "medium", "high", "xhigh", "max"],
            Temperature::RequiresNone,
            true,
        ),
        "gpt-5.6-sol" | "gpt-5.6-terra" | "gpt-5.6-luna" => (
            &["none", "low", "medium", "high", "xhigh", "max"],
            Temperature::Range,
            true,
        ),
        "gpt-5.5-pro" => (&["medium", "high", "xhigh"], Temperature::Range, false),
        "gpt-5.5" => (
            &["none", "low", "medium", "high", "xhigh"],
            Temperature::Range,
            true,
        ),
        "gpt-5.2-pro" | "gpt-5.4-pro" => (&["medium", "high", "xhigh"], Temperature::Range, true),
        "gpt-5.2-codex" | "gpt-5.3-codex" => (
            &["low", "medium", "high", "xhigh"],
            Temperature::Range,
            true,
        ),
        "gpt-5.2" | "gpt-5.4" | "gpt-5.4-mini" | "gpt-5.4-nano" => (
            &["none", "low", "medium", "high", "xhigh"],
            Temperature::DefaultOrNone,
            true,
        ),
        "gpt-5.1" => (&["none", "low", "medium", "high"], Temperature::Range, true),
        "gpt-5-pro" => (&["high"], Temperature::Range, true),
        "gpt-5-mini" | "gpt-5-nano" | "gpt-5" => (
            &["minimal", "low", "medium", "high"],
            Temperature::Range,
            true,
        ),
        "o1-pro" | "o3-pro" => (
            &["none", "minimal", "low", "medium", "high", "xhigh", "max"],
            Temperature::Range,
            false,
        ),

        _ => (
            &["none", "minimal", "low", "medium", "high", "xhigh", "max"],
            Temperature::Range,
            true,
        ),
    }
}
