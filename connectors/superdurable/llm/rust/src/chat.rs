// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! OpenAI-compatible Chat Completions requests, complete messages and streaming chunks.

use crate::{
    responses::{DecodeError, DecodedResponse},
    schema_constraints::append_json_instruction,
};
use dex_connectors_sdk::{
    ValidationError,
    providerhttp::{ServerSentEventReader, read_error_tokens},
    textgen::{ModelIdRule, TextGenerationRequest, Usage},
};
use serde_json::{Value, json};
use std::io::Read;

/// Encode the generic chat gateway's streaming request, including its system-role JSON instruction.
pub fn encode_request(
    input: &TextGenerationRequest,
    connection_model: &str,
) -> Result<Value, ValidationError> {
    encode_provider_request(input, connection_model, ChatProvider::Gateway)
}

use crate::chat_provider::ChatProvider;

/// Encode model-specific token budgets, reasoning levels and structured output for one provider.
pub fn encode_provider_request(
    input: &TextGenerationRequest,
    connection_model: &str,
    provider: ChatProvider,
) -> Result<Value, ValidationError> {
    input.validate_portable_request()?;
    let model = ModelIdRule::Body.resolve(&input.model, connection_model)?;
    let settings = provider.settings(&model);
    if !input.reasoning_effort.is_empty()
        && !settings.efforts.contains(&input.reasoning_effort.as_str())
    {
        return Err(ValidationError::new(
            "model does not accept this reasoning effort",
        ));
    }
    let mut body = json!({"model":model,"stream":true});
    if !input.reasoning_effort.is_empty() {
        body["reasoning_effort"] = input.reasoning_effort.clone().into();
    }
    if matches!(
        provider,
        ChatProvider::Meta | ChatProvider::Qwen | ChatProvider::Kimi | ChatProvider::Xai
    ) {
        body["stream_options"] = json!({"include_usage":true});
    }
    let mut instructions = input.instructions.clone();
    if let Some(output) = &input.structured_output {
        if matches!(
            provider,
            ChatProvider::Meta | ChatProvider::Mistral | ChatProvider::Kimi | ChatProvider::Xai
        ) {
            let mut schema = json!(output.schema);
            if provider == ChatProvider::Kimi {
                crate::schema_constraints::transform_schema(&mut schema, true, true)?;
            }
            let mut format = json!({"name":output.name,"schema":schema,"strict":true});
            if !output.description.is_empty() {
                format["description"] = output.description.clone().into();
            }
            body["response_format"] = json!({"type":"json_schema","json_schema":format});
        } else {
            append_json_instruction(&mut instructions, output)?;
            body["response_format"] = json!({"type":"json_object"});
        }
    }
    let mut messages = Vec::new();
    if !instructions.is_empty() {
        messages.push(json!({"role":if provider==ChatProvider::Meta{"developer"}else{"system"},"content":instructions}));
    }
    messages.extend(
        input
            .messages
            .iter()
            .map(|turn| json!({"role":turn.role,"content":turn.text})),
    );
    body["messages"] = messages.into();
    if input.max_output_tokens > 0 {
        body[settings.token_field] = input.max_output_tokens.into();
    }
    if let Some(value) = input.temperature {
        if !settings
            .maximum_temperature
            .is_some_and(|max| (0.0..=max).contains(&value))
        {
            return Err(ValidationError::new(
                "temperature is unsupported for the selected model",
            ));
        }
        body["temperature"] = if value.fract() == 0.0 {
            (value as i64).into()
        } else {
            value.into()
        };
    }
    Ok(body)
}

fn token_count(node: &Value) -> Result<i64, DecodeError> {
    if node.is_null() {
        return Ok(0);
    }
    let number = match node {
        Value::String(s)
            if s.trim() == s && serde_json::from_str::<serde_json::Number>(s).is_ok() =>
        {
            s.clone()
        }
        Value::Number(n) => n.to_string(),
        _ => return Err(DecodeError::InvalidResponse),
    };
    if let Ok(value) = number.parse::<i64>() {
        return Ok(value);
    }
    let value = number
        .parse::<f64>()
        .map_err(|_| DecodeError::InvalidResponse)?;
    if !value.is_finite() || value.trunc() != value || value.abs() >= i64::MAX as f64 {
        return Err(DecodeError::InvalidResponse);
    }
    Ok(value as i64)
}

use crate::responses::{array, count, object, string};
fn usage(value: &Value) -> Result<Usage, DecodeError> {
    object(value)?;
    let input = &value["prompt_tokens_details"];
    let output = &value["completion_tokens_details"];
    object(input)?;
    object(output)?;
    Ok(Usage {
        input_tokens: token_count(&value["prompt_tokens"])?,
        cached_input_tokens: token_count(&input["cached_tokens"])?,
        output_tokens: token_count(&value["completion_tokens"])?,
        reasoning_tokens: token_count(&output["reasoning_tokens"])?,
        total_tokens: token_count(&value["total_tokens"])?,
    })
}

fn empty_response() -> DecodedResponse {
    DecodedResponse {
        text: String::new(),
        served_model: String::new(),
        response_id: String::new(),
        provider_finish_reason: String::new(),
        is_refusal: false,
        usage: Usage::default(),
    }
}

fn apply_chunk(
    data: &[u8],
    output: &mut DecodedResponse,
    streaming: bool,
    write: &mut impl FnMut(&str) -> Result<(), DecodeError>,
    error_paths: &[&str],
) -> Result<(), DecodeError> {
    let chunk: Value = serde_json::from_slice(data).map_err(|_| DecodeError::InvalidResponse)?;
    object(&chunk)?;
    let id = string(&chunk["id"])?;
    let model = string(&chunk["model"])?;
    if output.response_id.is_empty() {
        output.response_id = id.into();
    }
    if output.served_model.is_empty() {
        output.served_model = model.into();
    }
    if !chunk["usage"].is_null() {
        output.usage = usage(&chunk["usage"])?;
    }
    let mut first = None;
    for choice in array(&chunk["choices"])? {
        object(choice)?;
        let index = count(&choice["index"])?;
        string(&choice["finish_reason"])?;
        for delta in [&choice["delta"], &choice["message"]] {
            object(delta)?;
            string(&delta["reasoning_content"])?;
            string(&delta["refusal"])?;
        }
        if index == 0 && first.is_none() {
            first = Some(choice);
        }
    }
    if !chunk["error"].is_null() {
        return Err(DecodeError::Reported(read_error_tokens(data, error_paths)));
    }
    let Some(choice) = first else {
        return if streaming {
            Ok(())
        } else {
            Err(DecodeError::InvalidResponse)
        };
    };
    let delta = &choice[if streaming { "delta" } else { "message" }];
    output.is_refusal |= !string(&delta["refusal"])?.is_empty();
    let content = &delta["content"];
    let mut parts = Vec::new();
    if let Some(text) = content.as_str() {
        parts.push(text);
    } else {
        for part in array(content)? {
            object(part)?;
            let text = string(&part["text"])?;
            if string(&part["type"])? == "text" {
                parts.push(text);
            }
        }
    }
    for text in parts.into_iter().filter(|s| !s.is_empty()) {
        write(text)?;
        output.text.push_str(text);
    }
    let finish = string(&choice["finish_reason"])?;
    if !finish.is_empty() {
        output.provider_finish_reason = finish.into();
    }
    Ok(())
}

/// Decode the first choice, selecting sanitized error tokens at the provider's configured JSON pointers.
pub fn decode_body(data: &[u8], error_paths: &[&str]) -> Result<DecodedResponse, DecodeError> {
    let mut output = empty_response();
    apply_chunk(data, &mut output, false, &mut |_| Ok(()), error_paths)?;
    Ok(output)
}

/// Forward visible choice-zero deltas, then read trailing usage up to DONE or a clean post-finish EOF.
pub fn decode_stream<R: Read>(
    reader: &mut ServerSentEventReader<R>,
    mut write: impl FnMut(&str) -> Result<(), DecodeError>,
    error_paths: &[&str],
) -> Result<DecodedResponse, DecodeError> {
    let mut output = empty_response();
    while let Some(event) = reader.read_event().map_err(DecodeError::Stream)? {
        if event.data.trim() == "[DONE]" {
            return if output.provider_finish_reason.is_empty() {
                Err(DecodeError::InvalidResponse)
            } else {
                Ok(output)
            };
        }
        apply_chunk(
            event.data.as_bytes(),
            &mut output,
            true,
            &mut write,
            error_paths,
        )?;
    }
    if output.provider_finish_reason.is_empty() {
        Err(DecodeError::UnexpectedEnd)
    } else {
        Ok(output)
    }
}
