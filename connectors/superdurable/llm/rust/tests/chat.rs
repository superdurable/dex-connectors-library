// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_superdurable_llm::{chat, responses::DecodeError};
use dex_connectors_sdk::{providerhttp::ServerSentEventReader, textgen::TextGenerationRequest};
use serde_json::{Value, json};

#[test]
fn chat_completions_match_go_codec() {
    let cases: Vec<Value> =
        serde_json::from_str(include_str!("support/chat-completions.json")).unwrap();
    for case in cases {
        let body = case["body"].as_str().unwrap().as_bytes();
        let expected = &case["expected"];
        let mut deltas = Vec::new();
        let paths = &["/error/type", "/error/code"];
        let result = if case["stream"] == true {
            chat::decode_stream(
                &mut ServerSentEventReader::new(body, 65536, 4096),
                |part| {
                    deltas.push(part.to_owned());
                    Ok(())
                },
                paths,
            )
        } else {
            chat::decode_body(body, paths)
        };
        let mut actual = json!({"deltas":deltas});
        match result {
            Ok(output) => {
                actual["text"] = output.text.into();
                actual["reason"] = output.provider_finish_reason.into();
                actual["id"] = output.response_id.into();
                actual["model"] = output.served_model.into();
                actual["refusal"] = output.is_refusal.into();
                actual["usage"] = json!(output.usage);
            }
            Err(DecodeError::InvalidResponse) => actual["error"] = "invalid".into(),
            Err(DecodeError::UnexpectedEnd) => actual["error"] = "unexpectedEnd".into(),
            Err(DecodeError::Reported(tokens)) => {
                actual["error"] = "reported".into();
                actual["tokens"] = json!(tokens);
            }
            Err(other) => panic!("unexpected decode failure: {other}"),
        }
        assert_eq!(actual, *expected, "{}", case["name"]);
    }
}

#[test]
fn generic_gateway_preserves_chat_order_and_supported_settings() {
    let mut request:TextGenerationRequest=serde_json::from_value(json!({"instructions":"Be concise.","messages":[{"role":"user","text":"Hi"}],"maxOutputTokens":20,"temperature":2,"structuredOutput":{"name":"answer","schema":{"type":"object","properties":{},"required":[],"additionalProperties":false}}})).unwrap();
    let body = chat::encode_request(&request, "gateway").unwrap();
    assert_eq!(body["model"], "gateway");
    assert_eq!(body["max_tokens"], 20);
    assert_eq!(body["response_format"], json!({"type":"json_object"}));
    assert_eq!(body["messages"][0]["role"], "system");
    assert!(
        body["messages"][0]["content"]
            .as_str()
            .unwrap()
            .starts_with("Be concise.\n\nRespond with only one JSON object")
    );
    assert_eq!(body["messages"][1], json!({"role":"user","content":"Hi"}));
    assert_eq!(body["stream"], true);
    assert!(body.get("stream_options").is_none());
    request.reasoning_effort = "high".into();
    assert!(chat::encode_request(&request, "gateway").is_err());
}

#[test]
fn named_provider_requests_match_go() {
    use dex_connector_superdurable_llm::chat_provider::ChatProvider;
    let fixture: Value =
        serde_json::from_str(include_str!("support/chat-provider-requests.json")).unwrap();
    for scenario in fixture["cases"].as_array().unwrap() {
        let provider = match scenario["provider"].as_str().unwrap() {
            "qwen" => ChatProvider::Qwen,
            "kimi" => ChatProvider::Kimi,
            "xai" => ChatProvider::Xai,
            "meta" => ChatProvider::Meta,
            "mistral" => ChatProvider::Mistral,
            "deepseek" => ChatProvider::DeepSeek,
            other => panic!("unknown provider {other}"),
        };
        let mut input: TextGenerationRequest =
            serde_json::from_value(fixture["input"].clone()).unwrap();
        input.reasoning_effort = scenario["reasoningEffort"]
            .as_str()
            .unwrap_or_default()
            .into();
        input.temperature = scenario["temperature"].as_f64();
        let result =
            chat::encode_provider_request(&input, scenario["model"].as_str().unwrap(), provider);
        if let Some(expected) = scenario.get("body") {
            assert_eq!(result.unwrap(), *expected, "{scenario}");
        } else {
            assert!(result.is_err(), "{scenario}");
        }
    }
}

#[test]
fn preserves_provider_error_rule_precedence() {
    use dex_connector_superdurable_llm::chat_provider::ChatProvider::*;
    use dex_connectors_sdk::{FailureKind::*, textgen::ErrorOutcome::*};
    for (provider, status, tokens, expected) in [
        (
            Meta,
            Some(501),
            vec!["server_error"],
            ProviderRejected(ProviderRejection),
        ),
        (Meta, None, vec!["rate_limit_exceeded"], Retry(RateLimit)),
        (
            Meta,
            Some(400),
            vec!["content_policy_violation", "server_error"],
            Blocked,
        ),
        (
            Kimi,
            Some(400),
            vec!["rate_limit_reached_error", "engine_overloaded_error"],
            Retry(Availability),
        ),
        (
            Kimi,
            None,
            vec!["exceeded_current_quota_error"],
            ProviderRejected(QuotaExhausted),
        ),
        (Qwen, Some(429), vec!["Arrearage"], Retry(RateLimit)),
        (
            Qwen,
            Some(400),
            vec!["Arrearage"],
            ProviderRejected(QuotaExhausted),
        ),
        (Qwen, None, vec!["DataInspectionFailed"], Blocked),
        (Xai, None, vec!["other"], InvalidResponse),
    ] {
        assert_eq!(
            provider.classify_error(
                status,
                &tokens.into_iter().map(String::from).collect::<Vec<_>>()
            ),
            expected
        );
    }
}
