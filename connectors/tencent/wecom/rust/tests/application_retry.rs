// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_tencent_wecom::{Client, Credentials, SendApplicationMessageInput};
use dex_connectors_sdk::{
    CallId, ConnectionRef, OperationOutcome, OperationRef, SecretString, StaticCredentialProvider,
    connectormock::ReplayStepAttempt, providerhttp::*, run_mutation,
};
use std::{
    collections::{HashMap, VecDeque},
    io::Cursor,
    sync::{Arc, Mutex},
    time::{Duration, SystemTime},
};

struct Exchanges(Mutex<VecDeque<(&'static str, u16, &'static str)>>);
impl ProviderHttpTransport for Exchanges {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let (method, status, body) = self
            .0
            .lock()
            .unwrap()
            .pop_front()
            .expect("unexpected WeCom request");
        assert_eq!(request.method, method);
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![]),
            Box::new(Cursor::new(body)),
        ))
    }
}
const TOKEN: (&str, u16, &str) = (
    "GET",
    200,
    r#"{"errcode":0,"access_token":"test-token","expires_in":7200}"#,
);
const ACCEPTED: (&str, u16, &str) = ("POST", 200, r#"{"errcode":0,"msgid":"accepted"}"#);

fn run(exchanges: Vec<(&'static str, u16, &'static str)>, attempts: &[(Duration, &str)]) {
    let provider = Arc::new(Exchanges(Mutex::new(exchanges.into())));
    let connection = ConnectionRef::new("wecom", "wecom-app");
    let credentials = Credentials::Application {
        corp_id: "corp".into(),
        agent_id: "1".into(),
        corp_secret: SecretString::new("test-secret"),
    };
    let client = Arc::new(
        Client::with_http_client(
            "https://qyapi.weixin.qq.com",
            512,
            Arc::new(StaticCredentialProvider::new(HashMap::from([(
                connection.clone(),
                credentials,
            )]))),
            ProviderHttpClient::with_transport(provider.clone(), Duration::from_secs(5)).unwrap(),
        )
        .unwrap(),
    );
    let operation = client.send_application_message();
    let mut checkpoint = None;
    for (index, (age, expected)) in attempts.iter().enumerate() {
        let step = ReplayStepAttempt::new_with_first_attempt_at(
            "flow",
            index as u32 + 1,
            checkpoint.clone(),
            SystemTime::now() - *age,
        )
        .unwrap();
        let call = step
            .new_call(
                CallId::new("52266001-7000-4000-8000-000000000001"),
                connection.clone(),
                OperationRef::new("wecom", "sendApplicationMessage"),
            )
            .unwrap();
        let input = SendApplicationMessageInput {
            message_type: "text".into(),
            to_all_members: true,
            content: "example".into(),
            ..Default::default()
        };
        match run_mutation(&operation, &call, &input) {
            OperationOutcome::Retry(_) => assert_eq!(*expected, "retry"),
            OperationOutcome::Completed(result) => {
                assert_eq!(&result.branch, expected);
                if *expected == "sent" {
                    assert_eq!(result.value.unwrap().message_id, "accepted");
                }
            }
        }
        if let Some(written) = step.written_heartbeat() {
            checkpoint = Some(written);
        }
    }
    assert!(provider.0.lock().unwrap().is_empty());
}

#[test]
fn cutoff_blocks_only_possible_duplicates_and_restores_confirmed_sends() {
    let recent = Duration::ZERO;
    let expired = Duration::from_secs(230 * 60);
    run(
        vec![TOKEN, ("POST", 500, "")],
        &[(recent, "retry"), (expired, "uncertain")],
    );
    run(
        vec![TOKEN, ("POST", 503, ""), ACCEPTED],
        &[(recent, "retry"), (expired, "sent"), (expired, "sent")],
    );
}
#[test]
fn a_refresh_failure_preserves_the_claim_from_an_earlier_lost_reply() {
    let recent = Duration::ZERO;
    run(
        vec![
            TOKEN,
            ("POST", 500, ""),
            ("POST", 200, r#"{"errcode":42001}"#),
            ("GET", 503, ""),
            TOKEN,
            ("POST", 403, "denied"),
        ],
        &[
            (recent, "retry"),
            (recent, "retry"),
            (recent, "retry"),
            (recent, "uncertain"),
        ],
    );
}
