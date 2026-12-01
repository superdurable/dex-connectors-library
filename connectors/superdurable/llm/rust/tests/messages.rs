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
