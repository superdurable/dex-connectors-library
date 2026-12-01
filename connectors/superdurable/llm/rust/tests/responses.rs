// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_superdurable_llm::{
    encode_responses_request,
    responses::{DecodeError, decode_body, decode_stream},
};
use dex_connectors_sdk::{
    providerhttp::{EventStreamError, ServerSentEventReader},
    textgen::TextGenerationRequest,
};
use serde_json::{Value, json};

#[test]
fn matches_the_go_responses_request_and_result_fields() {
    let fixture: Value =
        serde_json::from_str(include_str!("support/scenarios.json")).expect("recording");
    let mut exchanges = 0;
    for case in fixture["scenarios"].as_array().expect("cases") {
        let exchange = &case["exchanges"][0];
        if exchange["path"] != "/responses" {
            continue;
        }
        let expected = &exchange["requestBody"];
        let request: TextGenerationRequest =
            serde_json::from_value(case["input"].clone()).expect("input");
        let encoded =
            encode_responses_request(&request, expected["model"].as_str().expect("model"))
                .expect("valid request");
        assert_eq!(encoded, *expected, "{}", case["name"]);
        exchanges += 1;
        if exchange["status"] != 200 {
            continue;
        }
        let result = decode_body(exchange["body"].as_str().expect("body").as_bytes())
            .expect("valid JSON envelope");
        let expected = &case["expected"]["output"];
        assert_eq!(result.text, expected["text"]);
        assert_eq!(
            result.served_model,
            expected["servedModel"].as_str().unwrap_or("")
        );
        assert_eq!(
            result.response_id,
            expected["responseId"].as_str().unwrap_or("")
        );
        assert_eq!(
            result.provider_finish_reason,
            expected["providerFinishReason"].as_str().unwrap_or("")
        );
        assert_eq!(
            serde_json::to_value(result.usage.complete().expect("valid usage")).expect("usage"),
            expected["usage"]
        );
    }
    assert_eq!(exchanges, 13);
}

#[test]
fn respects_snapshot_family_rules_and_preserves_original_schema() {
    let mut input:TextGenerationRequest=serde_json::from_value(json!({"messages":[{"role":"user","text":"x"}],"temperature":0,"structuredOutput":{"name":"out","schema":{"type":"object","properties":{"name":{"type":"string","maxLength":4,"description":"Name"}},"required":["name"],"additionalProperties":false}}})).expect("input");
    assert!(encode_responses_request(&input, "gpt-6-sol-2026-10-01").is_err());
    input.reasoning_effort = "none".into();
    assert!(encode_responses_request(&input, "gpt-6-sol-2026-10-01").is_ok());
    let prepared = encode_responses_request(&input, "ft:custom").expect("fine-tune");
    assert_eq!(
        prepared["text"]["format"]["schema"]["properties"]["name"]["description"],
        "Name (maxLength: 4)"
    );
    assert!(
        input
            .extract_structured_answer(r#"{"name":"abcde"}"#)
            .is_err()
    );
    input.reasoning_effort = "high".into();
    input.temperature = None;
    assert!(
        encode_responses_request(&input, "gpt-5.5-pro")
            .expect("non-streaming")
            .get("stream")
            .is_none()
    );
}

#[test]
fn consumes_deltas_and_requires_a_terminal_event() {
    let delta = "data: {\"type\":\"response.output_text.delta\",\"delta\":\"yellow\"}\r\n\r\n";
    let terminal = "data: {\"type\":\"response.completed\",\"response\":{\"id\":\"r\",\"status\":\"completed\"}}\n\n";
    let input = format!(": keepalive\n\n{delta}{terminal}");
    let mut deltas = Vec::new();
    let mut reader = ServerSentEventReader::new(input.as_bytes(), input.len(), 1024);
    let result = decode_stream(&mut reader, |part| {
        deltas.push(part.to_string());
        Ok(())
    })
    .expect("completed");
    assert_eq!(deltas, ["yellow"]);
    assert_eq!(result.text, "yellow");
    let incomplete = delta.trim_end();
    let mut reader = ServerSentEventReader::new(incomplete.as_bytes(), 1024, 1024);
    assert!(matches!(
        decode_stream(&mut reader, |_| panic!("incomplete SSE")),
        Err(DecodeError::UnexpectedEnd)
    ));
    let mut reader = ServerSentEventReader::new(input.as_bytes(), 1, 1024);
    assert!(matches!(
        decode_stream(&mut reader, |_| Ok(())),
        Err(DecodeError::Stream(EventStreamError::StreamTooLarge))
    ));
    let mut reader = ServerSentEventReader::new(input.as_bytes(), 1024, 4);
    assert!(matches!(
        decode_stream(&mut reader, |_| Ok(())),
        Err(DecodeError::Stream(EventStreamError::EventTooLarge))
    ));
    let failed=b"data: {\"type\":\"response.failed\",\"response\":{\"error\":{\"code\":\"server_error\",\"message\":\"private\"}}}\n\n";
    assert!(
        matches!(decode_stream(&mut ServerSentEventReader::new(&failed[..],1024,1024),|_|Ok(())),Err(DecodeError::Reported(tokens)) if tokens==["server_error"])
    );
    assert!(matches!(
        decode_body(br#"{"usage":{"input_tokens":"private"}}"#),
        Err(DecodeError::InvalidResponse)
    ));
}

#[test]
fn terminal_content_overrides_streaming_and_hides_reasoning() {
    let data = "data: {\"type\":\"response.output_text.delta\",\"delta\":\"draft\"}\n\ndata: {\"type\":\"response.completed\",\"response\":{\"output\":[{\"type\":\"reasoning\",\"content\":[{\"type\":\"output_text\",\"text\":\"hidden\"}]},{\"type\":\"message\",\"content\":[{\"type\":\"output_text\",\"text\":\"final\"},{\"type\":\"refusal\"}]}]}}\n\n";
    let result = decode_stream(
        &mut ServerSentEventReader::new(data.as_bytes(), 8192, 2048),
        |_| Ok(()),
    )
    .expect("final output");
    assert!(result.is_refusal);
    assert_eq!(result.text, "final");
}

#[test]
fn a_live_stream_delivers_text_before_the_provider_finishes() {
    use std::{
        io::Write,
        net::{TcpListener, TcpStream},
        sync::mpsc,
        time::Duration,
    };
    let listener = TcpListener::bind("127.0.0.1:0").expect("loopback listener");
    let address = listener.local_addr().expect("address");
    let (delta_sent, delta_received) = mpsc::channel();
    std::thread::scope(|scope| {
        let producer=scope.spawn(move||{
            let (mut stream,_)=listener.accept().expect("accepted connection");
            stream.write_all(b": ping\r\nevent: progress\r\ndata: {\"type\":\"response.output_text.delta\",\r\ndata: \"delta\":\"first\"}\r\n\r\n").expect("send delta");
            assert_eq!(delta_received.recv_timeout(Duration::from_secs(3)).expect("incremental delivery"),"first");
            stream.write_all(b"data: {\"type\":\"response.completed\",\"response\":{\"status\":\"completed\"}}\n\n").expect("send terminal response");
        });
        let stream = TcpStream::connect(address).expect("connect provider");
        stream
            .set_read_timeout(Some(Duration::from_secs(5)))
            .expect("read timeout");
        let result = decode_stream(
            &mut ServerSentEventReader::new(stream, 4096, 1024),
            |text| {
                delta_sent
                    .send(text.to_owned())
                    .map_err(|_| DecodeError::DeltaWrite)
            },
        )
        .expect("terminal result");
        assert_eq!(result.text, "first");
        producer.join().expect("provider exits");
    });
}

#[test]
fn provider_errors_preserve_status_and_token_precedence() {
    use dex_connector_superdurable_llm::responses::classify_error;
    use dex_connectors_sdk::{FailureKind::*, textgen::ErrorOutcome::*};
    for (status, token, expected) in [
        (
            Some(429),
            "insufficient_quota",
            ProviderRejected(QuotaExhausted),
        ),
        (Some(429), "unknown", Retry(RateLimit)),
        (Some(503), "", Retry(Availability)),
        (
            Some(501),
            "server_error",
            ProviderRejected(ProviderRejection),
        ),
        (Some(403), "misalignment_policy_violation", Blocked),
        (None, "server_error", Retry(Availability)),
        (None, "insufficient_quota", InvalidResponse),
        (Some(404), "", ProviderRejected(NotFound)),
        (Some(302), "", InvalidResponse),
    ] {
        assert_eq!(classify_error(status, &[token.to_owned()]), expected);
    }
}

#[test]
fn sse_limits_count_field_bytes_and_blank_keepalives() {
    let wire = b"event: ignored\nid: unused\n\nevent: first\nevent: last\ndata:\ndata:  two\n\n";
    let mut reader = ServerSentEventReader::new(&wire[..], wire.len(), 256);
    let event = reader.read_event().expect("valid fields").expect("event");
    assert_eq!(event.event_type, "last");
    assert_eq!(event.data, "\n two");
    assert!(reader.read_event().expect("clean EOF").is_none());
    let mut reader = ServerSentEventReader::new(&b"x:3\ny:4\ndata: a\n\n"[..], 99, 12);
    assert!(matches!(
        reader.read_event(),
        Err(EventStreamError::EventTooLarge)
    ));
    let mut reader = ServerSentEventReader::new(&b"\n\n\n"[..], 2, 8);
    assert!(matches!(
        reader.read_event(),
        Err(EventStreamError::StreamTooLarge)
    ));
}
