// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::*;
use crate::{TicketChangeKind, TicketChangedEvent};
use dex_connectors_sdk::{
    SecretString, StaticCredentialProvider,
    dex_sdk::{
        BlobCache, BlobCacheConfig, Client as DexClient, ClientOptions, Context, Flow, FlowStatus,
        HandlerResult, Registry, Step, StepDecision, StepList, Worker, WorkerOptions,
    },
    projectconfig::load_dex_web_project,
    providerhttp::{
        ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, ProviderHttpResponse,
        ProviderHttpTransport, ResponseHeaders,
    },
};
use serde_json::{Value, json};
use std::{
    collections::{HashMap, VecDeque},
    io::{Cursor, Write},
    sync::atomic::{AtomicUsize, Ordering},
};

const CONNECTION: &str = "freshdesk";
const BINDING: &str = "support-ticket-changed";
const BASELINE: &str = "2026-01-01T12:00:00Z";
const OVERLAP_START: &str = "2026-01-01T11:59:00Z";
const NEW_TIME: &str = "2026-01-01T12:00:03Z";
const SERVER_DATE: &str = "Thu, 01 Jan 2026 12:00:00 GMT";

struct PollReply {
    since: Option<&'static str>,
    status: u16,
    body: Value,
}

struct Fixture {
    exchanges: Mutex<VecDeque<PollReply>>,
    calls: AtomicUsize,
}

impl ProviderHttpTransport for Fixture {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        self.calls.fetch_add(1, Ordering::SeqCst);
        let reply = self
            .exchanges
            .lock()
            .unwrap()
            .pop_front()
            .expect("unexpected Freshdesk poll");
        assert_eq!(request.method, "GET");
        let url = url::Url::parse(&request.url).unwrap();
        assert_eq!(url.path(), "/api/v2/tickets");
        let parameters: HashMap<_, _> = url.query_pairs().collect();
        assert_eq!(parameters["page"], "1");
        assert_eq!(parameters["per_page"], "100");
        assert_eq!(parameters["order_by"], "updated_at");
        assert_eq!(parameters["order_type"], "asc");
        assert_eq!(parameters.len(), 5);
        if let Some(since) = reply.since {
            assert_eq!(parameters["updated_since"], since);
        } else {
            assert!(parameters["updated_since"].ends_with('Z'));
        }
        assert_eq!(
            request
                .headers
                .iter()
                .find(|(key, _)| key == "Authorization")
                .map(|(_, value)| value.as_str()),
            Some("Basic ZnJlc2hkZXNrVGVzdEtleTAxMjM0NTY3ODk6WA==")
        );
        Ok(ProviderHttpResponse::new(
            reply.status,
            ResponseHeaders::new(vec![("Date".into(), SERVER_DATE.into())]),
            Box::new(Cursor::new(reply.body.to_string().into_bytes())),
        ))
    }
}

#[derive(Default)]
struct ReturnFreshdeskChange;

impl Step for ReturnFreshdeskChange {
    type Input = TicketChangedEvent;

    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(input))
    }
}

#[derive(Default)]
struct FreshdeskRustTriggerIntegration {
    step: ReturnFreshdeskChange,
}

impl Flow for FreshdeskRustTriggerIntegration {
    type StartInput = TicketChangedEvent;

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.step)
    }
}

fn ticket(id: i64, created: &str, updated: &str) -> Value {
    json!({"id": id, "status": 2, "priority": 1, "created_at": created, "updated_at": updated})
}

fn fixture_source(
    project: &LoadedProject,
    key: &TriggerInboxKey,
    client: Arc<Client>,
) -> Result<TicketChangeSource, Box<dyn Error>> {
    let binding = decode_trigger_configuration(project.configuration(), key)?;
    let connection = ConnectionRef::new("freshdesk", CONNECTION);
    Ok(TicketChangeSource {
        cursor: project.poll_cursor_store(key)?,
        fetcher: TicketChangeFetcher::new(client, &connection, binding)?,
        schedule: PollSchedule::new(Duration::from_secs(60)).resolve()?,
    })
}

#[test]
#[ignore = "requires a running Dex development service"]
fn seeds_restores_reseeds_and_delivers_one_ticket_to_dex() -> Result<(), Box<dyn Error>> {
    let project_directory = tempfile::tempdir()?;
    let mut connections = tempfile::NamedTempFile::new_in(project_directory.path())?;
    connections.write_all(&serde_json::to_vec(&json!({
        "schemaVersion": "connectors.dex.dev/local-connections/v1alpha1",
        "connections": [{
            "connectorId":"freshdesk", "provider":"freshdesk", "connectionName":CONNECTION,
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/freshworks/freshdesk/go",
            "configuration":{"domain":"support","pollInterval":10000000000i64},
            "credentials":{"api_key":"freshdeskTestKey0123456789"}
        }],
        "triggerBindings":[{"connectorId":"freshdesk","connectionName":CONNECTION,"triggerName":"ticketChanged",
                            "bindingName":BINDING,"configuration":{"changeKinds":["created"]}}]
    }))?)?;
    let key = TriggerInboxKey::new("freshdesk", CONNECTION, "ticketChanged", BINDING);
    let old = ticket(1201, "2025-12-01T00:00:00Z", "2026-01-01T11:59:55Z");
    let updated = ticket(1201, "2025-12-01T00:00:00Z", NEW_TIME);
    let new = ticket(1202, NEW_TIME, NEW_TIME);
    let fixture = Arc::new(Fixture {
        exchanges: Mutex::new(VecDeque::from([
            PollReply {
                since: None,
                status: 200,
                body: json!([]),
            },
            PollReply {
                since: Some(OVERLAP_START),
                status: 200,
                body: json!([old]),
            },
            PollReply {
                since: Some(OVERLAP_START),
                status: 400,
                body: json!({}),
            },
            PollReply {
                since: None,
                status: 200,
                body: json!([]),
            },
            PollReply {
                since: Some(OVERLAP_START),
                status: 200,
                body: json!([old]),
            },
            PollReply {
                since: Some(OVERLAP_START),
                status: 200,
                body: json!([old, updated, new]),
            },
            PollReply {
                since: Some("2026-01-01T11:59:03Z"),
                status: 200,
                body: json!([old, updated, new]),
            },
        ])),
        calls: AtomicUsize::new(0),
    });
    let credential_source = StaticCredentialProvider::new(HashMap::from([(
        ConnectionRef::new("freshdesk", CONNECTION),
        SecretString::new("freshdeskTestKey0123456789"),
    )]));
    let http = ProviderHttpClient::with_transport(fixture.clone(), Duration::from_secs(12))?;
    let connector = Arc::new(Client::with_http_client(
        "https://support.freshdesk.com/api/v2",
        0,
        Arc::new(credential_source),
        http,
    )?);
    let cache_path = tempfile::tempdir()?;
    let registry = Registry::new().register(FreshdeskRustTriggerIntegration::default())?;
    let cache = Arc::new(BlobCache::open(BlobCacheConfig::new(
        cache_path.path(),
        16 << 20,
        1000,
    )?)?);
    let address = std::env::var("DEX_FLOW_SERVICE_ADDRESS")?;
    let dex_client = Arc::new(DexClient::try_new(
        registry.clone(),
        cache.clone(),
        ClientOptions::new().server_address(&address),
    )?);
    let worker = Arc::new(Worker::try_new(
        registry,
        cache.clone(),
        WorkerOptions::new().server_address(address),
    )?);
    let worker_thread = {
        let worker = worker.clone();
        std::thread::spawn(move || worker.start())
    };
    let result = (|| -> Result<(), Box<dyn Error>> {
        tokio::runtime::Builder::new_current_thread()
            .enable_all()
            .build()?
            .block_on(async {
                tokio::time::timeout(Duration::from_secs(15), worker.wait_pull_registered()).await
            })??;
        let run_suffix = SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos();
        let target = new_dex_flow_trigger_target(DexFlowTriggerTargetConfig {
            client: dex_client.clone(),
            flow: FreshdeskRustTriggerIntegration::default(),
            accepts_event: Box::new(|_: &TriggerEvent<TicketChangedEvent>| true),
            resolve_flow_id: Box::new(move |event| format!("freshdesk-{run_suffix}-{}", event.id)),
            map_to_flow_input: Box::new(|event| Ok(event.payload.clone())),
            logger: None,
        });
        let context = TriggerContext::new();
        {
            let project = load_dex_web_project(connections.path())?;
            let source = fixture_source(&project, &key, connector.clone())?;
            let durable = new_durable_trigger_target(
                Arc::new(project.trigger_inbox(key.clone())?),
                target.clone(),
                None,
            );
            assert!(
                !source
                    .poll_page(&context, durable.as_ref())
                    .map_err(|_| "Freshdesk seed did not commit")?
            );
            let state = source.cursor.read_poll_cursor()?.state.unwrap();
            assert_eq!(state.commit_count, 1);
            assert_eq!(
                serde_json::from_str::<Value>(&state.token)?["updatedSince"],
                BASELINE
            );
            assert_eq!(
                serde_json::from_str::<Value>(&state.token)?["delivered"]
                    .as_array()
                    .unwrap()
                    .len(),
                1
            );
            assert!(
                project
                    .trigger_inbox(key.clone())?
                    .pending()
                    .map_err(|error| error as Box<dyn Error>)?
                    .is_empty()
            );
        }
        let restored = load_dex_web_project(connections.path())?;
        let source = fixture_source(&restored, &key, connector)?;
        let inbox = Arc::new(restored.trigger_inbox(key.clone())?);
        let durable = new_durable_trigger_target(inbox.clone(), target, None);
        assert!(
            !source
                .poll_page(&context, durable.as_ref())
                .map_err(|_| "Freshdesk reseed did not commit")?
        );
        assert_eq!(
            source.cursor.read_poll_cursor()?.state.unwrap().reset_count,
            1
        );
        assert!(
            !source
                .poll_page(&context, durable.as_ref())
                .map_err(|_| "Freshdesk change did not commit")?
        );
        let after_changes = source.cursor.read_poll_cursor()?.state.unwrap();
        assert_eq!(after_changes.commit_count, 3);
        assert!(
            !source
                .poll_page(&context, durable.as_ref())
                .map_err(|_| "Freshdesk overlap poll failed")?
        );
        assert_eq!(
            source
                .cursor
                .read_poll_cursor()?
                .state
                .unwrap()
                .commit_count,
            3
        );
        assert!(
            inbox
                .pending()
                .map_err(|error| error as Box<dyn Error>)?
                .is_empty()
        );
        let second = chrono::DateTime::parse_from_rfc3339(NEW_TIME)?.timestamp();
        let flow_id = format!("freshdesk-{run_suffix}-freshdesk-ticket-1202-{second}");
        let result = dex_client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(15))?;
        assert_eq!(result.status(), FlowStatus::Completed);
        let event: TicketChangedEvent = result.single_output()?;
        assert_eq!(event.ticket.id, 1202);
        assert_eq!(event.change_kind, TicketChangeKind::Created);
        assert_eq!(fixture.calls.load(Ordering::SeqCst), 7);
        Ok(())
    })();
    worker.stop();
    worker_thread.join().expect("Freshdesk Worker thread")?;
    cache.close()?;
    result
}
