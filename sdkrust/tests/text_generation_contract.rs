// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Go-verified text generation requests, responses, schemas, and model selection.

use dex_connectors_sdk::textgen::{
    Message, ModelIdRule, TextGenerationRequest, TextGenerationResponse, Usage,
};
use serde_json::{Value, json};

#[test]
fn replays_go_model_id_rules_with_connection_fallback() {
    let fixture: Value = serde_json::from_str(include_str!(
        "../../sdkgo/textgen/textgentest/testdata/model_id_cases.json"
    ))
    .expect("valid fixture JSON");
    for case in fixture["cases"].as_array().expect("array in fixture") {
        let rule = match case["rule"].as_str() {
            Some("body") => ModelIdRule::Body,
            Some("pathSegment") => ModelIdRule::PathSegment,
            _ => panic!("unknown fixture rule"),
        };
        let input = case["input"].as_str().expect("fixture text");
        for result in [rule.resolve(input, ""), rule.resolve("  ", input)] {
            assert_eq!(
                result.as_deref().ok(),
                case.get("modelId").and_then(Value::as_str),
                "{}",
                case["name"]
            );
            assert_eq!(
                result.is_ok(),
                case["valid"].as_bool().expect("expected validity")
            );
        }
    }
    assert_eq!(
        ModelIdRule::Body
            .resolve("override", "connection")
            .expect("valid model ID"),
        "override"
    );
}

#[test]
fn preserves_every_go_recorded_generation_input_and_output() {
    let fixture: Value = serde_json::from_str(include_str!(
        "../../conformance/connectors/superdurable/llm/scenarios.json"
    ))
    .expect("valid fixture JSON");
    let scenarios = fixture["scenarios"].as_array().expect("array in fixture");
    assert!(!scenarios.is_empty());
    for case in scenarios {
        let request: TextGenerationRequest =
            serde_json::from_value(case["input"].clone()).expect("recorded request");
        assert_eq!(
            serde_json::to_value(request).expect("serialize request"),
            case["input"],
            "{}",
            case["name"]
        );
        if let Some(output) = case["expected"]
            .get("output")
            .filter(|output| !output.is_null())
        {
            let response: TextGenerationResponse =
                serde_json::from_value(output.clone()).expect("recorded response");
            assert_eq!(
                serde_json::to_value(response).expect("serialize response"),
                *output,
                "{}",
                case["name"]
            );
        }
    }
}

#[test]
fn validates_messages_and_token_counts_before_dispatch_or_storage() {
    let mut request = TextGenerationRequest::default();
    assert!(request.validate_conversation().is_err());
    request.messages = vec![Message {
        role: "system".into(),
        text: "private prompt".into(),
    }];
    assert!(request.validate_conversation().is_err());
    request.messages[0].role = "assistant".into();
    request.max_output_tokens = -1;
    assert!(request.validate_conversation().is_err());
    request.max_output_tokens = 0;
    request.temperature = Some(0.0);
    assert!(request.validate_conversation().is_ok());
    assert_eq!(
        serde_json::to_value(request).expect("serialize request")["temperature"],
        json!(0.0)
    );
    assert_eq!(
        Usage {
            input_tokens: 5,
            output_tokens: 3,
            ..Default::default()
        }
        .complete()
        .expect("valid token counts")
        .total_tokens,
        8
    );
    assert!(
        Usage {
            cached_input_tokens: -1,
            ..Default::default()
        }
        .complete()
        .is_err()
    );
    assert!(
        Usage {
            input_tokens: i64::MAX,
            output_tokens: 1,
            ..Default::default()
        }
        .complete()
        .is_err()
    );
}

#[test]
fn validates_the_portable_structured_output_contract() {
    let document: Value =
        serde_json::from_str(include_str!("../../conformance/textgen/requests.json"))
            .expect("valid fixture JSON");
    for item in document["cases"].as_array().expect("array in fixture") {
        let request: TextGenerationRequest =
            serde_json::from_value(item["request"].clone()).expect("fixture request");
        assert_eq!(
            request.validate_portable_request().is_ok(),
            item["valid"].as_bool().expect("expected validity"),
            "{}",
            item["name"]
        );
    }
}

#[test]
fn accepts_only_answers_matching_the_go_schema() {
    let fixture: Value =
        serde_json::from_str(include_str!("../../conformance/textgen/answers.json"))
            .expect("answer fixture");
    for case in fixture["cases"].as_array().expect("fixture cases") {
        let structured_output = case["schema"].as_object().map(|schema| {
            dex_connectors_sdk::textgen::StructuredOutput {
                name: "answer".into(),
                schema: Some(schema.clone()),
                ..Default::default()
            }
        });
        let request = TextGenerationRequest {
            structured_output,
            ..Default::default()
        };
        assert_eq!(
            request
                .extract_structured_answer(case["text"].as_str().expect("answer"))
                .ok(),
            case["expected"].as_str(),
            "{}",
            case["name"]
        );
    }
}
