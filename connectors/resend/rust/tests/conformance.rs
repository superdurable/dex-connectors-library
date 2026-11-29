// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::{BTreeMap, VecDeque};
use std::sync::{Arc, Mutex};
use std::time::Duration;

use dex_connector_resend::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
const ORIGIN: &str = "https://api.resend.com";
const FIXTURE: &str = concat!(env!("CARGO_MANIFEST_DIR"), "/tests/support/scenarios.json");
use dex_connectors_sdk::providerhttp::{
    ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, ProviderHttpResponse,
    ProviderHttpTransport, ProviderTransportError, ResponseHeaders,
};
use dex_connectors_sdk::{Call, CallId, ConnectionRef, OperationRef, Query, QueryAttempt};
use serde_json::{Value, json};

struct RecordedProvider {
    exchanges: Mutex<VecDeque<Value>>,
    requests: Mutex<usize>,
    scenario: String,
    origin: &'static str,
}

impl ProviderHttpTransport for RecordedProvider {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let exchange = self
            .exchanges
            .lock()
            .unwrap()
            .pop_front()
            .expect(&self.scenario);

        assert_eq!(exchange["method"], request.method, "{}", self.scenario);
        let (endpoint, query) = request.url.split_once('?').unwrap_or((&request.url, ""));
        assert_eq!(
            percent_encoding::percent_decode_str(endpoint.strip_prefix(self.origin).unwrap())
                .decode_utf8()
                .unwrap(),
            exchange["path"].as_str().unwrap(),
            "{}",
            self.scenario
        );
        let mut parameters: BTreeMap<String, Vec<String>> = BTreeMap::new();
        for (key, value) in form_urlencoded::parse(query.as_bytes()) {
            parameters
                .entry(key.into_owned())
                .or_default()
                .push(value.into_owned());
        }
        assert_eq!(
            json!(parameters),
            exchange.get("query").cloned().unwrap_or(json!({})),
            "{}",
            self.scenario
        );
        let mut headers: BTreeMap<_, _> = request
            .headers
            .iter()
            .map(|(key, value)| (key, vec![value]))
            .collect();
        if exchange["keyMode"] == "derived" {
            let key = headers
                .remove(&"Idempotency-Key".to_owned())
                .expect("provider key");
            assert_eq!(key, vec![exchange["derivedKey"].as_str().unwrap()]);
        } else {
            assert_eq!(exchange["keyMode"], "absent");
        }
        assert_eq!(
            json!(headers),
            exchange["requestHeaders"],
            "{}",
            self.scenario
        );
        if let Some(expected) = exchange.get("requestBody") {
            let actual: Value =
                serde_json::from_slice(&request.body).expect("recorded JSON request");
            assert_eq!(&actual, expected, "{}", self.scenario);
        } else {
            assert!(request.body.is_empty(), "{}", self.scenario);
        }
        if exchange["transportFailure"] == "before-send" {
            return Err(ProviderHttpError::Transport(ProviderTransportError::new(
                true,
            )));
        }
        *self.requests.lock().unwrap() += 1;
        if exchange["transportFailure"] == "after-send" {
            return Err(ProviderHttpError::Transport(ProviderTransportError::new(
                false,
            )));
        }
        let headers = exchange["headers"]
            .as_object()
            .unwrap()
            .iter()
            .map(|(name, value)| (name.clone(), value.as_str().unwrap().to_owned()))
            .collect();
        Ok(ProviderHttpResponse::new(
            exchange["status"].as_u64().unwrap() as u16,
            ResponseHeaders::new(headers),
            Box::new(std::io::Cursor::new(
                exchange["body"].as_str().unwrap_or("").as_bytes().to_vec(),
            )),
        ))
    }
}

#[test]
fn replay_go_worker_queries() {
    let fixture = std::env::var("CONNECTOR_CONFORMANCE_FIXTURE").unwrap_or_else(|_| FIXTURE.into());
    let document: Value = serde_json::from_slice(&std::fs::read(fixture).unwrap()).unwrap();
    let manifest: Value = serde_json::from_str(include_str!("../dex-connector.json")).unwrap();
    let operations: std::collections::BTreeSet<_> = manifest["factories"]
        .as_array()
        .unwrap()
        .iter()
        .map(|factory| factory["operationId"].as_str().unwrap())
        .collect();
    let scenarios: Vec<_> = document["scenarios"]
        .as_array()
        .unwrap()
        .iter()
        .filter(|row| operations.contains(row["operation"].as_str().unwrap()))
        .collect();
    let recorded_operations: std::collections::BTreeSet<_> = scenarios
        .iter()
        .map(|row| row["operation"].as_str().unwrap())
        .collect();
    assert_eq!(operations, recorded_operations);
    assert!(!scenarios.is_empty());
    for scenario in scenarios {
        let name = scenario["name"].as_str().unwrap();
        assert!(scenario.get("pending").is_none(), "{name} is pending");

        let recorded = Arc::new(RecordedProvider {
            scenario: name.into(),
            origin: "https://api.resend.com",
            exchanges: Mutex::new(scenario["exchanges"].as_array().unwrap().clone().into()),
            requests: Mutex::new(0),
        });
        let connection = ConnectionRef::new("resend", "resend");
        let http =
            ProviderHttpClient::with_transport(recorded.clone(), Duration::from_secs(15)).unwrap();
        let credentials = Credentials {
            api_key: SecretString::new("test-secret-token"),
        };
        let provider = Arc::new(StaticCredentialProvider::new(
            std::collections::HashMap::from([(connection.clone(), credentials)]),
        ));
        let client = Arc::new(
            Client::with_http_client(
                ORIGIN,
                provider,
                http,
                if name.ends_with("-smallLimit") {
                    16
                } else {
                    2_097_152
                },
            )
            .unwrap(),
        );
        let operation = scenario["operation"].as_str().unwrap();
        let call = Call::new(
            CallId::new(scenario["callId"].as_str().unwrap()),
            connection,
            OperationRef::new("resend", operation),
        )
        .unwrap();
        let call = call.with_idempotency_key(dex_connectors_sdk::IdempotencyKey::new(
            scenario["idempotencyKey"].as_str().unwrap_or(""),
        ));
        match operation {
            "duplicateTemplate" => {
                replay_limited(client.duplicate_template(), &call, scenario, &recorded)
            }
            "duplicateAutomation" => {
                replay_limited(client.duplicate_automation(), &call, scenario, &recorded)
            }
            "duplicateBroadcast" => {
                replay_limited(client.duplicate_broadcast(), &call, scenario, &recorded)
            }
            "replayWebhookEvent" => {
                replay_limited(client.replay_webhook_event(), &call, scenario, &recorded)
            }
            "sendEvent" => replay_limited(client.send_event(), &call, scenario, &recorded),
            "createContact" => replay_limited(client.create_contact(), &call, scenario, &recorded),
            "createInbox" => replay_limited(client.create_inbox(), &call, scenario, &recorded),
            "createSuppression" => {
                replay_limited(client.create_suppression(), &call, scenario, &recorded)
            }
            "batchAddSuppressions" => {
                replay_limited(client.batch_add_suppressions(), &call, scenario, &recorded)
            }
            "sendBroadcast" => replay_limited(client.send_broadcast(), &call, scenario, &recorded),
            "createDomain" => replay_limited(client.create_domain(), &call, scenario, &recorded),
            "createDomainClaim" => {
                replay_limited(client.create_domain_claim(), &call, scenario, &recorded)
            }
            "createInboxLabel" => {
                replay_limited(client.create_inbox_label(), &call, scenario, &recorded)
            }
            "createSegment" => replay_limited(client.create_segment(), &call, scenario, &recorded),
            "createTopic" => replay_limited(client.create_topic(), &call, scenario, &recorded),
            "createContactProperty" => {
                replay_limited(client.create_contact_property(), &call, scenario, &recorded)
            }
            "createWebhook" => replay_limited(client.create_webhook(), &call, scenario, &recorded),
            "createEvent" => replay_limited(client.create_event(), &call, scenario, &recorded),
            "createBroadcast" => {
                replay_limited(client.create_broadcast(), &call, scenario, &recorded)
            }
            "createTemplate" => {
                replay_limited(client.create_template(), &call, scenario, &recorded)
            }
            "createAutomation" => {
                replay_limited(client.create_automation(), &call, scenario, &recorded)
            }
            "getEmail" => replay(client.get_email(), &call, scenario),
            "listEmails" => replay(client.list_emails(), &call, scenario),
            "getTemplate" => replay(client.get_template(), &call, scenario),
            "listTemplates" => replay(client.list_templates(), &call, scenario),
            "getWebhook" => replay(client.get_webhook(), &call, scenario),
            "listWebhooks" => replay(client.list_webhooks(), &call, scenario),
            "getWebhookEvent" => replay(client.get_webhook_event(), &call, scenario),
            "listWebhookEvents" => replay(client.list_webhook_events(), &call, scenario),
            "listWebhookEventAttempts" => {
                replay(client.list_webhook_event_attempts(), &call, scenario)
            }
            "getInbox" => replay(client.get_inbox(), &call, scenario),
            "listInboxes" => replay(client.list_inboxes(), &call, scenario),
            "getInboxThread" => replay(client.get_inbox_thread(), &call, scenario),
            "listInboxLabels" => replay(client.list_inbox_labels(), &call, scenario),
            "getInboxAgent" => replay(client.get_inbox_agent(), &call, scenario),
            "getAutomation" => replay(client.get_automation(), &call, scenario),
            "listAutomations" => replay(client.list_automations(), &call, scenario),
            "getAutomationRun" => replay(client.get_automation_run(), &call, scenario),
            "listAutomationRuns" => replay(client.list_automation_runs(), &call, scenario),
            "getContactImport" => replay(client.get_contact_import(), &call, scenario),
            "listContactImports" => replay(client.list_contact_imports(), &call, scenario),
            "listContactSegments" => replay(client.list_contact_segments(), &call, scenario),
            "listSegmentContacts" => replay(client.list_segment_contacts(), &call, scenario),
            "getContactTopics" => replay(client.get_contact_topics(), &call, scenario),
            "getSuppression" => replay(client.get_suppression(), &call, scenario),
            "listSuppressions" => replay(client.list_suppressions(), &call, scenario),
            "getReceivedEmail" => replay(client.get_received_email(), &call, scenario),
            "listReceivedEmails" => replay(client.list_received_emails(), &call, scenario),
            "getEmailAttachment" => replay(client.get_email_attachment(), &call, scenario),
            "listEmailAttachments" => replay(client.list_email_attachments(), &call, scenario),
            "getReceivedEmailAttachment" => {
                replay(client.get_received_email_attachment(), &call, scenario)
            }
            "listReceivedEmailAttachments" => {
                replay(client.list_received_email_attachments(), &call, scenario)
            }
            "getDomainClaim" => replay(client.get_domain_claim(), &call, scenario),
            "listInboxThreads" => replay(client.list_inbox_threads(), &call, scenario),
            "searchInboxThreads" => replay(client.search_inbox_threads(), &call, scenario),
            "listInboxThreadEmails" => replay(client.list_inbox_thread_emails(), &call, scenario),
            "getInboxThreadEmail" => replay(client.get_inbox_thread_email(), &call, scenario),
            "listInboxDrafts" => replay(client.list_inbox_drafts(), &call, scenario),
            "getInboxDraft" => replay(client.get_inbox_draft(), &call, scenario),
            "listBroadcastRecipients" => {
                replay(client.list_broadcast_recipients(), &call, scenario)
            }
            "getContactProperty" => replay(client.get_contact_property(), &call, scenario),
            "listContactProperties" => replay(client.list_contact_properties(), &call, scenario),
            "getEvent" => replay(client.get_event(), &call, scenario),
            "listEvents" => replay(client.list_events(), &call, scenario),
            "getUsage" => replay(client.get_usage(), &call, scenario),
            "getEmailMetrics" => replay(client.get_email_metrics(), &call, scenario),
            "deleteContact" => replay_mutation(client.delete_contact(), &call, scenario),
            "deleteDomain" => replay_mutation(client.delete_domain(), &call, scenario),
            "deleteTopic" => replay_mutation(client.delete_topic(), &call, scenario),
            "deleteSegment" => replay_mutation(client.delete_segment(), &call, scenario),
            "deleteContactProperty" => {
                replay_mutation(client.delete_contact_property(), &call, scenario)
            }
            "deleteBroadcast" => replay_mutation(client.delete_broadcast(), &call, scenario),
            "deleteTemplate" => replay_mutation(client.delete_template(), &call, scenario),
            "deleteSuppression" => replay_mutation(client.delete_suppression(), &call, scenario),
            "deleteWebhook" => replay_mutation(client.delete_webhook(), &call, scenario),
            "deleteEvent" => replay_mutation(client.delete_event(), &call, scenario),
            "deleteAutomation" => replay_mutation(client.delete_automation(), &call, scenario),
            "deleteInbox" => replay_mutation(client.delete_inbox(), &call, scenario),
            "deleteInboxLabel" => replay_mutation(client.delete_inbox_label(), &call, scenario),
            "deleteInboxThread" => replay_mutation(client.delete_inbox_thread(), &call, scenario),
            "deleteInboxDraft" => replay_mutation(client.delete_inbox_draft(), &call, scenario),
            "stopAutomation" => replay_mutation(client.stop_automation(), &call, scenario),
            "publishTemplate" => replay_mutation(client.publish_template(), &call, scenario),
            "cancelBroadcast" => replay_mutation(client.cancel_broadcast(), &call, scenario),
            "verifyDomain" => replay_mutation(client.verify_domain(), &call, scenario),
            "cancelScheduledEmail" => {
                replay_mutation(client.cancel_scheduled_email(), &call, scenario)
            }
            "verifyDomainClaim" => replay_mutation(client.verify_domain_claim(), &call, scenario),
            "addContactToSegment" => {
                replay_mutation(client.add_contact_to_segment(), &call, scenario)
            }
            "removeContactFromSegment" => {
                replay_mutation(client.remove_contact_from_segment(), &call, scenario)
            }
            "updateContact" => replay_mutation(client.update_contact(), &call, scenario),
            "updateDomain" => replay_mutation(client.update_domain(), &call, scenario),
            "updateSegment" => replay_mutation(client.update_segment(), &call, scenario),
            "updateTopic" => replay_mutation(client.update_topic(), &call, scenario),
            "updateInboxLabel" => replay_mutation(client.update_inbox_label(), &call, scenario),
            "updateInbox" => replay_mutation(client.update_inbox(), &call, scenario),
            "updateInboxThread" => replay_mutation(client.update_inbox_thread(), &call, scenario),
            "addInboxThreadLabels" => {
                replay_mutation(client.add_inbox_thread_labels(), &call, scenario)
            }
            "setInboxThreadLabels" => {
                replay_mutation(client.set_inbox_thread_labels(), &call, scenario)
            }
            "removeInboxThreadLabel" => {
                replay_mutation(client.remove_inbox_thread_label(), &call, scenario)
            }
            "updateInboxAgent" => replay_mutation(client.update_inbox_agent(), &call, scenario),
            "updateBroadcast" => replay_mutation(client.update_broadcast(), &call, scenario),
            "updateWebhook" => replay_mutation(client.update_webhook(), &call, scenario),
            "updateInboxDraft" => replay_mutation(client.update_inbox_draft(), &call, scenario),
            "updateEvent" => replay_mutation(client.update_event(), &call, scenario),
            "updateScheduledEmail" => {
                replay_mutation(client.update_scheduled_email(), &call, scenario)
            }
            "updateContactProperty" => {
                replay_mutation(client.update_contact_property(), &call, scenario)
            }
            "updateContactTopics" => {
                replay_mutation(client.update_contact_topics(), &call, scenario)
            }
            "sendEmail" => replay_mutation(client.send_email(), &call, scenario),
            "sendBatchEmails" => replay_mutation(client.send_batch_emails(), &call, scenario),
            "updateTemplate" => replay_mutation(client.update_template(), &call, scenario),
            "updateAutomation" => replay_mutation(client.update_automation(), &call, scenario),
            "batchRemoveSuppressions" => {
                replay_mutation(client.batch_remove_suppressions(), &call, scenario)
            }
            "replyInboxThreadEmail" => {
                replay_mutation(client.reply_inbox_thread_email(), &call, scenario)
            }
            "forwardInboxThreadEmail" => {
                replay_mutation(client.forward_inbox_thread_email(), &call, scenario)
            }
            "createInboxDraft" => replay_mutation(client.create_inbox_draft(), &call, scenario),
            "sendInboxDraft" => replay_mutation(client.send_inbox_draft(), &call, scenario),
            "getLog" => replay(client.get_log(), &call, scenario),
            "listLogs" => replay(client.list_logs(), &call, scenario),
            "listBroadcastClickedLinks" => {
                replay(client.list_broadcast_clicked_links(), &call, scenario)
            }
            "getContact" => replay(client.get_contact(), &call, scenario),
            "listContacts" => replay(client.list_contacts(), &call, scenario),
            "getDomain" => replay(client.get_domain(), &call, scenario),
            "listDomains" => replay(client.list_domains(), &call, scenario),
            "getSegment" => replay(client.get_segment(), &call, scenario),
            "listSegments" => replay(client.list_segments(), &call, scenario),
            "getTopic" => replay(client.get_topic(), &call, scenario),
            "listTopics" => replay(client.list_topics(), &call, scenario),
            "getBroadcast" => replay(client.get_broadcast(), &call, scenario),
            "listBroadcasts" => replay(client.list_broadcasts(), &call, scenario),
            _ => unreachable!(),
        }
        let expected = &scenario["expected"];

        assert_eq!(
            expected["requestCount"],
            *recorded.requests.lock().unwrap(),
            "{name}"
        );
        assert!(recorded.exchanges.lock().unwrap().is_empty(), "{name}");
    }
}

fn replay<Q: Query>(operation: Q, call: &Call<'_>, scenario: &Value)
where
    Q::Input: serde::de::DeserializeOwned,
    Q::Output: serde::Serialize,
{
    let input = serde_json::from_value(scenario["input"].clone()).unwrap();
    assert_attempt(operation.invoke(call, &input), scenario);
}

fn replay_mutation<M: dex_connectors_sdk::Mutation>(operation: M, call: &Call<'_>, scenario: &Value)
where
    M::Input: serde::de::DeserializeOwned,
    M::Output: serde::Serialize,
{
    use dex_connectors_sdk::MutationAttempt;
    let input = serde_json::from_value(scenario["input"].clone()).unwrap();
    assert_eq!(
        operation.idempotency_key(&call.id, &input).as_str(),
        scenario["idempotencyKey"].as_str().unwrap()
    );
    let attempt = match operation.invoke(call, &input) {
        MutationAttempt::Branch {
            branch,
            value,
            receipt,
            failure,
        } => QueryAttempt::branch(branch, value, receipt, failure),
        MutationAttempt::Retry {
            failure,
            retry_after_seconds,
        } => QueryAttempt::retry(failure, retry_after_seconds),
        MutationAttempt::Uncertain { .. } => panic!("safe deletion returned uncertain"),
    };
    assert_attempt(attempt, scenario);
}

fn assert_attempt<O: serde::Serialize>(attempt: QueryAttempt<O>, scenario: &Value) {
    let name = scenario["name"].as_str().unwrap();
    let expected = &scenario["expected"];
    assert_eq!(expected["uncertain"], false, "{name}");
    match attempt {
        QueryAttempt::Branch {
            branch,
            value,
            failure,
            ..
        } => {
            assert_eq!(expected["retryAfterMs"], 0, "{name}");
            assert_eq!(expected["retry"], false, "{name}");
            assert_eq!(expected["branch"], branch, "{name}");
            assert_eq!(expected["output"], json!(value), "{name}");
            assert_eq!(
                expected["failureKind"],
                failure
                    .map(|failure| failure.kind.to_string())
                    .unwrap_or_default(),
                "{name}"
            );
        }
        QueryAttempt::Retry {
            failure,
            retry_after_seconds,
        } => {
            assert_eq!(expected["branch"], "", "{name}");
            assert_eq!(expected["retry"], true, "{name}");
            assert_eq!(
                expected["failureKind"],
                failure.kind.as_wire_str(),
                "{name}"
            );
            assert_eq!(
                expected["retryAfterMs"].as_f64().unwrap(),
                retry_after_seconds * 1000.0,
                "{name}"
            );
        }
    }
}

fn replay_limited<M: dex_connectors_sdk::Mutation>(
    operation: M,
    original: &Call<'_>,
    scenario: &Value,
    provider: &RecordedProvider,
) where
    M::Input: serde::de::DeserializeOwned,
    M::Output: serde::Serialize,
{
    use dex_connectors_sdk::{OperationOutcome, connectormock::ReplayStepAttempt, run_mutation};
    let name = scenario["name"].as_str().unwrap();
    let input = serde_json::from_value(scenario["input"].clone()).unwrap();
    let call_id = original.id.as_str();
    assert_eq!(
        operation.idempotency_key(&original.id, &input).as_str(),
        scenario["idempotencyKey"].as_str().unwrap(),
        "{name}"
    );
    let restored = scenario.get("priorHeartbeat");
    let mut previous = restored.map(|p| p.get("value").unwrap_or(p).clone());
    let first_attempt = restored.and_then(|p| p["attempt"].as_u64()).unwrap_or(0) as u32 + 1;
    let intermediate = scenario
        .get("intermediate")
        .and_then(Value::as_array)
        .map(Vec::as_slice)
        .unwrap_or_default();
    let exchange_count = scenario["exchanges"].as_array().unwrap().len();
    for (index, expected) in intermediate
        .iter()
        .chain(std::iter::once(&scenario["expected"]))
        .enumerate()
    {
        let step = ReplayStepAttempt::new(
            "resend-limited",
            first_attempt + index as u32,
            previous.clone(),
        )
        .unwrap();
        let call = step
            .new_call(
                original.id.clone(),
                original.connection.clone(),
                original.operation.clone(),
            )
            .unwrap();
        match run_mutation(&operation, &call, &input) {
            OperationOutcome::Retry(error) => {
                assert!(
                    index < intermediate.len() || expected["retry"] == true,
                    "{name}"
                );
                if index == intermediate.len() {
                    assert_eq!(expected["branch"], "", "{name}");
                    assert_eq!(expected["uncertain"], false, "{name}");
                }
                assert_eq!(
                    error.failure().kind.as_wire_str(),
                    expected["failureKind"].as_str().unwrap(),
                    "{name}"
                );
                assert_eq!(
                    error.retry_after_seconds() * 1000.0,
                    expected["retryAfterMs"].as_f64().unwrap(),
                    "{name}"
                );
            }
            OperationOutcome::Completed(result) => {
                assert_eq!(index, intermediate.len(), "{name}");
                assert_eq!(expected["retryAfterMs"], 0, "{name}");
                assert_eq!(expected["retry"], false, "{name}");
                assert_eq!(expected["branch"], result.branch, "{name}");
                assert_eq!(
                    expected["uncertain"],
                    result.branch == "uncertain",
                    "{name}"
                );
                assert_eq!(expected["output"], json!(result.value), "{name}");
                assert_eq!(
                    expected["failureKind"],
                    result
                        .failure
                        .map(|f| f.kind.to_string())
                        .unwrap_or_default(),
                    "{name}"
                );
            }
        }
        if let Some(count) = expected.get("exchangeCount") {
            assert_eq!(
                count.as_u64().unwrap() as usize,
                exchange_count - provider.exchanges.lock().unwrap().len(),
                "{name}"
            );
        }
        let actual = step.written_heartbeat();
        assert_eq!(
            actual.is_some(),
            expected.get("heartbeat").is_some(),
            "{name}: heartbeat write"
        );
        if let Some(heartbeat) = actual {
            let markers = heartbeat["singleDispatchMarkers"]
                .as_object()
                .expect("checkpoint map");
            assert_eq!(markers.len(), 1, "{name}");
            let mut marker = markers[call_id].clone();
            let expected_marker = &expected["heartbeat"];
            if expected_marker.get("sendCount").is_none()
                && let Some(explicit) = marker.as_object_mut().unwrap().remove("sendCount")
            {
                let implied = expected_marker["attempt"].as_u64().unwrap()
                    - u64::from(expected_marker["state"] != "claimed");
                assert_eq!(explicit, implied, "{name}");
            }
            assert_eq!(&marker, expected_marker, "{name}");
            previous = Some(heartbeat);
        }
    }
}
