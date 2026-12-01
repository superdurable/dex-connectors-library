// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_superdurable_llm::messages_request::{MessagesProvider, encode_messages_request};
use dex_connectors_sdk::textgen::TextGenerationRequest;
use serde_json::{Value, json};

#[test]
fn gateway_requests_match_go_recordings() {
    let fixture: Value = serde_json::from_str(include_str!("support/scenarios.json")).unwrap();
    let mut count = 0;
    for scenario in fixture["scenarios"].as_array().unwrap() {
        for exchange in scenario["exchanges"].as_array().into_iter().flatten() {
            if exchange["path"] != "/v1/messages" {
                continue;
            }
            let input = serde_json::from_value(scenario["input"].clone()).unwrap();
            let expected = &exchange["requestBody"];
            assert_eq!(
                encode_messages_request(
                    &input,
                    expected["model"].as_str().unwrap(),
                    MessagesProvider::Compatible
                )
                .unwrap(),
                *expected,
                "{}",
                scenario["name"]
            );
            count += 1;
        }
    }
    assert_eq!(count, 7);
}

#[test]
fn claude_transforms_schema_and_checks_model_controls() {
    let mut input:TextGenerationRequest=serde_json::from_value(json!({"messages":[{"role":"user","text":"go"}],"temperature":0.5,"reasoningEffort":"high","structuredOutput":{"name":"reply","description":"Answer","schema":{"type":"object","properties":{"x":{"type":"string","maxLength":7}},"required":["x"],"additionalProperties":false}}})).unwrap();
    let body = encode_messages_request(
        &input,
        "claude-opus-4-5-20251101",
        MessagesProvider::Anthropic,
    )
    .unwrap();
    assert_eq!(body["output_config"]["effort"], "high");
    let schema = &body["output_config"]["format"]["schema"];
    assert_eq!(schema["description"], "Answer");
    assert_eq!(schema["properties"]["x"]["description"], "(maxLength: 7)");
    assert!(schema["properties"]["x"].get("maxLength").is_none());
    assert!(
        encode_messages_request(&input, "claude-haiku-4-5", MessagesProvider::Anthropic).is_err()
    );
    assert!(encode_messages_request(&input, "new-model", MessagesProvider::Anthropic).is_err());
    input.temperature = Some(1.0);
    input.reasoning_effort = "xhigh".into();
    assert!(encode_messages_request(&input, "new-model", MessagesProvider::Anthropic).is_ok());
    assert!(
        encode_messages_request(&input, "claude-opus-4-6", MessagesProvider::Anthropic).is_err()
    );
}

use dex_connector_superdurable_llm::{messages, responses::DecodeError};
use dex_connectors_sdk::{FailureKind, providerhttp::ServerSentEventReader, textgen::ErrorOutcome};

#[test]
fn decodes_all_recorded_messages_responses() {
    let fixture: Value = serde_json::from_str(include_str!("support/scenarios.json")).unwrap();
    let mut count = 0;
    for case in fixture["scenarios"].as_array().unwrap() {
        let exchange = &case["exchanges"][0];
        if exchange["path"] != "/v1/messages" {
            continue;
        }
        count += 1;
        let bytes = exchange["body"].as_str().unwrap().as_bytes();
        let expected = &case["expected"]["output"];
        let status = exchange["status"].as_u64().unwrap() as u16;
        if status != 200 {
            let Err(DecodeError::Reported(tokens)) = messages::decode_body(bytes) else {
                panic!("expected provider error")
            };
            let outcome = messages::classify_error(Some(status), &tokens);
            assert_eq!(outcome, ErrorOutcome::from_http_status(status));
            continue;
        }
        let result = if bytes.starts_with(b"event:") {
            let mut parts = Vec::new();
            let result = messages::decode_stream(
                &mut ServerSentEventReader::new(bytes, bytes.len(), 4096),
                |part| {
                    parts.push(part.to_string());
                    Ok(())
                },
            )
            .unwrap();
            assert_eq!(parts, ["Hello ", "gateway."]);
            result
        } else {
            messages::decode_body(bytes).unwrap()
        };
        assert_eq!(result.text, expected["text"]);
        assert_eq!(result.served_model, expected["servedModel"]);
        assert_eq!(result.response_id, expected["responseId"]);
        assert_eq!(
            result.provider_finish_reason,
            expected["providerFinishReason"]
        );
        assert_eq!(result.is_refusal, expected["finishReason"] == "refusal");
        assert_eq!(
            serde_json::to_value(result.usage).unwrap(),
            expected["usage"]
        );
    }
    assert_eq!(count, 7);
}

#[test]
fn validates_stream_order_usage_and_error_precedence() {
    for payload in [
        r#"{"type":"message_stop"}"#,
        r#"{"type":"message_start","message":{}}"#,
    ] {
        let stream = format!("data: {payload}\n\n");
        assert!(
            messages::decode_stream(
                &mut ServerSentEventReader::new(stream.as_bytes(), 1024, 1024),
                |_| Ok(())
            )
            .is_err()
        );
    }
    let body=br#"{"type":"message","content":[{"type":"thinking","thinking":"private"},{"type":"text","text":"ok"}],"usage":{"input_tokens":4,"cache_creation_input_tokens":3,"cache_read_input_tokens":2,"output_tokens":8,"output_tokens_details":{"thinking_tokens":2}}}"#;
    let result = messages::decode_body(body).unwrap();
    assert_eq!(result.text, "ok");
    assert_eq!(
        (
            result.usage.total_tokens,
            result.usage.cached_input_tokens,
            result.usage.reasoning_tokens
        ),
        (17, 2, 2)
    );
    for invalid in [
        r#"{"input_tokens":9223372036854775807,"output_tokens":1}"#,
        r#"{"cache_creation_input_tokens":-1}"#,
    ] {
        assert!(
            messages::decode_body(format!(r#"{{"type":"message","usage":{invalid}}}"#).as_bytes())
                .is_err()
        );
    }
    assert_eq!(
        messages::classify_error(Some(501), &["api_error".into()]),
        ErrorOutcome::ProviderRejected(FailureKind::ProviderRejection)
    );
    assert_eq!(
        messages::classify_error(Some(429), &["enforced_spend_limit_reached".into()]),
        ErrorOutcome::ProviderRejected(FailureKind::QuotaExhausted)
    );
}
