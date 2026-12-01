// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_superdurable_webhook::{
    Client, SendEventInput, SendEventOperation, SendEventOutput, new_send_event_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "webhook-form";

// dex:group group-id:webhook group-label:"Webhook"
// dex:explanation text:"Return the Webhook operation result."
struct ReturnRecord;

impl Step for ReturnRecord {
    type Input = MutationResult<Option<SendEventOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SendEventFlow {
    write: MutationStep<SendEventInput, SendEventOperation>,
    complete: ReturnRecord,
}

impl SendEventFlow {
    fn new(operation: SendEventOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRecord;
        let config = MutationStepConfig::new(
            "SendEvent",
            StepAnnotations::new(
                "webhook",
                "Webhook",
                "Sign the JSON event and deliver it to the configured HTTPS receiver.",
            ),
            operation,
            ConnectionRef::new("webhook", CONNECTION_NAME),
            |input: &SendEventInput| input.clone(),
            BTreeMap::from([("delivered".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            write: new_send_event_step(config)?,
            complete,
        })
    }
}

impl Flow for SendEventFlow {
    type StartInput = SendEventInput;

    fn flow_type(&self) -> &'static str {
        "RustWebhookSendEvent"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SendEventFlow::new(client.send_event())?)
}

#[cfg(test)]
mod tests {
    use super::*;
    use base64::{Engine, engine::general_purpose::STANDARD};
    use dex_connector_superdurable_webhook::{Config, Credentials};
    use dex_connectors_sdk::{SecretString, StaticCredentialProvider, providerhttp::*};
    use hmac::{Hmac, Mac};
    use sha2::Sha256;
    use std::{
        collections::HashMap,
        io::Cursor,
        sync::Mutex,
        time::{Duration, UNIX_EPOCH},
    };
    const SECRET: &str = "local-test-key";

    #[derive(Default)]
    struct Receiver {
        deliveries: Mutex<Vec<(String, String)>>,
    }
    impl ProviderHttpTransport for Receiver {
        fn send(
            &self,
            request: &ProviderHttpRequest,
            _: Duration,
        ) -> Result<ProviderHttpResponse, ProviderHttpError> {
            assert_eq!(request.url, "https://receiver.example/events");
            assert_eq!(request.method, "POST");
            let header = |name: &str| {
                request
                    .headers
                    .iter()
                    .find(|(k, _)| k.eq_ignore_ascii_case(name))
                    .unwrap()
                    .1
                    .as_str()
            };
            let id = header("Webhook-Id");
            let stamp = header("Webhook-Timestamp");
            let mut mac = Hmac::<Sha256>::new_from_slice(SECRET.as_bytes()).unwrap();
            mac.update(format!("{id}.{stamp}.").as_bytes());
            mac.update(&request.body);
            mac.verify_slice(
                &STANDARD
                    .decode(header("Webhook-Signature").strip_prefix("v1,").unwrap())
                    .unwrap(),
            )
            .unwrap();
            assert_eq!(request.body, br#"{"type":"form.submitted"}"#);
            let mut deliveries = self.deliveries.lock().unwrap();
            let status = if deliveries.is_empty() { 503 } else { 202 };
            deliveries.push((id.into(), stamp.into()));
            Ok(ProviderHttpResponse::new(
                status,
                ResponseHeaders::new(vec![]),
                Box::new(Cursor::new(b"private receiver response")),
            ))
        }
    }
    #[test]
    fn receiver_validates_signatures_and_stable_id_on_dex_retry() -> Result<(), Box<dyn Error>> {
        let receiver = Arc::new(Receiver::default());
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            ConnectionRef::new("webhook", CONNECTION_NAME),
            Credentials {
                signing_secret: SecretString::new(SECRET),
            },
        )]));
        let ticks = std::sync::atomic::AtomicU64::new(1790769600);
        let clock = Arc::new(move || {
            UNIX_EPOCH
                + Duration::from_secs(ticks.fetch_add(1, std::sync::atomic::Ordering::Relaxed))
        });
        let config = Config {
            delivery_url: "https://receiver.example/events".into(),
            ..Default::default()
        };
        let client = Arc::new(Client::with_http_client(
            config,
            Arc::new(credentials),
            ProviderHttpClient::with_transport(receiver.clone(), Duration::from_secs(25))?,
            clock,
        )?);
        let input = serde_json::from_str(r#"{"payload":{"type":"form.submitted"}}"#)?;
        let output: SendEventOutput =
            support::read_once(|| SendEventFlow::new(client.send_event()), input)?;
        assert_eq!(output.status_code, Some(202));
        let deliveries = receiver.deliveries.lock().unwrap();
        assert_eq!(deliveries.len(), 2);
        assert!(deliveries.iter().all(|(id, _)| id == &output.webhook_id));
        assert_ne!(deliveries[0].1, deliveries[1].1);
        Ok(())
    }
}
