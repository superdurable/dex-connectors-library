// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::*;
use crate::Credentials;
use dex_connectors_sdk::{
    SecretString, StaticCredentialProvider,
    providerhttp::{
        ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, ProviderHttpResponse,
        ProviderHttpTransport, ResponseHeaders,
    },
};
use serde_json::json;
use sha2::{Digest, Sha256};
use std::{collections::HashMap, io::Cursor, sync::Mutex};
use url::Url;

const CONNECTION: &str = "trello-cards";
const ENDPOINT: &str = "https://api.trello.com/1";
const MEMBER_ID: &str = "5a1e4c7b2f0d3e6a9b8c7d6e";

#[derive(Default)]
struct Board {
    visible: Mutex<Vec<Value>>,
    recorded: Mutex<Vec<Value>>,
    error: Mutex<Option<(u16, &'static str, Option<&'static str>)>>,
}

impl ProviderHttpTransport for Board {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        assert_eq!(request.method, "GET");
        assert_eq!(
            request
                .headers
                .iter()
                .find(|(key, _)| key == "Authorization")
                .map(|(_, value)| value.as_str()),
            Some(r#"OAuth oauth_consumer_key="fixture-key", oauth_token="fixture-token""#)
        );
        assert!(request.body.is_empty());
        let url = Url::parse(&request.url).unwrap();
        let mut parameters: Map<_, _> = url
            .query_pairs()
            .map(|(name, value)| (name.into_owned(), json!(value)))
            .collect();
        parameters.insert("path".into(), json!(url.path()));
        self.recorded.lock().unwrap().push(json!(parameters));
        if let Some((status, message, retry_after)) = self.error.lock().unwrap().take() {
            let headers = retry_after
                .into_iter()
                .map(|value| ("Retry-After".into(), value.into()))
                .collect();
            return Ok(response(
                status,
                message.as_bytes().to_vec(),
                ResponseHeaders::new(headers),
            ));
        }
        let since = parameters
            .get("since")
            .and_then(Value::as_str)
            .and_then(parse_time);
        let before = parameters.get("before").and_then(Value::as_str);
        let visible = self.visible.lock().unwrap();
        let mut listed: Vec<_> = visible
            .iter()
            .filter_map(|action| {
                let action_type = action["type"].as_str()?;
                if !ACTION_FILTER
                    .split(',')
                    .any(|watched| watched == action_type)
                {
                    return None;
                }
                let occurred = action["date"].as_str().and_then(parse_time)?;
                let id = action["id"].as_str()?;
                if since.is_some_and(|since| occurred <= since)
                    || before.is_some_and(|before| id >= before)
                {
                    return None;
                }
                Some(((occurred, id), action))
            })
            .collect();
        listed.sort_unstable_by(|left, right| right.0.cmp(&left.0));
        let body: Vec<_> = listed
            .iter()
            .take(PAGE_SIZE)
            .map(|(_, action)| *action)
            .collect();
        Ok(response(
            200,
            serde_json::to_vec(&body).unwrap(),
            ResponseHeaders::default(),
        ))
    }
}

fn response(status: u16, body: Vec<u8>, headers: ResponseHeaders) -> ProviderHttpResponse {
    ProviderHttpResponse::new(status, headers, Box::new(Cursor::new(body)))
}

fn fetcher_for(board: Arc<Board>, board_id: &str) -> CardActionFetcher {
    let connection = ConnectionRef::new("trello", CONNECTION);
    let credentials = StaticCredentialProvider::new(HashMap::from([(
        connection.clone(),
        Credentials {
            api_key: SecretString::new("fixture-key"),
            token: SecretString::new("fixture-token"),
        },
    )]));
    let http = ProviderHttpClient::with_transport(board, Duration::from_secs(12)).unwrap();
    let client = Client::with_http_client(ENDPOINT, 0, Arc::new(credentials), http).unwrap();
    CardActionFetcher::new(
        Arc::new(client),
        &connection,
        CardChangedTriggerConfiguration {
            board_id: board_id.into(),
        },
    )
    .unwrap()
}

fn event_json(event: &TriggerEvent<CardChangedEvent>) -> Value {
    json!({"id": event.id, "occurredAt": event.occurred_at.as_wire_str(), "payload": event.payload})
}

fn fixture() -> Value {
    serde_json::from_str(include_str!(
        "../../typescript/test/fixtures/go-card-changed-cases.json"
    ))
    .unwrap()
}

fn hash(text: &str) -> String {
    format!("{:x}", Sha256::digest(text))
}

fn bulk_actions(bulk: &Value) -> Vec<Value> {
    let count = bulk["count"].as_i64().unwrap();
    let first_time = bulk["startUnixMilli"].as_i64().unwrap();
    let spacing = bulk["spacingMilli"].as_i64().unwrap();
    let first_sequence = bulk["firstSequence"].as_i64().unwrap();
    (0..count)
        .map(|index| {
            let milliseconds = first_time + spacing * index;
            json!({
                "id": format!("{:08x}{:016x}", milliseconds / 1000, first_sequence + index),
                "idMemberCreator": MEMBER_ID,
                "type": "createCard",
                "date": format_time(DateTime::from_timestamp_millis(milliseconds).unwrap()),
                "data": {"card": {"id": "6512f0a1c2d3e4f5a6b73001"}}
            })
        })
        .collect()
}

#[test]
fn replays_go_board_requests_cursors_and_events() {
    let fixtures = fixture();
    let board_id = fixtures["boardId"].as_str().unwrap();
    for scenario in fixtures["scenarios"].as_array().unwrap() {
        let board = Arc::new(Board::default());
        let fetcher = fetcher_for(board.clone(), board_id);
        let actions = if let Some(bulk) = scenario.get("bulk") {
            bulk_actions(bulk)
        } else {
            scenario["actions"].as_array().unwrap().clone()
        };
        let mut previous = String::new();
        for (index, step) in scenario["steps"].as_array().unwrap().iter().enumerate() {
            let label = format!("{} step {index}", scenario["name"]);
            let visible = step["visibleCount"].as_u64().unwrap() as usize;
            board
                .visible
                .lock()
                .unwrap()
                .clone_from(&actions[..visible].to_vec());
            let token = (step["operation"] == "fetch")
                .then(|| step["cursor"].as_str().unwrap_or(&previous));
            let page = fetcher
                .fetch(&TriggerContext::new(), token)
                .unwrap_or_else(|error| panic!("{label}: {error:?}"));
            let requests = std::mem::take(&mut *board.recorded.lock().unwrap());
            assert_eq!(json!(requests), step["requests"], "{label}");
            assert_eq!(
                page.more,
                step["hasMorePages"].as_bool().unwrap_or(false),
                "{label}"
            );
            if let Some(digest) = step["nextSha256"].as_str() {
                assert_eq!(hash(&page.token), digest, "{label}");
                assert_eq!(
                    page.events.len() as u64,
                    step["eventCount"].as_u64().unwrap_or(0),
                    "{label}"
                );
                if let Some(digest) = step["eventIdsSha256"].as_str() {
                    let ids: Vec<_> = page.events.iter().map(|event| event.id.as_str()).collect();
                    assert_eq!(hash(&ids.join("\n")), digest, "{label}");
                }
            } else {
                assert_eq!(page.token, step["next"], "{label}");
                let expected = step["events"]
                    .as_array()
                    .map(Vec::as_slice)
                    .unwrap_or_default();
                assert_eq!(
                    page.events.iter().map(event_json).collect::<Vec<_>>(),
                    expected,
                    "{label}"
                );
            }
            previous = page.token;
        }
    }
}

#[test]
fn replays_go_cursor_and_action_decoders() {
    let fixtures = fixture();
    let board_id = fixtures["boardId"].as_str().unwrap();
    for row in fixtures["cursorCases"].as_array().unwrap() {
        let result = Position::decode(row["token"].as_str().unwrap(), board_id);
        if row["valid"] == true {
            assert_eq!(result.unwrap().encode().unwrap(), row["encoded"]);
        } else {
            assert!(matches!(result, Err(FetchError::InvalidCursor)), "{row}");
        }
    }
    for row in fixtures["actionCases"].as_array().unwrap() {
        let result = Action::decode(row["raw"].clone());
        if row["valid"] == true {
            assert_eq!(
                event_json(&result.unwrap().into_event().unwrap()),
                row["event"]
            );
        } else {
            assert!(result.is_err(), "{row}");
        }
    }
}

#[test]
fn distinguishes_cursor_rejection_and_connection_rate_limits() {
    let board = Arc::new(Board::default());
    let fetcher = fetcher_for(board.clone(), "AbCd1234");
    let context = TriggerContext::new();
    let seed = fetcher.fetch(&context, None).unwrap().token;
    for (status, body, retry_after, expected_pause) in [
        (429, "Rate limit", None, 10),
        (429, "Rate limit", Some("17"), 17),
    ] {
        *board.error.lock().unwrap() = Some((status, body, retry_after));
        assert!(matches!(fetcher.fetch(&context, Some(&seed)),
            Err(FetchError::RateLimited(delay)) if delay == Duration::from_secs(expected_pause)));
    }
    *board.error.lock().unwrap() = Some((400, "invalid value for SINCE", None));
    assert!(matches!(
        fetcher.fetch(&context, Some(&seed)),
        Err(FetchError::InvalidCursor)
    ));
    *board.error.lock().unwrap() = Some((404, "not found", None));
    assert!(matches!(
        fetcher.fetch(&context, Some(&seed)),
        Err(FetchError::Failed)
    ));
    *board.error.lock().unwrap() = Some((400, "before fixture-key", None));
    assert!(matches!(
        fetcher.fetch(&context, Some(&seed)),
        Err(FetchError::Failed)
    ));
}
