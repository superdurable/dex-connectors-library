// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_meta_whatsapp_business::{Client, Credentials, SendTextMessageInput};
use dex_connectors_sdk::{
    Call, CallId, ConnectionRef, CredentialError, CredentialProvider, FailureKind,
    OperationOutcome, OperationRef, SecretString, connectormock::ReplayStepAttempt,
    projectconfig::ProjectConfigError, providerhttp::*, run_mutation,
};
use serde_json::Value;
use std::{
    io::{self, Read},
    sync::{
        Arc,
        atomic::{AtomicUsize, Ordering},
    },
    time::Duration,
};

struct InterruptedBody;
impl Read for InterruptedBody {
    fn read(&mut self, _: &mut [u8]) -> io::Result<usize> {
        Err(io::Error::other("private-access-token"))
    }
}
enum Answer {
    Body(u16, &'static str),
    Interrupted,
}
struct Provider {
    calls: AtomicUsize,
    answers: Vec<Answer>,
}
impl ProviderHttpTransport for Provider {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let index = self.calls.fetch_add(1, Ordering::SeqCst);
        assert_eq!(request.url, "https://graph.facebook.com/v25.0/123/messages");
        let (status, reader): (u16, Box<dyn Read + Send>) = match self.answers[index] {
            Answer::Body(status, value) => (status, Box::new(io::Cursor::new(value.as_bytes()))),
            Answer::Interrupted => (200, Box::new(InterruptedBody)),
        };
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![]),
            reader,
        ))
    }
}
struct Material(AtomicUsize);
impl CredentialProvider<Credentials> for Material {
    fn resolve(&self, _: &Call<'_>) -> Result<Credentials, CredentialError> {
        match self.0.load(Ordering::SeqCst) {
            0 => Ok(Credentials {
                access_token: SecretString::new("private-access-token"),
            }),
            1 => Err(Box::new(ProjectConfigError::BrokerUnavailable(
                "private-access-token".into(),
            ))),
            _ => Err(Box::new(ProjectConfigError::ConnectionNotSelected)),
        }
    }
}
struct Posting {
    client: Arc<Client>,
    material: Arc<Material>,
    provider: Arc<Provider>,
    checkpoint: Option<Value>,
    attempt: u32,
    id: CallId,
}
impl Posting {
    fn new(answers: Vec<Answer>, id: &str) -> Self {
        let provider = Arc::new(Provider {
            answers,
            calls: AtomicUsize::new(0),
        });
        let material = Arc::new(Material(AtomicUsize::new(0)));
        let client = Client::with_http_client(
            "https://graph.facebook.com/v25.0",
            256,
            material.clone(),
            ProviderHttpClient::with_transport(provider.clone(), Duration::from_secs(10)).unwrap(),
        )
        .unwrap();
        Self {
            client: Arc::new(client),
            provider,
            material,
            checkpoint: None,
            attempt: 0,
            id: CallId::new(id),
        }
    }
    fn post(&mut self, cap: u32) -> (String, Option<FailureKind>) {
        self.attempt += 1;
        let step =
            ReplayStepAttempt::new("messages", self.attempt, self.checkpoint.clone()).unwrap();
        let call = step
            .new_call(
                self.id.clone(),
                ConnectionRef::new("whatsapp-business", "whatsapp-business"),
                OperationRef::new("whatsapp-business", "sendTextMessage"),
            )
            .unwrap()
            .with_max_sends_override(cap);
        let input = SendTextMessageInput {
            phone_number_id: "123".into(),
            recipient: "123456".into(),
            text: "部署完成".into(),
        };
        let result = run_mutation(&self.client.send_text_message(), &call, &input);
        if let Some(written) = step.written_heartbeat() {
            self.checkpoint = Some(written);
        }
        match result {
            OperationOutcome::Retry(error) => {
                assert!(!error.failure().message.contains("private-access-token"));
                ("retry".into(), Some(error.failure().kind))
            }
            OperationOutcome::Completed(result) => {
                if result.branch == "sent" {
                    assert_eq!(result.value.unwrap().message_id, "wamid.accepted");
                }
                let kind = result.failure.map(|f| {
                    assert!(!f.message.contains("private-access-token"));
                    f.kind
                });
                (result.branch, kind)
            }
        }
    }
}
#[test]
fn restores_acceptance_before_reading_credentials() {
    let mut posting = Posting::new(
        vec![Answer::Body(
            200,
            r#"{"messages":[{"id":"wamid.accepted"}],"messaging_product":"whatsapp"}"#,
        )],
        "52266001-7000-4000-8000-000000000001",
    );
    assert_eq!(posting.post(3), ("sent".into(), None));
    posting.material.0.store(2, Ordering::SeqCst);
    assert_eq!(posting.post(3), ("sent".into(), None));
    assert_eq!(posting.provider.calls.load(Ordering::SeqCst), 1);
}
#[test]
fn retains_prior_claim_across_a_transient_credential_failure() {
    let mut posting = Posting::new(
        vec![Answer::Body(500, ""), Answer::Body(403, "forbidden")],
        "52266001-7000-4000-8000-000000000002",
    );
    assert_eq!(
        posting.post(3),
        ("retry".into(), Some(FailureKind::Availability))
    );
    let claim = posting.checkpoint.clone();
    posting.material.0.store(1, Ordering::SeqCst);
    assert_eq!(
        posting.post(3),
        ("retry".into(), Some(FailureKind::Authentication))
    );
    assert_eq!(posting.checkpoint, claim);
    posting.material.0.store(0, Ordering::SeqCst);
    assert_eq!(
        posting.post(3),
        ("uncertain".into(), Some(FailureKind::Authorization))
    );
    assert_eq!(posting.provider.calls.load(Ordering::SeqCst), 2);
}
#[test]
fn never_reposts_after_a_broken_success_body() {
    let mut posting = Posting::new(
        vec![Answer::Interrupted],
        "52266001-7000-4000-8000-000000000003",
    );
    assert_eq!(
        posting.post(3),
        ("uncertain".into(), Some(FailureKind::Transport))
    );
}
#[test]
fn respects_cap_on_contradictory_http_refusal() {
    let mut posting = Posting::new(
        vec![Answer::Body(
            403,
            r#"{"messages":[{"id":"wamid.accepted"}],"messaging_product":"whatsapp"}"#,
        )],
        "52266001-7000-4000-8000-000000000004",
    );
    assert_eq!(
        posting.post(1),
        ("uncertain".into(), Some(FailureKind::Protocol))
    );
}
