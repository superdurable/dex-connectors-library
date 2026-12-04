// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::*;
use axum::{
    Json, Router,
    extract::State,
    http::{HeaderMap, StatusCode, Uri},
    response::{IntoResponse, Response},
};
use dex_connectors_sdk::{
    Rfc3339NanoTimestamp,
    dex_sdk::{FlowStatus, SdkError},
    projectconfig::{
        load_dex_web_project, poll_cursor::PollCursorStore, trigger_inbox::TriggerInboxKey,
    },
};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{
    io::Write,
    net::TcpListener,
    sync::Mutex,
    time::{Instant, SystemTime, UNIX_EPOCH},
};

const CLOUD_ID: &str = "11223344-a1b2-4b33-8c44-def123456789";
const ISSUE_FIELDS: &[&str] = &[
    "summary",
    "status",
    "issuetype",
    "project",
    "assignee",
    "reporter",
    "priority",
    "labels",
    "created",
    "updated",
];

#[derive(Clone)]
struct IssueSearch {
    existing_id: u64,
    new_id: u64,
    baseline_ms: u64,
    requests: Arc<Mutex<Vec<(String, String, Instant)>>>,
}

impl IssueSearch {
    fn issue(&self, id: u64, updated_ms: u64) -> Value {
        let created_ms = if id == self.existing_id {
            self.baseline_ms
        } else {
            updated_ms
        };
        json!({
            "id": id.to_string(), "key": if id == self.existing_id { "OPS-1" } else { "OPS-2" },
            "fields": {
                "summary":"Issue fixture", "status":{"id":"1","name":"To Do","statusCategory":{"key":"new"}},
                "issuetype":{"id":"10001","name":"Task"},
                "project":{"id":"10000","key":"OPS","name":"Operations"},
                "created": timestamp(created_ms), "updated": timestamp(updated_ms)
            }
        })
    }
}

async fn search(
    State(provider): State<IssueSearch>,
    uri: Uri,
    headers: HeaderMap,
    Json(body): Json<Value>,
) -> Response {
    let expected_path = format!("/ex/jira/{CLOUD_ID}/rest/api/3/search/jql");
    let jql = body["jql"].as_str().unwrap_or_default();
    let token = body["nextPageToken"].as_str().unwrap_or_default();
    let mut requests = provider.requests.lock().unwrap();
    let (expected_jql, expected_fields) = if requests.is_empty() {
        (
            "project = 10000 AND updated >= -4m ORDER BY updated DESC",
            &["updated"][..],
        )
    } else {
        (
            "project = 10000 AND updated >= -4m ORDER BY updated ASC",
            ISSUE_FIELDS,
        )
    };
    if uri.path() != expected_path
        || headers
            .get("Authorization")
            .and_then(|value| value.to_str().ok())
            != Some("Bearer fixture-access")
        || body["maxResults"] != 100
        || body["fields"] != json!(expected_fields)
        || jql != expected_jql
    {
        return StatusCode::BAD_REQUEST.into_response();
    }
    requests.push((jql.into(), token.into(), Instant::now()));
    let updated = || provider.issue(provider.existing_id, provider.baseline_ms + 2_000);
    let created = || provider.issue(provider.new_id, provider.baseline_ms + 2_100);
    let mut next = "";
    let issues = match (requests.len(), token) {
        (1, "") => vec![provider.issue(provider.existing_id, provider.baseline_ms)],
        (2, "") => return (StatusCode::TOO_MANY_REQUESTS, [("Retry-After", "1")]).into_response(),
        (3, "") => {
            next = "expired";
            vec![updated()]
        }
        (4, "expired") => return StatusCode::BAD_REQUEST.into_response(),
        (5, "") => {
            next = "second";
            vec![updated()]
        }
        (6, "second") => vec![updated(), created()],
        _ => return StatusCode::BAD_REQUEST.into_response(),
    };
    Json(json!({"issues": issues, "nextPageToken": next})).into_response()
}

#[test]
#[ignore = "requires a running Dex server"]
fn resumes_jira_search_after_worker_restart_and_a_rejected_page_token() -> Result<(), Box<dyn Error>>
{
    audit_project_picker();
    let now = u64::try_from(SystemTime::now().duration_since(UNIX_EPOCH)?.as_millis())?;
    let provider = IssueSearch {
        existing_id: now,
        new_id: now + 1,
        baseline_ms: now - 10_000,
        requests: Arc::new(Mutex::new(Vec::new())),
    };
    let listener = TcpListener::bind(("127.0.0.1", 0))?;
    listener.set_nonblocking(true)?;
    let endpoint = format!("http://{}", listener.local_addr()?);
    let directory = tempfile::tempdir()?;
    let connections = project_file(directory.path(), &endpoint)?;
    let project = load_dex_web_project(connections.path())?;
    let key = TriggerInboxKey::new("jira", CONNECTION_NAME, "issueChanged", BINDING_NAME);
    let server = run_provider(listener, provider.clone());

    let observer_path = tempfile::tempdir()?;
    let observer_cache = Arc::new(BlobCache::open(BlobCacheConfig::new(
        observer_path.path(),
        16 << 20,
        1000,
    )?)?);
    let address =
        std::env::var("DEX_FLOW_SERVICE_ADDRESS").unwrap_or_else(|_| "127.0.0.1:8801".into());
    let observer = Client::try_new(
        Registry::new().register(RustJiraIssueChange::default())?,
        observer_cache.clone(),
        ClientOptions::new().server_address(address),
    )?;

    let (seed_dir, resumed_dir) = (tempfile::tempdir()?, tempfile::tempdir()?);
    let seed = IssueChangeWorker::open(&project, seed_dir.path())?;
    verify_with_running_worker(&seed, || {
        wait_until_committed(&project.poll_cursor_store(&key)?, 1)?;
        assert!(matches!(
            observer.wait_for_flow_with_timeout(
                &flow_id(provider.existing_id, provider.baseline_ms),
                Duration::from_secs(1)
            ),
            Err(SdkError::FlowNotFound { .. })
        ));
        Ok(())
    })?;

    let restarted = load_dex_web_project(connections.path())?;
    let worker = IssueChangeWorker::open(&restarted, resumed_dir.path())?;
    verify_with_running_worker(&worker, || {
        wait_until_committed(&restarted.poll_cursor_store(&key)?, 4)?;
        let updated = await_event(
            &observer,
            provider.existing_id,
            provider.baseline_ms + 2_000,
        )?;
        assert_eq!(
            (updated.change_kind.as_str(), updated.issue_key.as_str()),
            ("updated", "OPS-1")
        );
        let created = await_event(&observer, provider.new_id, provider.baseline_ms + 2_100)?;
        assert_eq!(
            (created.change_kind.as_str(), created.issue_key.as_str()),
            ("created", "OPS-2")
        );
        Ok(())
    })?;
    observer_cache.close()?;
    server.stop();
    let requests = provider.requests.lock().unwrap();
    assert_eq!(
        requests
            .iter()
            .map(|request| request.1.as_str())
            .collect::<Vec<_>>(),
        ["", "", "", "expired", "", "second"]
    );
    assert!(requests[2].2.duration_since(requests[1].2) >= Duration::from_secs(5));
    let state = restarted
        .poll_cursor_store(&key)?
        .read_poll_cursor()?
        .state
        .unwrap();
    assert_eq!((state.commit_count, state.reset_count), (4, 0));
    let position: Value = serde_json::from_str(&state.token)?;
    assert_eq!(position["cloudId"], CLOUD_ID);
    assert_eq!(position["project"], "id:10000");
    assert!(position.get("pageToken").is_none());
    assert_eq!(position["seenVersions"].as_array().unwrap().len(), 3);
    Ok(())
}

fn audit_project_picker() {
    let binding = RustJiraIssueChange::issue_changed_binding();
    let field = &binding.configuration_ui.as_ref().unwrap().units[0];
    assert!(!field.required);
    assert_eq!(field.unit_id, "projectPicker");
    for (port, value) in ["projectId", "projectKey", "projectName"]
        .iter()
        .zip(&field.bindings)
    {
        assert_eq!(&value.port, port);
        assert_eq!(value.json_pointer, format!("/{port}"));
    }
    for phrase in [
        "https://<your-site>.atlassian.net",
        "non-secret project ID",
        "blank to watch every browsable project",
    ] {
        assert!(field.description.contains(phrase));
    }
}

fn project_file(
    directory: &Path,
    endpoint: &str,
) -> Result<tempfile::NamedTempFile, Box<dyn Error>> {
    let mut file = tempfile::NamedTempFile::new_in(directory)?;
    file.write_all(&serde_json::to_vec(&json!({
        "schemaVersion": "connectors.dex.dev/local-connections/v1alpha1",
        "connections": [{
            "connectorId": "jira", "connectionName": CONNECTION_NAME, "provider": "atlassian",
            "modulePath": "github.com/superdurable/dex-connectors-library/connectors/atlassian/jira/go",
            "configuration": {"endpoint": endpoint, "cloudId": CLOUD_ID, "pollInterval": 5_000_000_000u64},
            "authMethodId": "oauth2", "credentialExpiresAt": "2090-01-01T00:00:00Z",
            "credentials": {"oauth_client_id": "fixture-client", "oauth_client_secret": "fixture-secret",
                            "access_token": "fixture-access", "refresh_token": "fixture-refresh"},
        }],
        "triggerBindings": [{
            "connectorId": "jira", "connectionName": CONNECTION_NAME, "triggerName": "issueChanged",
            "bindingName": BINDING_NAME,
            "configuration": {"projectId": "10000", "projectKey": "OPS", "projectName": "Operations"},
        }]
    }))?)?;
    Ok(file)
}
struct ProviderServer {
    shutdown: Option<tokio::sync::oneshot::Sender<()>>,
    thread: Option<std::thread::JoinHandle<()>>,
}

impl ProviderServer {
    fn stop(mut self) {
        self.join();
    }

    fn join(&mut self) {
        if let Some(shutdown) = self.shutdown.take() {
            let _ = shutdown.send(());
        }
        if let Some(thread) = self.thread.take() {
            thread.join().expect("Jira provider fixture thread");
        }
    }
}

impl Drop for ProviderServer {
    fn drop(&mut self) {
        self.join();
    }
}

fn run_provider(listener: TcpListener, provider: IssueSearch) -> ProviderServer {
    let app = Router::new().fallback(search).with_state(provider);
    let (shutdown, stop) = tokio::sync::oneshot::channel();
    let thread = std::thread::spawn(move || {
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
    ProviderServer {
        shutdown: Some(shutdown),
        thread: Some(thread),
    }
}

fn verify_with_running_worker(
    worker: &IssueChangeWorker,
    verify: impl FnOnce() -> Result<(), Box<dyn Error>>,
) -> Result<(), Box<dyn Error>> {
    let context = TriggerContext::new();
    std::thread::scope(|scope| {
        let running = scope.spawn(|| worker.run(&context));
        let verification = std::panic::catch_unwind(std::panic::AssertUnwindSafe(verify));
        context.cancellation().cancel();
        running
            .join()
            .expect("Jira Trigger runner thread")
            .map_err(|error| error as Box<dyn Error>)?;
        match verification {
            Ok(result) => result,
            Err(panic) => std::panic::resume_unwind(panic),
        }
    })
}

fn wait_until_committed(cursor: &PollCursorStore, minimum: i64) -> Result<(), Box<dyn Error>> {
    let deadline = Instant::now() + Duration::from_secs(30);
    loop {
        if cursor
            .read_poll_cursor()?
            .state
            .is_some_and(|state| state.commit_count >= minimum)
        {
            return Ok(());
        }
        if Instant::now() >= deadline {
            return Err(format!("Jira poll cursor did not reach commit {minimum}").into());
        }
        std::thread::park_timeout(Duration::from_millis(50));
    }
}

fn await_event(
    client: &Client,
    id: u64,
    updated_ms: u64,
) -> Result<IssueChangeInput, Box<dyn Error>> {
    let deadline = Instant::now() + Duration::from_secs(10);
    let flow = flow_id(id, updated_ms);
    let result = loop {
        match client.wait_for_flow_with_timeout(&flow, Duration::from_secs(2)) {
            Err(SdkError::FlowNotFound { .. }) if Instant::now() < deadline => {
                std::thread::park_timeout(Duration::from_millis(50));
            }
            result => break result?,
        }
    };
    assert_eq!(result.status(), FlowStatus::Completed);
    let event: IssueChangeInput = result.single_output()?;
    assert_eq!(event.issue_id, id.to_string());
    assert_eq!(event.updated_at, timestamp(updated_ms).to_string());
    assert_eq!(event.cloud_id, CLOUD_ID);
    Ok(event)
}

fn flow_id(id: u64, updated_ms: u64) -> String {
    let digest = Sha256::digest(format!("{CLOUD_ID}\0{id}\0{updated_ms}"));
    let hash: String = digest[..16]
        .iter()
        .map(|byte| format!("{byte:02x}"))
        .collect();
    format!("rust-jira-{hash}")
}

fn timestamp(ms: u64) -> Rfc3339NanoTimestamp {
    Rfc3339NanoTimestamp::from_system_time_utc(UNIX_EPOCH + Duration::from_millis(ms))
}
