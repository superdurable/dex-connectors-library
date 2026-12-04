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
    collections::BTreeMap,
    io::Write,
    net::TcpListener,
    sync::Mutex,
    time::{Instant, SystemTime, UNIX_EPOCH},
};

const CLOUD_ID: &str = "11223344-a1b2-4b33-8c44-def123456789";

#[derive(Clone)]
struct PageSearch {
    first_page: String,
    second_page: String,
    requests: Arc<Mutex<Vec<(String, String, Instant)>>>,
}

impl PageSearch {
    fn version(&self, page_id: &str, version: i64) -> Value {
        json!({
            "id": page_id,
            "type": "page",
            "status": "current",
            "title": "Remote work policy",
            "space": {"id": 98306, "key": "OPS"},
            "version": {"number": version, "when": Rfc3339NanoTimestamp::now_utc()},
            "_links": {"webui": format!("/spaces/OPS/pages/{page_id}")},
        })
    }
}

async fn search(State(provider): State<PageSearch>, uri: Uri, headers: HeaderMap) -> Response {
    let expected_path = format!("/ex/confluence/{CLOUD_ID}/wiki/rest/api/content/search");
    let query: BTreeMap<_, _> =
        form_urlencoded::parse(uri.query().unwrap_or_default().as_bytes()).collect();
    let cql = query.get("cql").map(|cql| cql.as_ref()).unwrap_or_default();
    let cursor = query
        .get("cursor")
        .map(|cursor| cursor.as_ref())
        .unwrap_or_default();
    if uri.path() != expected_path
        || headers
            .get("Authorization")
            .and_then(|header| header.to_str().ok())
            != Some("Bearer fixture-access")
        || query.get("expand").map(|value| value.as_ref()) != Some("space,version")
        || query.get("limit").map(|value| value.as_ref()) != Some("100")
        || !cql.starts_with("type = page AND space = \"OPS\" AND lastmodified >= \"")
        || !cql.ends_with("\" ORDER BY lastmodified DESC")
    {
        return StatusCode::BAD_REQUEST.into_response();
    }
    let mut requests = provider.requests.lock().unwrap();
    requests.push((cql.into(), cursor.into(), Instant::now()));
    let mut next = "";
    let results = match (requests.len(), cursor) {
        (1, "") => vec![provider.version(&provider.first_page, 1)],
        (2, "") => return (StatusCode::TOO_MANY_REQUESTS, [("Retry-After", "1")]).into_response(),
        (3, "") => {
            next = "/wiki/rest/api/content/search?cursor=expired";
            vec![provider.version(&provider.first_page, 3)]
        }
        (4, "expired") => return StatusCode::BAD_REQUEST.into_response(),
        (5, "") => {
            next = "/wiki/rest/api/content/search?cursor=second";
            vec![provider.version(&provider.first_page, 3)]
        }
        (6, "second") => vec![
            provider.version(&provider.first_page, 2),
            provider.version(&provider.second_page, 1),
        ],
        _ => return StatusCode::BAD_REQUEST.into_response(),
    };
    Json(json!({
        "results": results,
        "_links": {"base": "https://ops.atlassian.net/wiki", "next": next},
    }))
    .into_response()
}

#[test]
fn restarts_dex_trigger_with_pagination_rate_limit_and_stale_versions() -> Result<(), Box<dyn Error>>
{
    audit_picker();
    let unique = SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos();
    let provider = PageSearch {
        first_page: unique.to_string(),
        second_page: (unique + 1).to_string(),
        requests: Arc::new(Mutex::new(Vec::new())),
    };
    let listener = TcpListener::bind(("127.0.0.1", 0))?;
    listener.set_nonblocking(true)?;
    let endpoint = format!("http://{}", listener.local_addr()?);
    let directory = tempfile::tempdir()?;
    let connections = project_file(directory.path(), &endpoint)?;
    let project = load_dex_web_project(connections.path())?;
    let key = TriggerInboxKey::new("confluence", CONNECTION_NAME, "pageChanged", BINDING_NAME);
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
        Registry::new().register(RustConfluencePageChange::default())?,
        observer_cache.clone(),
        ClientOptions::new().server_address(address),
    )?;
    let (seed_dir, resumed_dir) = (tempfile::tempdir()?, tempfile::tempdir()?);
    let seed = PageChangeWorker::open(&project, seed_dir.path())?;
    verify_with_running_worker(&seed, || {
        wait_until_committed(&project.poll_cursor_store(&key)?, 1)?;
        assert_absent(&observer, &provider.first_page, 1);
        Ok(())
    })?;

    let restarted = load_dex_web_project(connections.path())?;
    let worker = PageChangeWorker::open(&restarted, resumed_dir.path())?;
    verify_with_running_worker(&worker, || {
        wait_until_committed(&restarted.poll_cursor_store(&key)?, 5)?;
        let edited = await_event(&observer, &provider.first_page, 3)?;
        assert_eq!(edited.change_kind, "updated");
        let created = await_event(&observer, &provider.second_page, 1)?;
        assert_eq!(created.change_kind, "created");
        assert_absent(&observer, &provider.first_page, 1);
        assert_absent(&observer, &provider.first_page, 2);
        Ok(())
    })?;
    observer_cache.close()?;
    server.stop();
    let requests = provider.requests.lock().unwrap();
    assert_eq!(requests.len(), 6);
    assert!(requests[2].2.duration_since(requests[1].2) >= Duration::from_secs(10));
    assert!(
        requests[2..]
            .iter()
            .all(|request| request.0 == requests[2].0)
    );
    assert_eq!(
        requests[2..]
            .iter()
            .map(|request| &*request.1)
            .collect::<Vec<_>>(),
        ["", "expired", "", "second"],
    );
    let state = load_dex_web_project(connections.path())?
        .poll_cursor_store(&key)?
        .read_poll_cursor()?
        .state
        .unwrap();
    let token: Value = serde_json::from_str(&state.token)?;
    assert_eq!(state.commit_count, 5);
    assert_eq!(state.reset_count, 0);
    assert_eq!(token["cloudId"], CLOUD_ID);
    assert_eq!(token["spaceKey"], "OPS");
    assert!(token.get("scan").is_none());
    let snapshot = state.snapshot.unwrap();
    assert_eq!(snapshot.entries.len(), 2);
    assert!(snapshot.entries.iter().any(|entry| entry.key == provider.first_page
        && serde_json::from_slice::<Value>(entry.value.as_ref().unwrap()).unwrap()["versionNumber"] == 3));
    Ok(())
}

fn audit_picker() {
    let binding = RustConfluencePageChange::page_changed_binding();
    let field = &binding.configuration_ui.as_ref().unwrap().units[0];
    assert!(!field.required);
    assert_eq!(field.unit_id, "spacePicker");
    for (output, binding) in ["spaceId", "spaceKey", "spaceName"]
        .iter()
        .zip(&field.bindings)
    {
        assert_eq!(&binding.port, output);
        assert_eq!(binding.json_pointer, format!("/{output}"));
    }
    for phrase in [
        "https://<your-site>.atlassian.net/wiki/spaces",
        "non-secret space ID",
        "blank to watch every visible space",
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
            "connectorId": "confluence", "connectionName": CONNECTION_NAME, "provider": "atlassian",
            "modulePath": "github.com/superdurable/dex-connectors-library/connectors/atlassian/confluence/go",
            "configuration": {"endpoint": endpoint, "cloudId": CLOUD_ID, "pollInterval": 10_000_000_000u64},
            "authMethodId": "oauth2", "credentialExpiresAt": "2090-01-01T00:00:00Z",
            "credentials": {"oauth_client_id": "fixture-client", "oauth_client_secret": "fixture-secret",
                            "access_token": "fixture-access", "refresh_token": "fixture-refresh"},
        }],
        "triggerBindings": [{
            "connectorId": "confluence", "connectionName": CONNECTION_NAME, "triggerName": "pageChanged",
            "bindingName": BINDING_NAME,
            "configuration": {"spaceId": "98306", "spaceKey": "OPS", "spaceName": "Operations"},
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
            thread.join().expect("Confluence provider fixture thread");
        }
    }
}

impl Drop for ProviderServer {
    fn drop(&mut self) {
        self.join();
    }
}

fn run_provider(listener: TcpListener, provider: PageSearch) -> ProviderServer {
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
    worker: &PageChangeWorker,
    verify: impl FnOnce() -> Result<(), Box<dyn Error>>,
) -> Result<(), Box<dyn Error>> {
    let context = TriggerContext::new();
    std::thread::scope(|scope| {
        let running = scope.spawn(|| worker.run(&context));
        let verification = std::panic::catch_unwind(std::panic::AssertUnwindSafe(verify));
        context.cancellation().cancel();
        running
            .join()
            .expect("Confluence Trigger runner thread")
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
            return Err(format!("Confluence poll cursor did not reach commit {minimum}").into());
        }
        std::thread::park_timeout(Duration::from_millis(50));
    }
}

fn await_event(
    client: &Client,
    page_id: &str,
    version: i64,
) -> Result<PageChangeInput, Box<dyn Error>> {
    let deadline = Instant::now() + Duration::from_secs(10);
    let id = flow_id(page_id, version);
    let result = loop {
        match client.wait_for_flow_with_timeout(&id, Duration::from_secs(2)) {
            Err(SdkError::FlowNotFound { .. }) if Instant::now() < deadline => {
                std::thread::park_timeout(Duration::from_millis(50));
            }
            result => break result?,
        }
    };
    assert_eq!(result.status(), FlowStatus::Completed);
    let event: PageChangeInput = result.single_output()?;
    assert_eq!(event.page_id, page_id);
    assert_eq!(event.version, version);
    assert_eq!(event.space_key, "OPS");
    assert_eq!(event.cloud_id, CLOUD_ID);
    Ok(event)
}

fn assert_absent(client: &Client, page_id: &str, version: i64) {
    assert!(matches!(
        client.wait_for_flow_with_timeout(&flow_id(page_id, version), Duration::from_secs(1)),
        Err(SdkError::FlowNotFound { .. })
    ));
}

fn flow_id(page_id: &str, version: i64) -> String {
    use std::fmt::Write as _;
    let mut id = String::from("rust-confluence-page-");
    for byte in &Sha256::digest(format!("{CLOUD_ID}\0{page_id}\0{version}"))[..16] {
        write!(&mut id, "{byte:02x}").unwrap();
    }
    id
}
