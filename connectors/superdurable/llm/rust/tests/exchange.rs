// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_superdurable_llm::exchange::{ExchangeError, GenerationExchange, Protocol};
use dex_connectors_sdk::{
    providerhttp::{
        AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpResponse, ResponseHeaders,
    },
    textgen::TextGenerationRequest,
};
use serde_json::{Value, json};
use std::{
    io::{BufRead, BufReader, Cursor, Read, Write},
    net::TcpListener,
    sync::mpsc,
    thread,
    time::Duration,
};

fn request() -> TextGenerationRequest {
    serde_json::from_value(json!({"messages":[{"role":"user","text":"hello"}]})).unwrap()
}

#[test]
fn claude_post_delivers_first_delta_while_the_provider_waits() {
    let listener = TcpListener::bind("127.0.0.1:0").unwrap();
    let base = format!("http://{}/gateway/", listener.local_addr().unwrap());
    let (delivered, wait) = mpsc::channel();
    let peer = thread::spawn(move || {
        let (mut socket, _) = listener.accept().unwrap();
        socket
            .set_read_timeout(Some(Duration::from_secs(5)))
            .unwrap();
        let mut reader = BufReader::new(&mut socket);
        let mut line = String::new();
        reader.read_line(&mut line).unwrap();
        assert_eq!(line, "POST /gateway/v1/messages HTTP/1.1\r\n");
        let mut headers = std::collections::HashMap::new();
        loop {
            line.clear();
            assert_ne!(reader.read_line(&mut line).unwrap(), 0);
            if line == "\r\n" {
                break;
            }
            let (key, value) = line.trim_end().split_once(':').unwrap();
            headers.insert(key.to_ascii_lowercase(), value.trim().to_string());
        }
        assert_eq!(headers["authorization"], "Bearer example");
        assert_eq!(headers["anthropic-workspace-id"], "wrkspc_test");
        assert_eq!(headers["anthropic-version"], "2023-06-01");
        assert_eq!(headers["accept"], "text/event-stream");
        assert_eq!(headers["content-type"], "application/json");
        let mut bytes = vec![0; headers["content-length"].parse().unwrap()];
        reader.read_exact(&mut bytes).unwrap();
        let payload: Value = serde_json::from_slice(&bytes).unwrap();
        assert_eq!(payload["messages"][0]["content"], "hello");
        assert_eq!(payload["stream"], true);
        socket.write_all(b"HTTP/1.1 200 OK\r\nContent-Type: Text/Event-Stream; charset=utf-8\r\nConnection: close\r\n\r\ndata: {\"type\":\"message_start\",\"message\":{}}\n\ndata: {\"type\":\"content_block_start\",\"index\":0,\"content_block\":{\"type\":\"text\",\"text\":\"first\"}}\n\n").unwrap();
        socket.flush().unwrap();
        wait.recv_timeout(Duration::from_secs(5)).unwrap();
        socket
            .write_all(b"data: {\"type\":\"message_stop\"}\n\n")
            .unwrap();
    });
    let exchange = GenerationExchange::prepare(
        Protocol::Claude,
        &base,
        "claude-opus-4-6",
        "wrkspc_test",
        &request(),
    )
    .unwrap();
    let client =
        ProviderHttpClient::new(Duration::from_secs(10), AddressPolicy::PrivateNetworkHttp)
            .unwrap();
    let response = exchange.send(&client, "example").unwrap();
    let result = exchange
        .decode_success(response, 4096, 1024, |delta| {
            assert_eq!(delta, "first");
            delivered.send(()).unwrap();
            Ok(())
        })
        .unwrap();
    peer.join().unwrap();
    assert_eq!(result.text, "first");
}

#[test]
fn gateways_can_return_bounded_json_and_invalid_credentials_fail_before_transport() {
    let endpoint = "http://127.0.0.1:1/";
    let client =
        ProviderHttpClient::new(Duration::from_secs(1), AddressPolicy::PrivateNetworkHttp).unwrap();
    for protocol in [Protocol::Responses, Protocol::MessagesGateway] {
        let exchange =
            GenerationExchange::prepare(protocol, endpoint, "model", "", &request()).unwrap();
        assert!(matches!(
            exchange.send(&client, "bad\nvalue"),
            Err(ExchangeError::InvalidCredential)
        ));
        assert!(
            GenerationExchange::prepare(protocol, endpoint, "model", "wrkspc_123", &request())
                .is_err()
        );
        let body = if protocol == Protocol::Responses {
            br#"{"id":"response"}"#.as_slice()
        } else {
            br#"{"type":"message","id":"response"}"#.as_slice()
        };
        let response = || {
            ProviderHttpResponse::new(
                200,
                ResponseHeaders::new(vec![("Content-Type".into(), "application/json".into())]),
                Box::new(Cursor::new(body)),
            )
        };
        assert_eq!(
            exchange
                .decode_success(response(), body.len(), 128, |_| panic!("unexpected delta"))
                .unwrap()
                .response_id,
            "response"
        );
        assert!(matches!(
            exchange.decode_success(response(), body.len() - 1, 128, |_| Ok(())),
            Err(ExchangeError::Http(ProviderHttpError::BodyTooLarge(_)))
        ));
    }
}

use dex_connectors_sdk::providerhttp::{ProviderHttpRequest, ProviderHttpTransport};
use std::sync::Arc;

struct RecordedExchange(Value);
impl ProviderHttpTransport for RecordedExchange {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _timeout: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let exchange = &self.0;
        assert_eq!(request.method, exchange["method"]);
        assert_eq!(
            request.url,
            format!("https://example.test{}", exchange["path"].as_str().unwrap())
        );
        assert_eq!(
            serde_json::from_slice::<Value>(&request.body).unwrap(),
            exchange["requestBody"]
        );
        let expected = exchange["requestHeaders"].as_object().unwrap();
        assert_eq!(request.headers.len(), expected.len());
        for (name, values) in expected {
            let (_, value) = request
                .headers
                .iter()
                .find(|(key, _)| key.eq_ignore_ascii_case(name))
                .unwrap();
            assert_eq!(value, values[0].as_str().unwrap());
        }
        if exchange["transportFailure"] == "before-send" {
            return Err(ProviderHttpError::Transport(
                dex_connectors_sdk::providerhttp::ProviderTransportError::new(true),
            ));
        }
        let headers = exchange["headers"]
            .as_object()
            .unwrap()
            .iter()
            .map(|(key, value)| (key.clone(), value.as_str().unwrap().to_string()))
            .collect();
        Ok(ProviderHttpResponse::new(
            exchange["status"].as_u64().unwrap() as u16,
            ResponseHeaders::new(headers),
            Box::new(Cursor::new(
                exchange["body"].as_str().unwrap().as_bytes().to_vec(),
            )),
        ))
    }
}

#[test]
fn sends_recorded_responses_and_messages_exchanges() {
    let fixture: Value = serde_json::from_str(include_str!("support/scenarios.json")).unwrap();
    let mut count = 0;
    for case in fixture["scenarios"].as_array().unwrap() {
        for recorded in case["exchanges"].as_array().into_iter().flatten() {
            let protocol = match recorded["path"].as_str() {
                Some("/responses") => Protocol::Responses,
                Some("/v1/messages") => Protocol::MessagesGateway,
                _ => continue,
            };
            let input = serde_json::from_value(case["input"].clone()).unwrap();
            let exchange = GenerationExchange::prepare(
                protocol,
                "https://example.test",
                recorded["requestBody"]["model"].as_str().unwrap(),
                "",
                &input,
            )
            .unwrap();
            let client = ProviderHttpClient::with_transport(
                Arc::new(RecordedExchange(recorded.clone())),
                Duration::from_secs(1),
            )
            .unwrap();
            let credential = recorded["requestHeaders"]["Authorization"][0]
                .as_str()
                .unwrap()
                .strip_prefix("Bearer ")
                .unwrap();
            count += 1;
            use dex_connector_superdurable_llm::query_result::{GenerationOutcome, ResponseLimits};
            use dex_connectors_sdk::{QueryAttempt, Receipt};
            let mut written = String::new();
            let model = recorded["requestBody"]["model"].as_str().unwrap();
            let outcome = GenerationOutcome::new(
                model,
                Receipt {
                    provider: "llm".into(),
                    ..Default::default()
                },
            )
            .execute(
                &exchange,
                &client,
                &input,
                credential,
                ResponseLimits {
                    body_bytes: 65536,
                    event_bytes: 4096,
                },
                |text| {
                    written.push_str(text);
                    Ok(())
                },
            );
            if let QueryAttempt::Retry {
                failure,
                retry_after_seconds,
            } = outcome
            {
                assert_eq!(case["expected"]["retry"], true);
                assert_eq!(json!(failure.kind), case["expected"]["failureKind"]);
                assert_eq!(
                    (retry_after_seconds * 1000.0) as u64,
                    case["expected"]["retryAfterMs"].as_u64().unwrap()
                );
                assert!(written.is_empty());
                continue;
            }
            assert_eq!(case["expected"]["retry"], false);
            let QueryAttempt::Branch {
                branch,
                value,
                receipt,
                failure,
            } = outcome
            else {
                panic!("unexpected retry for {}", case["name"])
            };
            assert_eq!(branch, case["expected"]["branch"]);
            assert_eq!(receipt.provider_object_id, value.response_id);
            assert_eq!(written, value.text);
            assert_eq!(
                serde_json::to_value(value).unwrap(),
                case["expected"]["output"]
            );
            assert_eq!(
                failure.map(|f| json!(f.kind)).unwrap_or(json!("")),
                case["expected"]["failureKind"]
            );
        }
    }
    assert_eq!(count, 20);
}

#[test]
fn chat_gateway_dispatches_and_decodes_the_negotiated_media_type() {
    let request = GenerationExchange::prepare(
        Protocol::ChatGateway,
        "https://example.test/v1/",
        "guest-model",
        "",
        &request(),
    )
    .unwrap();
    let cases: Vec<Value> =
        serde_json::from_str(include_str!("support/chat-completions.json")).unwrap();
    for case in cases.iter().filter(|c| {
        matches!(
            c["name"].as_str(),
            Some("typed text and usage" | "stream terminal done")
        )
    }) {
        let exchange = json!({
            "method":"POST","path":"/v1/chat/completions","status":200,
            "requestHeaders":{"Authorization":["Bearer example"],"Accept":["text/event-stream"],"Content-Type":["application/json"]},
            "requestBody":{"model":"guest-model","messages":[{"role":"user","content":"hello"}],"stream":true},
            "headers":{"Content-Type":if case["stream"]==true{"text/event-stream"}else{"application/json"}},
            "body":case["body"]
        });
        let client = ProviderHttpClient::with_transport(
            Arc::new(RecordedExchange(exchange)),
            Duration::from_secs(1),
        )
        .unwrap();
        let response = request.send(&client, "example").unwrap();
        let mut deltas = Vec::new();
        let result = request
            .decode_success(response, 65536, 4096, |delta| {
                deltas.push(delta.to_string());
                Ok(())
            })
            .unwrap();
        assert_eq!(result.text, case["expected"]["text"]);
        assert_eq!(json!(deltas), case["expected"]["deltas"]);
    }
}

#[test]
fn xai_counts_reasoning_only_when_not_already_in_the_reported_output() {
    use dex_connector_superdurable_llm::chat_provider::ChatProvider;
    let request = GenerationExchange::prepare(
        Protocol::Chat(ChatProvider::Xai),
        "https://example.test",
        "grok-4.3",
        "",
        &request(),
    )
    .unwrap();
    for (input, output, reasoning, total, expected) in [
        (2, 3, 4, 9, 7),
        (2, 7, 4, 9, 7),
        (0, 0, 4, 0, 4),
        (2, i64::MAX, 4, 0, i64::MAX),
    ] {
        let counts = json!({"prompt_tokens":input,"completion_tokens":output,"total_tokens":total,"completion_tokens_details":{"reasoning_tokens":reasoning}});
        for stream in [false, true] {
            let body = if stream {
                format!(
                    "data: {}\n\ndata: [DONE]\n\n",
                    json!({"choices":[{"delta":{"content":"Hi"},"finish_reason":"end_turn"}],"usage":counts})
                )
            } else {
                json!({"choices":[{"message":{"content":"Hi"},"finish_reason":"end_turn"}],"usage":counts}).to_string()
            };
            let media = if stream {
                "text/event-stream"
            } else {
                "application/json"
            };
            let response = ProviderHttpResponse::new(
                200,
                ResponseHeaders::new(vec![("Content-Type".into(), media.into())]),
                Box::new(Cursor::new(body.into_bytes())),
            );
            let decoded = request
                .decode_success(response, 65536, 4096, |_| Ok(()))
                .unwrap();
            assert_eq!(decoded.usage.output_tokens, expected);
        }
    }
}

#[test]
fn receipts_use_only_safe_headers_declared_by_the_dialect() {
    use dex_connector_superdurable_llm::query_result::{GenerationOutcome, ResponseLimits};
    use dex_connectors_sdk::{QueryAttempt, Receipt};
    let input = request();
    for (protocol, status, expected_id, expected_count) in [
        (Protocol::Responses, 200, "req-safe", 1),
        (Protocol::Responses, 401, "req-safe", 1),
        (Protocol::Gemini, 401, "req-safe", 0),
        (Protocol::MessagesGateway, 401, "", 0),
    ] {
        let exchange = GenerationExchange::prepare(
            protocol,
            "https://example.test",
            "gemini-2.5-flash",
            "",
            &input,
        )
        .unwrap();
        let headers = ResponseHeaders::new(
            [
                ("X-Request-Id", "  req-safe  "),
                ("X-Goog-Request-Id", "echo-key"),
                ("request-id", "bad id"),
                ("x-ratelimit-remaining-requests", "  3 of 5  "),
                ("x-ratelimit-limit-tokens", "echo-key"),
                ("x-ratelimit-reset-requests", "bad\rvalue"),
                ("x-ratelimit-remaining-tokens", &"0".repeat(257)),
                ("x-unlisted", "private"),
            ]
            .into_iter()
            .map(|(k, v)| (k.to_owned(), v.to_owned()))
            .collect(),
        );
        let body = if status == 200 {
            br#"{"status":"completed","output":[{"type":"message","content":[{"type":"output_text","text":"hello"}]}]}"#.as_slice()
        } else {
            b"{}"
        };
        let response = ProviderHttpResponse::new(status, headers, Box::new(Cursor::new(body)));
        let attempt = GenerationOutcome::new(
            "gemini-2.5-flash",
            Receipt {
                provider: "llm".into(),
                ..Default::default()
            },
        )
        .read_response(
            &exchange,
            response,
            &input,
            "echo-key",
            ResponseLimits {
                body_bytes: 4096,
                event_bytes: 512,
            },
            |_| Ok(()),
        );
        let QueryAttempt::Branch {
            branch, receipt, ..
        } = attempt
        else {
            panic!("unexpected retry")
        };
        assert_eq!(
            branch,
            if status == 200 {
                "generated"
            } else {
                "providerRejected"
            }
        );
        assert_eq!(receipt.provider_request_id, expected_id);
        assert_eq!(receipt.metadata.len(), expected_count);
        if expected_count > 0 {
            assert_eq!(receipt.metadata["x-ratelimit-remaining-requests"], "3 of 5");
        }
    }
}

#[test]
fn named_connections_prepare_requests_and_honor_regional_limits() {
    use dex_connector_superdurable_llm::named_provider::NamedProvider;
    for provider in [
        "openai",
        "anthropic",
        "gemini",
        "qwen",
        "deepseek",
        "meta",
        "mistral",
        "kimi",
        "xai",
    ] {
        let connection = NamedProvider::resolve(provider, "", "", 0).unwrap();
        connection.prepare("", &request()).unwrap();
        let deep = provider == "deepseek";
        assert_eq!(
            connection.request_timeout.as_secs(),
            if deep { 1170 } else { 870 }
        );
        assert_eq!(
            connection.max_response_bytes,
            if deep { 64 << 20 } else { 8 << 20 }
        );
        assert!(NamedProvider::resolve(provider, "invalid", "", 0).is_err());
    }
    for (provider, region, endpoint) in [
        ("mistral", "eu", "https://api.eu.mistral.ai/v1"),
        ("mistral", "us", "https://api.us.mistral.ai/v1"),
        ("xai", "us", "https://us.api.x.ai/v1"),
        ("kimi", "china", "https://api.moonshot.cn/v1"),
        (
            "qwen",
            "hong-kong",
            "https://cn-hongkong.dashscope.aliyuncs.com/compatible-mode/v1",
        ),
        (
            "qwen",
            "china",
            "https://dashscope.aliyuncs.com/compatible-mode/v1",
        ),
    ] {
        let connection = NamedProvider::resolve(provider, region, " override ", 17).unwrap();
        assert_eq!(
            (
                connection.base_url,
                connection.model.as_str(),
                connection.max_response_bytes
            ),
            (endpoint, "override", 17)
        );
    }
    assert_eq!(
        NamedProvider::resolve("gemini", "global", " models/gemini-2 ", 0)
            .unwrap()
            .model,
        "gemini-2"
    );
    assert!(NamedProvider::resolve("gemini", "", "models/unknown/submodel", 0).is_err());
    assert!(NamedProvider::resolve("openai", "", "", -1).is_err());
    assert!(NamedProvider::resolve("openai-compatible", "", "", 0).is_err());
}

#[test]
fn connection_model_picker_checks_canonical_ids_and_context_windows() {
    use dex_connector_superdurable_llm::named_provider::NamedProvider;
    let resolve = |provider, model, models: &[&str], windows: &[&str]| {
        let owned = |items: &[&str]| {
            items
                .iter()
                .map(|item| item.to_string())
                .collect::<Vec<_>>()
        };
        NamedProvider::resolve_with_model_list(
            provider,
            "",
            model,
            0,
            &owned(models),
            &owned(windows),
        )
    };
    resolve(
        "openai",
        "",
        &["gpt-6-sol", "gateway=model"],
        &["gateway=model= 100000000 "],
    )
    .unwrap();
    let connection = resolve(
        "gemini",
        "",
        &["models/gemini-3.5-flash-lite"],
        &["gemini-3.5-flash-lite=1"],
    )
    .unwrap();
    let mut override_model = request();
    override_model.model = "unlisted-model".into();
    connection.prepare("", &override_model).unwrap();
    for (models, windows, message) in [
        (
            vec!["gpt-6-sol", "sensitive model"],
            vec![],
            "models entry 2",
        ),
        (vec!["gpt-6-sol", " gpt-6-sol "], vec![], "entry 2 repeats"),
        (vec!["other"], vec![], "must be one"),
        (vec![], vec!["other=1"], "entry 1 names"),
        (vec!["gpt-6-sol"], vec!["gpt-6-sol"], "<model ID>=<tokens>"),
        (
            vec!["gpt-6-sol"],
            vec!["gpt-6-sol=1", "gpt-6-sol=2"],
            "entry 2 repeats",
        ),
        (vec!["model"; 101], vec![], "more than 100"),
    ] {
        let error = resolve("openai", "", &models, &windows).err().unwrap();
        assert!(error.message().contains(message));
        assert!(!error.message().contains("sensitive model"));
    }
    for tokens in ["0", "-1", "1.5", "100000001", "0000000001", "+1", "１"] {
        assert!(
            resolve(
                "openai",
                "",
                &["gpt-6-sol"],
                &[&format!("gpt-6-sol={tokens}")]
            )
            .is_err()
        );
    }
    assert!(resolve("gemini", "x", &["models/x", "x"], &[]).is_err());
}

#[test]
fn configured_gateways_send_to_the_selected_protocol_root() {
    use dex_connector_superdurable_llm::gateway::Gateway;
    for (provider, api, root, path) in [
        (
            "openai-compatible",
            "",
            "/custom/v1",
            "/custom/v1/chat/completions",
        ),
        (
            "openai-compatible",
            "responses",
            "/custom/v1",
            "/custom/v1/responses",
        ),
        ("anthropic-compatible", "", "/custom", "/custom/v1/messages"),
    ] {
        let listener = TcpListener::bind("127.0.0.1:0").unwrap();
        let url = format!(" http://{}{root}/ ", listener.local_addr().unwrap());
        let gateway = Gateway::resolve(
            provider,
            &url,
            " gateway=model ",
            api,
            &["gateway=model".into()],
            &["gateway=model=20".into()],
        )
        .unwrap();
        let peer = thread::spawn(move || {
            let (mut socket, _) = listener.accept().unwrap();
            let mut reader = BufReader::new(&mut socket);
            let mut line = String::new();
            reader.read_line(&mut line).unwrap();
            assert_eq!(line, format!("POST {path} HTTP/1.1\r\n"));
            let mut length = None;
            loop {
                line.clear();
                assert_ne!(reader.read_line(&mut line).unwrap(), 0);
                if line == "\r\n" {
                    break;
                }
                let (key, value) = line.split_once(':').unwrap();
                if key.eq_ignore_ascii_case("content-length") {
                    length = Some(value.trim().parse::<usize>().unwrap());
                }
            }
            let mut body = vec![0; length.unwrap()];
            reader.read_exact(&mut body).unwrap();
            assert_eq!(
                serde_json::from_slice::<Value>(&body).unwrap()["model"],
                "gateway=model"
            );
            let reply = match path {
                "/custom/v1/chat/completions" => {
                    r#"{"choices":[{"message":{"role":"assistant","content":"hello"},"finish_reason":"stop"}]}"#
                }
                "/custom/v1/responses" => {
                    r#"{"status":"completed","output":[{"type":"message","content":[{"type":"output_text","text":"hello"}]}]}"#
                }
                _ => {
                    r#"{"type":"message","stop_reason":"end_turn","content":[{"type":"text","text":"hello"}]}"#
                }
            };
            write!(socket,"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{reply}",reply.len()).unwrap();
        });
        assert_eq!(
            gateway.http_client().unwrap().address_policy(),
            Some(AddressPolicy::LoopbackOnly)
        );
        let config = json!({"provider":provider,"baseUrl":url,"model":" gateway=model ","models":["gateway=model"],"modelContextWindowTokens":["gateway=model=20"],"openaiCompatibleApi":api});
        let connection =
            dex_connector_superdurable_llm::connection::GenerationConnection::from_configuration(
                config,
            )
            .unwrap();
        let mut streamed = String::new();
        let result = connection.generate_text(&request(), "test", Default::default(), |part| {
            streamed.push_str(part);
            Ok(())
        });
        let dex_connectors_sdk::QueryAttempt::Branch {
            branch,
            value,
            receipt,
            ..
        } = result
        else {
            panic!("unexpected retry")
        };
        assert_eq!(branch, "generated");
        assert_eq!(value.text, "hello");
        assert_eq!(streamed, "hello");
        assert_eq!(receipt.provider, provider);
        peer.join().unwrap();
    }
}

#[test]
fn gateway_configuration_rejects_invalid_roots_and_limits_loopback_dials() {
    use dex_connector_superdurable_llm::gateway::Gateway;
    use dex_connectors_sdk::providerhttp::address_refusal_reason;
    for (provider, url, model, api) in [
        ("openai-compatible", "https://example.test", "x", ""),
        ("anthropic-compatible", "https://example.test/v1", "x", ""),
        (
            "anthropic-compatible",
            "https://example.test/messages",
            "x",
            "",
        ),
        (
            "anthropic-compatible",
            "https://example.test",
            "x",
            "responses",
        ),
        ("openai-compatible", "https://example.test/v1", "", ""),
        ("openai-compatible", "http://example.test/v1", "x", ""),
        ("openai-compatible", "https://10.0.0.1/v1", "x", ""),
        ("openai-compatible", "https://[fd00:ec2::254]/v1", "x", ""),
        (
            "openai-compatible",
            "https://example.test/v1?key=sentinel",
            "x",
            "",
        ),
    ] {
        let error = Gateway::resolve(provider, url, model, api, &[], &[])
            .err()
            .unwrap();
        assert!(!error.message().contains("sentinel"));
    }
    assert_eq!(
        Gateway::resolve(
            "anthropic-compatible",
            "https://example.test",
            "x",
            "",
            &[],
            &[]
        )
        .unwrap()
        .http_client()
        .unwrap()
        .address_policy(),
        Some(AddressPolicy::PublicHttps)
    );
    for address in ["8.8.8.8", "10.0.0.1", "::", "169.254.169.254"] {
        assert!(
            address_refusal_reason(
                address.parse().unwrap(),
                "https",
                AddressPolicy::LoopbackOnly
            )
            .is_some()
        );
    }
}

#[test]
fn manifest_configuration_routes_recorded_defects_before_dispatch() {
    use dex_connector_superdurable_llm::connection::GenerationConnection;
    use dex_connectors_sdk::{QueryAttempt, Receipt};
    let fixture: Value = serde_json::from_str(include_str!("support/scenarios.json")).unwrap();
    let mut count = 0;
    for case in fixture["scenarios"]
        .as_array()
        .unwrap()
        .iter()
        .filter(|s| s["expected"]["branch"] == "defect")
    {
        let config = if case["name"] == "defect-all-fields" {
            json!({"provider":"openai"})
        } else {
            json!({"provider":"anthropic-compatible","baseUrl":"http://127.0.0.1:1","model":"gateway-model"})
        };
        let connection = GenerationConnection::from_configuration(config.clone()).unwrap();
        let result = connection.generate_text(
            &serde_json::from_value(case["input"].clone()).unwrap(),
            "",
            Receipt::default(),
            |_| panic!("unexpected stream output"),
        );
        let QueryAttempt::Branch {
            branch,
            value,
            receipt,
            failure,
        } = result
        else {
            panic!("unexpected retry")
        };
        assert_eq!(receipt.provider, config["provider"]);
        assert_eq!(branch, case["expected"]["branch"]);
        assert_eq!(json!(value), case["expected"]["output"]);
        assert_eq!(
            json!(failure.unwrap().kind),
            case["expected"]["failureKind"]
        );
        count += 1;
    }
    assert_eq!(count, 2);
    for config in [
        json!({"provider":"openai","baseUrl":" "}),
        json!({"provider":"openai","openaiCompatibleApi":"responses"}),
        json!({"provider":"gemini","anthropicWorkspaceId":"wrkspc_test"}),
        json!({"provider":"anthropic","anthropicWorkspaceId":"invalid"}),
        json!({"provider":"openai","maxResponseBytes":"1"}),
        json!({"provider":"anthropic-compatible","model":"m","baseUrl":"https://example.test","region":"us"}),
        json!({"provider":"openai","api_key":"sentinel"}),
    ] {
        assert!(GenerationConnection::from_configuration(config).is_err());
    }
}
