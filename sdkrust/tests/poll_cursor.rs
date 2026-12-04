// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Go-recorded cursor keys, byte-exact documents, recovery and durable local writes.

use base64::{Engine, engine::general_purpose::STANDARD};
use dex_connectors_sdk::projectconfig::poll_cursor::*;
use dex_connectors_sdk::projectconfig::trigger_inbox::TriggerInboxKey;
use dex_connectors_sdk::projectconfig::{
    InMemoryObjectStore, ObjectStore, ProjectConfigError, ProjectConfigResult, ProjectObject,
    Scope, load_dex_web_project,
};
use serde_json::Value;
use std::sync::{Arc, Barrier, Mutex};

fn scope() -> Scope {
    Scope::new("sample-project", "preview")
}
fn binding() -> TriggerInboxKey {
    TriggerInboxKey::new("sample", "main", "itemCreated", "orders")
}
fn position(token: &str) -> PollCursorState {
    PollCursorState {
        token: token.into(),
        commit_count: 1,
        ..Default::default()
    }
}
fn cases() -> Value {
    serde_json::from_slice(include_bytes!(
        "../../sdkpython/tests/fixtures/go-poll-cursor-cases.json"
    ))
    .expect("Go cursor fixture")
}
fn bytes(value: &Value) -> Vec<u8> {
    STANDARD
        .decode(value.as_str().expect("base64 field"))
        .expect("base64 bytes")
}

#[test]
fn replays_go_cursor_corpus() {
    let fixture = cases();
    let objects = Arc::new(InMemoryObjectStore::new());
    for case in fixture["keys"].as_array().expect("key cases") {
        let field = |key: &str| case[key].as_str().expect("key component");
        let store = if let Some(feed) = case["feedName"].as_str() {
            PollCursorStore::for_feed(
                objects.clone(),
                &scope(),
                &PollFeedKey {
                    connector_id: field("connectorId").into(),
                    connection_name: field("connectionName").into(),
                    feed_name: feed.into(),
                },
            )
        } else {
            PollCursorStore::new(
                objects.clone(),
                &scope(),
                &TriggerInboxKey::new(
                    field("connectorId"),
                    field("connectionName"),
                    field("triggerName"),
                    field("bindingName"),
                ),
            )
        }
        .expect("valid key");
        assert_eq!(store.key(), field("key"));
    }
    for case in fixture["documents"].as_array().expect("documents") {
        let expected = bytes(&case["document"]);
        let state = decode_poll_cursor_document(&expected).expect("Go document");
        assert_eq!(
            encode_poll_cursor_document(state.as_ref()).expect("encode"),
            expected,
            "{}",
            case["name"]
        );
    }
    for case in fixture["decoding"].as_array().expect("decoder cases") {
        let result = decode_poll_cursor_document(&bytes(&case["input"]));
        if case["error"] == true {
            assert!(
                matches!(result, Err(ProjectConfigError::PollCursorDocumentInvalid)),
                "{}",
                case["name"]
            );
        } else {
            assert_eq!(
                encode_poll_cursor_document(
                    result
                        .unwrap_or_else(|error| panic!("{}: {error}", case["name"]))
                        .as_ref()
                )
                .expect("encode"),
                bytes(&case["reencoded"]),
                "{}",
                case["name"]
            );
        }
    }
}

#[test]
fn preserves_raw_values_and_decodes_go_unicode() {
    let document = br#"{"schemaVersion":"connectors.dex.dev/project-poll-cursor/v1alpha1","state":{"token":"\uD800a\uDC00\uD83D\uDE00","snapshot":{"entries":[{"key":"a","hash":"abcdef0123456789","value":{ "n":1e+20,"n":-0,"text":"\uD800" }}]}}}"#;
    let state = decode_poll_cursor_document(document)
        .expect("valid")
        .expect("seeded");
    assert_eq!(state.token, "�a�😀");
    let raw = state.snapshot.as_ref().expect("snapshot").entries[0]
        .value
        .as_deref()
        .expect("value");
    assert_eq!(raw, br#"{ "n":1e+20,"n":-0,"text":"\uD800" }"#);
    let encoded = encode_poll_cursor_document(Some(&state)).expect("encode");
    let text = String::from_utf8(encoded).expect("document utf8");
    assert!(text.contains(r#"{"n":1e+20,"n":-0,"text":"\uD800"}"#));
}

#[derive(Clone, Copy)]
enum WriteOutcome {
    Before,
    After,
    Competing,
    ReadFails,
}
struct UncertainStore {
    objects: InMemoryObjectStore,
    outcome: Mutex<Option<WriteOutcome>>,
    fail_read: std::sync::atomic::AtomicBool,
}
impl UncertainStore {
    fn uncertain(
        &self,
        write: impl FnOnce(&[u8]) -> ProjectConfigResult<ProjectObject>,
        contents: &[u8],
    ) -> ProjectConfigResult<ProjectObject> {
        let outcome = self.outcome.lock().expect("outcome").take();
        match outcome {
            None => return write(contents),
            Some(WriteOutcome::After) => {
                write(contents)?;
            }
            Some(WriteOutcome::Competing) => {
                write(&encode_poll_cursor_document(Some(&position("competitor")))?)?;
            }
            Some(WriteOutcome::ReadFails) => {
                self.fail_read
                    .store(true, std::sync::atomic::Ordering::SeqCst);
            }
            Some(WriteOutcome::Before) => {}
        }
        Err(ProjectConfigError::OutcomeUnknown("unknown write".into()))
    }
}
impl ObjectStore for UncertainStore {
    fn create_object(&self, key: &str, contents: &[u8]) -> ProjectConfigResult<ProjectObject> {
        self.uncertain(|value| self.objects.create_object(key, value), contents)
    }
    fn compare_and_swap_object(
        &self,
        key: &str,
        revision: &str,
        contents: &[u8],
    ) -> ProjectConfigResult<ProjectObject> {
        self.uncertain(
            |value| self.objects.compare_and_swap_object(key, revision, value),
            contents,
        )
    }
    fn read_object(&self, key: &str, version: &str) -> ProjectConfigResult<ProjectObject> {
        if self
            .fail_read
            .swap(false, std::sync::atomic::Ordering::SeqCst)
        {
            return Err(ProjectConfigError::Io("read unavailable".into()));
        }
        self.objects.read_object(key, version)
    }
}
#[test]
fn reconciles_unknown_writes_without_resending() {
    let objects = Arc::new(UncertainStore {
        objects: InMemoryObjectStore::new(),
        outcome: Mutex::new(Some(WriteOutcome::Before)),
        fail_read: false.into(),
    });
    let store = PollCursorStore::new(objects.clone(), &scope(), &binding()).expect("store");
    let absent = store
        .read_poll_cursor()
        .expect("unknown create before send");
    assert!(absent.state.is_none() && absent.revision.is_empty());
    *objects.outcome.lock().expect("injection") = Some(WriteOutcome::After);
    let written = store
        .replace_poll_cursor("", position("first"))
        .expect("reconcile create");
    *objects.outcome.lock().expect("injection") = Some(WriteOutcome::After);
    let written = store
        .replace_poll_cursor(&written.revision, position("next"))
        .expect("reconcile CAS");
    *objects.outcome.lock().expect("injection") = Some(WriteOutcome::ReadFails);
    assert!(matches!(
        store.replace_poll_cursor(&written.revision, position("unconfirmed")),
        Err(ProjectConfigError::OutcomeUnknown(_))
    ));
    *objects.outcome.lock().expect("injection") = Some(WriteOutcome::Competing);
    assert!(matches!(
        store.replace_poll_cursor(&written.revision, position("lost")),
        Err(ProjectConfigError::ObjectConflict(_))
    ));
    assert_eq!(
        store
            .read_poll_cursor()
            .expect("winner")
            .state
            .expect("state")
            .token,
        "competitor"
    );
}

#[test]
fn refuses_corrupt_heads_and_oversized_writes() {
    let objects = Arc::new(InMemoryObjectStore::new());
    let store = PollCursorStore::new(objects.clone(), &scope(), &binding()).expect("store");
    let corrupt = objects
        .create_object(store.key(), b"{}")
        .expect("existing corrupt head");
    assert!(matches!(
        store.read_poll_cursor(),
        Err(ProjectConfigError::PollCursorDocumentInvalid)
    ));
    let large = position(&"x".repeat(MAX_POLL_CURSOR_TOKEN_BYTES + 1));
    assert!(matches!(
        store.replace_poll_cursor(&corrupt.etag, large),
        Err(ProjectConfigError::PollCursorTooLarge)
    ));
    assert_eq!(
        objects.read_object(store.key(), "").expect("head").contents,
        b"{}"
    );
    let entry = KeyedSnapshotEntry {
        key: "a".into(),
        hash: "1234567890abcdef".into(),
        value: Some(format!("\"{}\"", "x".repeat(8 << 20)).into_bytes()),
        seen: 0,
    };
    let state = PollCursorState {
        snapshot: Some(KeyedSnapshot {
            entries: vec![entry],
        }),
        ..Default::default()
    };
    assert!(matches!(
        encode_poll_cursor_document(Some(&state)),
        Err(ProjectConfigError::PollCursorTooLarge)
    ));
}

#[test]
fn dex_web_reopens_committed_cursors_and_orders_independent_writers() {
    let (_directory, path) = local_project();
    for shared in [false, true] {
        let open = || {
            let project = load_dex_web_project(&path).expect("Dex Web project");
            if shared {
                project.poll_feed_cursor_store(&PollFeedKey {
                    connector_id: "sample".into(),
                    connection_name: "main".into(),
                    feed_name: "items".into(),
                })
            } else {
                project.poll_cursor_store(&binding())
            }
            .expect("cursor")
        };
        let replicas = [open(), open()];
        let unseeded = replicas[0].read_poll_cursor().expect("head");
        assert!(unseeded.state.is_none() && !unseeded.revision.is_empty());
        let gate = Barrier::new(2);
        let attempts = std::thread::scope(|scope| {
            let handles: Vec<_> = replicas
                .iter()
                .enumerate()
                .map(|(i, store)| {
                    let gate = &gate;
                    let revision = &unseeded.revision;
                    scope.spawn(move || {
                        gate.wait();
                        store.replace_poll_cursor(revision, position(&format!("writer{i}")))
                    })
                })
                .collect();
            handles
                .into_iter()
                .map(|worker| worker.join().expect("writer"))
                .collect::<Vec<_>>()
        });
        assert_eq!(
            attempts
                .iter()
                .filter(|r| matches!(r, Err(ProjectConfigError::ObjectConflict(_))))
                .count(),
            1
        );
        let winner = attempts
            .into_iter()
            .find_map(Result::ok)
            .expect("exactly one winner");
        let restored = open().read_poll_cursor().expect("reopened");
        assert_eq!(restored.revision, winner.revision);
        assert!(restored.state == winner.state);
    }
}

fn local_project() -> (tempfile::TempDir, std::path::PathBuf) {
    let directory = tempfile::tempdir().expect("directory");
    let path = directory.path().join("connections.json");
    std::fs::write(
        &path,
        br#"{"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[]}"#,
    )
    .expect("write");
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        std::fs::set_permissions(&path, std::fs::Permissions::from_mode(0o600))
            .expect("permissions");
    }
    (directory, path)
}

#[test]
fn competing_pollers_record_every_pending_event_before_committing() {
    use dex_connectors_sdk::projectconfig::trigger_inbox::PendingTriggerEvent;
    let (_directory, path) = local_project();
    let open = || {
        load_dex_web_project(&path)
            .expect("project")
            .trigger_inbox(binding())
            .expect("inbox")
    };
    let inboxes = [open(), open()];
    let gate = Barrier::new(inboxes.len());
    std::thread::scope(|scope| {
        for (index, inbox) in inboxes.iter().enumerate() {
            let gate = &gate;
            scope.spawn(move || {
                gate.wait();
                inbox
                    .add(PendingTriggerEvent {
                        id: format!("poll-{index}"),
                        event: b"{}".to_vec(),
                    })
                    .expect("event becomes durable");
            });
        }
    });
    for inbox in [&inboxes[0], &inboxes[1], &open()] {
        let mut ids = inbox
            .pending()
            .expect("read both workers' events")
            .into_iter()
            .map(|event| event.id)
            .collect::<Vec<_>>();
        ids.sort();
        assert_eq!(ids, ["poll-0", "poll-1"]);
    }
}

#[test]
fn refuses_misnamed_inbox_versions_before_cleaning_stale_files() {
    use dex_connectors_sdk::projectconfig::trigger_inbox::PendingTriggerEvent;
    let (directory, path) = local_project();
    let project = load_dex_web_project(&path).expect("local project");
    let inbox = project.trigger_inbox(binding()).expect("local inbox");
    inbox
        .add(PendingTriggerEvent {
            id: "retain".into(),
            event: b"{}".to_vec(),
        })
        .expect("record");
    let inbox_directory = directory.path().join("trigger-inboxes");
    let head = std::fs::read_dir(&inbox_directory)
        .expect("inbox directory")
        .map(|file| file.expect("file").path())
        .find(|file| {
            file.extension()
                .is_some_and(|extension| extension == "json")
        })
        .expect("versioned head");
    let before = std::fs::read(&head).expect("head");
    std::fs::write(inbox_directory.join("wrong-version.json"), &before).expect("misnamed version");
    assert!(load_dex_web_project(&path).is_err());
    assert_eq!(std::fs::read(head).expect("original retained"), before);
}
