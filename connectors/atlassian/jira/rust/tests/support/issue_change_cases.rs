// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::*;
use crate::{Config, Credentials};
use dex_connectors_sdk::{
    SecretString, StaticCredentialProvider,
    providerhttp::{
        ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, ProviderHttpResponse,
        ProviderHttpTransport, ResponseHeaders,
    },
};
use std::{
    collections::{HashMap, VecDeque},
    io::Cursor,
    sync::Mutex,
    time::UNIX_EPOCH,
};

const GO_CASES: &str = include_str!("../../../python/tests/fixtures/go-issue-change-cases.json");
const CLOUD: &str = "1324a887-45db-1bf4-1e99-ef0ff456d421";
const START: i64 = 1_793_610_000_000;

#[test]
fn agrees_with_go_cursor_and_event_recordings() {
    let cases = fixtures();
    for fixture in cases["decode"].as_array().unwrap() {
        let token = fixture["token"].as_str().unwrap();
        let decoded = IssueChangeCursor::decode(token);
        assert_eq!(decoded.is_some(), fixture["isValid"], "{token}");
        if let Some(position) = decoded {
            assert_eq!(json!(position), fixture["position"], "{token}");
        }
    }
    for fixture in cases["encode"].as_array().unwrap() {
        let decoded = IssueChangeCursor::decode(&fixture["position"].to_string()).unwrap();
        assert_eq!(decoded.encode().unwrap(), fixture["token"]);
    }
    for fixture in cases["seenVersions"].as_array().unwrap() {
        let previous: Vec<String> = serde_json::from_value(fixture["previous"].clone()).unwrap();
        let versions: Vec<(String, i64)> =
            serde_json::from_value(fixture["versions"].clone()).unwrap();
        let delivered: Vec<_> = versions
            .into_iter()
            .map(|(issue_id, updated_ms)| IssueVersion {
                issue_id,
                updated_ms,
            })
            .collect();
        assert_eq!(
            json!(recent_versions(
                &previous,
                &delivered,
                fixture["updatedThrough"].as_i64().unwrap()
            )),
            fixture["kept"]
        );
    }
    for fixture in cases["events"].as_array().unwrap() {
        let issue = Issue::decode(fixture["resource"].clone(), &[], false).unwrap();
        let event = event(CLOUD, issue);
        let payload: Value = serde_json::from_str(fixture["payload"].as_str().unwrap()).unwrap();
        assert_eq!(event.id, fixture["eventId"]);
        assert_eq!(event.occurred_at.to_string(), fixture["occurredAt"]);
        assert_eq!(json!(event.payload), payload);
    }
}

#[test]
fn agrees_with_go_seed_and_fetch() {
    let established = issue(1, "OPS", START, START + 602_000);
    let created = issue(2, "OPS", START + 601_000, START + 601_000);
    let revised = issue(2, "OPS", START + 601_000, START + 633_000);
    let mut scenario = Scenario::new(
        "seedAndFetch",
        vec![
            page(vec![], ""),
            page(vec![created.clone(), established.clone()], ""),
            page(vec![created, established.clone()], ""),
            page(vec![established, revised], ""),
        ],
        operations(),
        0,
    );
    scenario.poll(START + 600_000);
    scenario.poll(START + 603_000);
    scenario.poll(START + 633_000);
    scenario.poll(START + 633_000);
    scenario.verify();
}

#[test]
fn agrees_with_go_rejected_and_stale_page_tokens() {
    for (name, count, restarted_at, rejects) in [
        ("rejectedPageToken", 150, 150, true),
        ("staleSequence", 120, 121_120, false),
    ] {
        let recorded = fixtures()["scenarios"][name].clone();
        let recorded_requests = recorded["requests"].as_array().unwrap();
        let first_token = recorded_requests[2]["nextPageToken"]
            .as_str()
            .filter(|token| !token.is_empty())
            .map(ToOwned::to_owned)
            .unwrap_or_else(|| {
                let first_position =
                    IssueChangeCursor::decode(recorded["tokens"][1].as_str().unwrap()).unwrap();
                first_position.page_token
            });
        let final_token = recorded_requests.last().unwrap()["nextPageToken"]
            .as_str()
            .unwrap();
        let issues: Vec<_> = (1..=count)
            .map(|index| issue(index, "OPS", START + index, START + index))
            .collect();
        let mut pages = vec![page(vec![], ""), page(issues[..100].to_vec(), &first_token)];
        if rejects {
            pages.push(Value::Null);
        }
        pages.push(page(issues[..100].to_vec(), final_token));
        pages.push(page(issues[100..].to_vec(), ""));
        let mut scenario = Scenario::new(name, pages, operations(), 0);
        scenario.poll(START);
        scenario.poll(START + count);
        scenario.poll(START + restarted_at);
        scenario.poll(START + restarted_at);
        scenario.verify();
    }
}

#[test]
fn agrees_with_go_page_boundary_and_provider_clock() {
    let issues: Vec<_> = (1..=150)
        .map(|index| issue(index, "OPS", START + index * 12_000, START + index * 12_000))
        .collect();
    let mut remaining = issues[89..149].to_vec();
    remaining.push(issue(11, "OPS", START + 132_000, START + 1_800_000));
    remaining.push(issues[149].clone());
    let mut backlog = Scenario::new(
        "backlogShift",
        vec![
            page(vec![], ""),
            page(issues[..100].to_vec(), "discarded-offset"),
            page(remaining, ""),
        ],
        operations(),
        0,
    );
    backlog.poll(START);
    backlog.poll(START + 1_800_000);
    backlog.poll(START + 1_800_000);
    backlog.verify();

    let hr = issue(2, "HR", START + 1000, START + 1000);
    let mut skewed = Scenario::new(
        "skewedClock",
        vec![
            page(vec![], ""),
            page(
                vec![issue(1, "OPS", START + 1000, START + 1000), hr.clone()],
                "",
            ),
            page(vec![hr], ""),
        ],
        IssueChangedTriggerConfiguration::default(),
        600_000,
    );
    skewed.poll(START);
    skewed.poll(START + 1000);
    let previous = skewed.tokens.last().cloned();
    skewed.fetcher.project_identity = "key:HR".into();
    skewed.fetcher.project_clause = "project = \"HR\" AND ".into();
    assert!(matches!(
        skewed
            .fetcher
            .fetch(&TriggerContext::new(), previous.as_deref()),
        Err(FetchError::InvalidCursor)
    ));
    let baseline = skewed
        .fetcher
        .fetch(&TriggerContext::new(), None)
        .ok()
        .unwrap();
    assert!(baseline.events.is_empty());
    skewed.tokens.push(baseline.token);
    skewed.verify();
}

fn fixtures() -> Value {
    serde_json::from_str(GO_CASES).unwrap()
}

fn operations() -> IssueChangedTriggerConfiguration {
    IssueChangedTriggerConfiguration {
        project_id: "10000".into(),
        ..Default::default()
    }
}

fn issue(index: i64, project: &str, created: i64, updated: i64) -> Value {
    json!({
        "id": (20000 + index).to_string(), "key": format!("{project}-{index}"),
        "fields": {
            "summary": "Fixture", "status":{"id":"1","name":"To Do","statusCategory":{"key":"new"}},
            "issuetype":{"id":"10001","name":"Task"},
            "project":{"id":"10000","key":project,"name":project},
            "created": Rfc3339NanoTimestamp::from_system_time_utc(system_time(created)),
            "updated": Rfc3339NanoTimestamp::from_system_time_utc(system_time(updated)),
        },
    })
}

fn system_time(ms: i64) -> SystemTime {
    UNIX_EPOCH + Duration::from_millis(ms.try_into().unwrap())
}

fn page(issues: Vec<Value>, next: &str) -> Value {
    json!({"issues": issues, "nextPageToken": next})
}

struct Scenario {
    expected: Value,
    provider: Arc<ScenarioProvider>,
    fetcher: IssueChangeFetcher,
    tokens: Vec<String>,
    event_ids: Vec<String>,
    keys: Vec<String>,
    kinds: Vec<IssueChangeKind>,
    has_more: Vec<bool>,
}

impl Scenario {
    fn new(
        name: &str,
        responses: Vec<Value>,
        configuration: IssueChangedTriggerConfiguration,
        skew: i64,
    ) -> Self {
        let expected = fixtures()["scenarios"][name].clone();
        let requests = expected["requests"].as_array().unwrap();
        assert_eq!(responses.len(), requests.len(), "{name}");
        let provider = Arc::new(ScenarioProvider {
            exchanges: Mutex::new(requests.iter().cloned().zip(responses).collect()),
            now: AtomicI64::new(START),
        });
        let connection = ConnectionRef::new("atlassian", "jira");
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            connection.clone(),
            Credentials {
                client_id: "fixture-id".into(),
                client_secret: SecretString::new("fixture-secret"),
                access_token: SecretString::new("fixture-access"),
                refresh_token: SecretString::new("fixture-refresh"),
            },
        )]));
        let transport =
            ProviderHttpClient::with_transport(provider.clone(), Duration::from_secs(3)).unwrap();
        let client = Client::with_http_client(
            Config {
                cloud_id: CLOUD.into(),
                ..Config::default()
            },
            Arc::new(credentials),
            transport,
        )
        .unwrap();
        let mut fetcher =
            IssueChangeFetcher::new(Arc::new(client), &connection, configuration).unwrap();
        let provider_clock = provider.clone();
        fetcher.clock = Box::new(move || provider_clock.now.load(Ordering::Relaxed) + skew);
        Self {
            expected,
            provider,
            fetcher,
            tokens: Vec::new(),
            event_ids: Vec::new(),
            keys: Vec::new(),
            kinds: Vec::new(),
            has_more: Vec::new(),
        }
    }

    fn poll(&mut self, at: i64) {
        self.provider.now.store(at, Ordering::Relaxed);
        let before = self.tokens.last().map(String::as_str);
        let page = self
            .fetcher
            .fetch(&TriggerContext::new(), before)
            .ok()
            .expect("valid Jira page");
        if before.is_some() {
            self.has_more.push(page.more);
        }
        self.tokens.push(page.token);
        for change in page.events {
            self.event_ids.push(change.id);
            self.keys.push(change.payload.issue.key);
            self.kinds.push(change.payload.change_kind);
        }
    }

    fn verify(self) {
        assert_eq!(json!(self.tokens), self.expected["tokens"]);
        assert_eq!(json!(self.event_ids), self.expected["eventIds"]);
        assert_eq!(json!(self.keys), self.expected["keys"]);
        assert_eq!(json!(self.kinds), self.expected["kinds"]);
        assert_eq!(json!(self.has_more), self.expected["hasMore"]);
        assert!(self.provider.exchanges.lock().unwrap().is_empty());
    }
}

struct ScenarioProvider {
    exchanges: Mutex<VecDeque<(Value, Value)>>,
    now: AtomicI64,
}

impl ProviderHttpTransport for ScenarioProvider {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let (expected, body) = self
            .exchanges
            .lock()
            .unwrap()
            .pop_front()
            .expect("recorded Go search");
        let jql = expected["jql"].as_str().unwrap();
        let token = expected["nextPageToken"].as_str().unwrap();
        assert_eq!(request.method, "POST");
        assert_eq!(
            request.url,
            format!("https://api.atlassian.com/ex/jira/{CLOUD}/rest/api/3/search/jql")
        );
        let fields = if jql.ends_with("DESC") {
            &["updated"][..]
        } else {
            STANDARD_FIELDS
        };
        let mut parameters = json!({"jql": jql, "maxResults": 100, "fields": fields});
        if !token.is_empty() {
            parameters["nextPageToken"] = token.into();
        }
        assert_eq!(
            serde_json::from_slice::<Value>(&request.body).unwrap(),
            parameters
        );
        let headers = ResponseHeaders::new(vec![(
            "Date".into(),
            httpdate::fmt_http_date(system_time(self.now.load(Ordering::Relaxed))),
        )]);
        Ok(ProviderHttpResponse::new(
            expected["status"].as_u64().unwrap() as u16,
            headers,
            Box::new(Cursor::new(body.to_string().into_bytes())),
        ))
    }
}
