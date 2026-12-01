// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_superdurable_llm::{
    exchange::{GenerationExchange, Protocol},
    gemini,
    responses::DecodeError,
};
use dex_connectors_sdk::{providerhttp::*, textgen::TextGenerationRequest};
use serde_json::{Value, json};
use std::{io::Cursor, sync::Arc, time::Duration};

struct GeminiEndpoint {
    path: String,
    body: Value,
}
impl ProviderHttpTransport for GeminiEndpoint {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _timeout: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        assert_eq!(request.method, "POST");
        assert_eq!(request.url, format!("https://example.test{}", self.path));
        assert_eq!(
            serde_json::from_slice::<Value>(&request.body).unwrap(),
            self.body
        );
        assert!(
            request
                .headers
                .iter()
                .any(|(k, v)| k.eq_ignore_ascii_case("x-goog-api-key") && v == "example")
        );
        assert!(
            !request
                .headers
                .iter()
                .any(|(k, _)| k.eq_ignore_ascii_case("Authorization"))
        );
        assert!(
            request
                .headers
                .iter()
                .any(|(k, v)| k.eq_ignore_ascii_case("Accept") && v == "application/json")
        );
        Ok(ProviderHttpResponse::new(
            200,
            ResponseHeaders::new(vec![]),
            Box::new(Cursor::new(br#"{"responseId":"sample"}"#)),
        ))
    }
}

#[test]
fn gemini_requests_follow_go() {
    let fixture: Value = serde_json::from_str(include_str!("support/gemini.json")).unwrap();
    for case in fixture["requests"].as_array().unwrap() {
        let input: TextGenerationRequest = serde_json::from_value(case["input"].clone()).unwrap();
        let exchange = GenerationExchange::prepare(
            Protocol::Gemini,
            "https://example.test/v1beta",
            case["model"].as_str().unwrap(),
            "",
            &input,
        );
        let Some(body) = case.get("body") else {
            assert!(exchange.is_err(), "{case}");
            continue;
        };
        let exchange = exchange.unwrap();
        let client = ProviderHttpClient::with_transport(
            Arc::new(GeminiEndpoint {
                path: case["path"].as_str().unwrap().into(),
                body: body.clone(),
            }),
            Duration::from_secs(1),
        )
        .unwrap();
        let response = exchange.send(&client, "example").unwrap();
        let result = exchange
            .decode_success(response, 4096, 512, |_| panic!("non-streaming request"))
            .unwrap();
        assert_eq!(result.response_id, "sample");
    }
}
#[test]
fn gemini_responses_follow_go() {
    let fixture: Value = serde_json::from_str(include_str!("support/gemini.json")).unwrap();
    for case in fixture["responses"].as_array().unwrap() {
        let body = serde_json::to_vec(&case["body"]).unwrap();
        let actual = match gemini::decode_body(&body) {
            Ok(result) => {
                json!({"text":result.text,"id":result.response_id,"model":result.served_model,"reason":result.provider_finish_reason,"usage":result.usage})
            }
            Err(DecodeError::Reported(tokens)) => json!({"tokens":tokens}),
            Err(DecodeError::InvalidResponse) => json!({"invalid":true}),
            Err(error) => panic!("{error}"),
        };
        assert_eq!(actual, case["expected"]);
    }
}
#[test]
fn google_rpc_delays_and_authentication_classification() {
    use dex_connectors_sdk::{FailureKind, textgen::ErrorOutcome};
    for (delay, nanos) in [
        ("37s", 37000000000),
        ("0.000000001s", 1),
        ("7234.5s", 3600000000000),
        ("9999999999s", 0),
        ("-1s", 0),
        ("1.s", 0),
        ("0s", 0),
    ] {
        let data = json!([{"error":{"status":"INVALID_ARGUMENT","details":[{"reason":"API_KEY_INVALID"},{"@type":"type.googleapis.com/google.rpc.RetryInfo","retryDelay":delay}]}}]);
        let body = serde_json::to_vec(&data).unwrap();
        assert_eq!(gemini::retry_delay(&body).as_nanos(), nanos);
        assert_eq!(
            gemini::classify_error(Some(400), &gemini::error_tokens(&body)),
            ErrorOutcome::ProviderRejected(FailureKind::Authentication)
        );
    }
}

#[test]
fn candidate_other_and_prompt_other_have_distinct_outcomes() {
    for (token, reason) in [
        ("OTHER", None),
        ("blockReason:OTHER", Some("contentPolicy")),
        ("STOP", Some("stop")),
        ("MAX_TOKENS", Some("length")),
        ("blockReason:UNDOCUMENTED", Some("contentPolicy")),
        ("ESCALATION", Some("contentPolicy")),
    ] {
        assert_eq!(gemini::finish_reason(token), reason);
    }
}
