// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::*;
use axum::{
    Json, Router,
    extract::State,
    http::{HeaderMap, StatusCode, Uri},
    response::IntoResponse,
};
use dex_connectors_sdk::{
    dex_sdk::{FlowStatus, SdkError},
    projectconfig::{load_dex_web_project, trigger_inbox::TriggerInboxKey},
};
use serde_json::{Value, json};
use std::{
    io::Write,
    net::TcpListener,
    sync::Mutex,
    time::{Instant, SystemTime, UNIX_EPOCH},
};

const BOARD: &str = "6512f0a1c2d3e4f5a6b70001";
const CARD: &str = "6512f0a1c2d3e4f5a6b73001";
const BASELINE_ID: &str = "6ae851100000000000001001";

#[derive(Clone)]
struct TestBoard {
    comment_id: String,
    requests: Arc<Mutex<Vec<Uri>>>,
}

async fn board_actions(
    State(board): State<TestBoard>,
    uri: Uri,
    headers: HeaderMap,
) -> impl IntoResponse {
    if uri.path() != format!("/1/boards/{BOARD}/actions")
        || headers
            .get("Authorization")
            .and_then(|value| value.to_str().ok())
            != Some(r#"OAuth oauth_consumer_key="fixture-key", oauth_token="fixture-token""#)
    {
        return (StatusCode::BAD_REQUEST, Json(json!([])));
    }
    let query: std::collections::BTreeMap<_, _> =
        url::form_urlencoded::parse(uri.query().unwrap_or_default().as_bytes()).collect();
    let baseline = json!({
        "id": BASELINE_ID, "type": "createCard", "date": "2026-11-02T09:00:00.000Z",
        "data": {"card": {"id": CARD}, "board": {"id": BOARD}}
    });
    let comment = json!({
        "id": board.comment_id, "type": "commentCard", "date": "2026-11-02T09:00:01.000Z",
        "data": {"card": {"id": CARD}, "board": {"id": BOARD}, "text": "Part ordered."}
    });
    let actions = if query.contains_key("since") {
        json!([comment, baseline])
    } else {
        json!([baseline])
    };
    board.requests.lock().unwrap().push(uri);
    (StatusCode::OK, Json(actions))
}

#[test]
fn saved_binding_starts_one_dex_flow_after_baseline() -> Result<(), Box<dyn Error>> {
    let binding = RustTrelloCardChange::card_changed_binding();
    let field = &binding.configuration_ui.as_ref().unwrap().units[0];
    assert!(field.required);
    assert_eq!(field.unit_id, "boardInput");
    assert_eq!(field.bindings[0].json_pointer, "/boardId");
    assert!(field.description.contains("https://trello.com/b/"));
    assert!(field.description.contains("8-character short link"));
    assert!(
        field
            .description
            .contains("blank value prevents the Worker from starting")
    );
    let comment_id = format!(
        "6ae85111{:016x}",
        SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos() as u64
    );
    let board = TestBoard {
        comment_id: comment_id.clone(),
        requests: Arc::new(Mutex::new(Vec::new())),
    };
    let listener = TcpListener::bind(("127.0.0.1", 0))?;
    listener.set_nonblocking(true)?;
    let endpoint = format!("http://{}/1", listener.local_addr()?);
    let directory = tempfile::tempdir()?;
    let mut connections = tempfile::NamedTempFile::new_in(directory.path())?;
    connections.write_all(&serde_json::to_vec(&json!({
        "schemaVersion": "connectors.dex.dev/local-connections/v1alpha1",
        "connections": [{
            "connectorId": "trello", "connectionName": CONNECTION_NAME, "provider": "trello",
            "modulePath": "github.com/superdurable/dex-connectors-library/connectors/atlassian/trello/go",
            "configuration": {"endpoint": endpoint, "pollInterval": 10_000_000_000u64},
            "credentials": {"api_key": "fixture-key", "token": "fixture-token"}
        }],
        "triggerBindings": [{
            "connectorId": "trello", "connectionName": CONNECTION_NAME, "triggerName": "cardChanged",
            "bindingName": BINDING_NAME, "configuration": {"boardId": BOARD}
        }]
    }))?)?;
    let project = load_dex_web_project(connections.path())?;
    let cache_path = tempfile::tempdir()?;
    let observer_path = tempfile::tempdir()?;
    let worker = CardChangeWorker::open(&project, cache_path.path())?;
    let registry = Registry::new().register(RustTrelloCardChange::default())?;
    let observer_cache = Arc::new(BlobCache::open(BlobCacheConfig::new(
        observer_path.path(),
        16 << 20,
        1000,
    )?)?);
    let address =
        std::env::var("DEX_FLOW_SERVICE_ADDRESS").unwrap_or_else(|_| "127.0.0.1:8801".into());
    let observer = Client::try_new(
        registry,
        observer_cache.clone(),
        ClientOptions::new().server_address(address),
    )?;
    let key = TriggerInboxKey::new("trello", CONNECTION_NAME, "cardChanged", BINDING_NAME);

    let app = Router::new()
        .fallback(board_actions)
        .with_state(board.clone());
    let (shutdown, stop) = tokio::sync::oneshot::channel();
    let provider = std::thread::spawn(move || {
        tokio::runtime::Builder::new_current_thread()
            .enable_all()
            .build()
            .unwrap()
            .block_on(async {
                axum::serve(tokio::net::TcpListener::from_std(listener).unwrap(), app)
                    .with_graceful_shutdown(async {
                        let _ = stop.await;
                    })
                    .await
                    .unwrap();
            });
    });
    let context = TriggerContext::new();
    let result = std::thread::scope(|scope| -> Result<(), Box<dyn Error>> {
        let running = scope.spawn(|| worker.run(&context));
        let verification = std::panic::catch_unwind(std::panic::AssertUnwindSafe(
            || -> Result<(), Box<dyn Error>> {
                let flow_id = format!("trello-card-change-trello-action-{comment_id}");
                let cursor = project.poll_cursor_store(&key)?;
                let runtime = tokio::runtime::Builder::new_current_thread()
                    .enable_all()
                    .build()?;
                runtime.block_on(async {
                    tokio::time::timeout(Duration::from_secs(25), async {
                        let mut timer = tokio::time::interval(Duration::from_millis(50));
                        loop {
                            timer.tick().await;
                            if cursor
                                .read_poll_cursor()
                                .ok()
                                .and_then(|record| record.state)
                                .is_some_and(|state| state.commit_count == 2)
                            {
                                break;
                            }
                        }
                    })
                    .await
                })?;
                let deadline = Instant::now() + Duration::from_secs(10);
                let result = loop {
                    match observer.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(2)) {
                        Err(SdkError::FlowNotFound { .. }) if Instant::now() < deadline => {
                            std::thread::park_timeout(Duration::from_millis(50))
                        }
                        result => break result?,
                    }
                };
                assert_eq!(result.status(), FlowStatus::Completed);
                let event = result.single_output::<CardChangeInput>()?;
                assert_eq!(event.action_id, comment_id);
                assert_eq!(event.card_id, CARD);
                assert_eq!(event.comment_text, "Part ordered.");
                assert!(matches!(
                    observer.wait_for_flow_with_timeout(
                        &format!("trello-card-change-trello-action-{BASELINE_ID}"),
                        Duration::from_secs(1)
                    ),
                    Err(SdkError::FlowNotFound { .. })
                ));
                let requests = board.requests.lock().unwrap();
                assert_eq!(requests.len(), 2);
                assert!(!requests[0].query().unwrap().contains("since="));
                assert!(requests[1].query().unwrap().contains("since="));
                Ok(())
            },
        ));
        context.cancellation().cancel();
        running
            .join()
            .expect("Trello Trigger runner thread")
            .map_err(|error| error as Box<dyn Error>)?;
        match verification {
            Ok(result) => result,
            Err(panic) => std::panic::resume_unwind(panic),
        }
    });
    // The receiver can already be closed if the fixture exited.
    let _ = shutdown.send(());
    provider.join().expect("Trello provider fixture thread");
    observer_cache.close()?;
    result?;
    let restored = load_dex_web_project(connections.path())?;
    let state = restored
        .poll_cursor_store(&key)?
        .read_poll_cursor()?
        .state
        .unwrap();
    let token: Value = serde_json::from_str(&state.token)?;
    assert_eq!(state.commit_count, 2);
    assert_eq!(token["seenActionIds"], json!([BASELINE_ID, comment_id]));
    Ok(())
}
