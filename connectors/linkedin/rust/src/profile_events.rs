// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, ProfileClaims, profile};
use dex_connectors_sdk::{
    ConnectionRef, Rfc3339NanoTimestamp,
    go_json::{to_go_json_string, to_go_json_vec},
    pollingtrigger::new_trigger_credential_call,
    providerhttp,
    trigger::{TriggerEvent, TriggerRef},
};
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::{
    sync::Arc,
    time::{Duration, SystemTime},
};

/// Binding configuration for observing the connected member's own profile.
#[derive(Default, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ProfileChangedTriggerConfiguration {}
/// One change of the member's bounded claims since the last committed poll.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ProfileChangedEvent {
    /// Connected member identifier.
    pub subject: String,
    /// Last committed claims.
    pub previous: ProfileClaims,
    /// Newly observed claims.
    pub current: ProfileClaims,
    /// Changed claim names in stable connector order.
    pub changed_fields: Vec<String>,
}
#[derive(Debug)]
pub(super) enum FetchError {
    InvalidCursor,
    RateLimited(Duration),
    Failed(String),
}
pub(super) struct ProfileFetcher {
    pub client: Arc<Client>,
    pub connection: ConnectionRef,
}
pub(super) struct ProfilePage {
    pub token: String,
    pub events: Vec<TriggerEvent<ProfileChangedEvent>>,
}
#[derive(Default, Serialize, Deserialize)]
#[serde(default)]
struct Position {
    version: i64,
    subject: String,
    hash: String,
    #[serde(skip_serializing_if = "is_zero")]
    sequence: i64,
    profile: ProfileClaims,
}
fn is_zero(n: &i64) -> bool {
    *n == 0
}
impl Position {
    fn parse(token: &str) -> Result<Self, FetchError> {
        let mut value: serde_json::Value =
            serde_json::from_str(token).map_err(|_| FetchError::InvalidCursor)?;
        fn canonical_keys(value: &mut serde_json::Value, keys: &[&str]) {
            if let Some(map) = value.as_object_mut() {
                let raw = std::mem::take(map);
                for (k, v) in raw {
                    if let Some(name) = keys
                        .iter()
                        .find(|n| profile::fold(&k) == n.to_ascii_lowercase())
                        && !v.is_null()
                    {
                        map.insert((*name).into(), v);
                    }
                }
            }
        }
        canonical_keys(
            &mut value,
            &["version", "subject", "hash", "sequence", "profile"],
        );
        if let Some(p) = value.get_mut("profile") {
            canonical_keys(
                p,
                &[
                    "subject",
                    "name",
                    "givenName",
                    "familyName",
                    "email",
                    "emailVerified",
                    "pictureUrl",
                    "locale",
                ],
            );
        }
        let position: Self =
            serde_json::from_value(value).map_err(|_| FetchError::InvalidCursor)?;
        if position.version != 1
            || position.subject.is_empty()
            || position.subject != position.profile.subject
            || position.hash.is_empty()
        {
            return Err(FetchError::InvalidCursor);
        }
        Ok(position)
    }
}

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
struct Tracked<'a> {
    name: &'a str,
    given_name: &'a str,
    family_name: &'a str,
    email: &'a str,
    email_verified: bool,
    picture: &'a str,
    locale: &'a str,
}
impl<'a> From<&'a ProfileClaims> for Tracked<'a> {
    fn from(p: &'a ProfileClaims) -> Self {
        let address = p.picture_url.split('#').next().unwrap_or("");
        let picture = match address.split_once('?') {
            Some((path, q)) if !q.is_empty() => path,
            _ => address,
        };
        Self {
            name: &p.name,
            given_name: &p.given_name,
            family_name: &p.family_name,
            email: &p.email,
            email_verified: p.email_verified,
            picture,
            locale: &p.locale,
        }
    }
}
fn digest(data: &[u8]) -> String {
    format!("{:x}", Sha256::digest(data))[..32].to_owned()
}
impl std::fmt::Display for FetchError {
    fn fmt(&self, formatter: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            Self::InvalidCursor => formatter.write_str("cursorInvalid"),
            Self::RateLimited(after) => write!(
                formatter,
                "LinkedIn rate limit reached (retry after {after:?})"
            ),
            Self::Failed(message) => formatter.write_str(message),
        }
    }
}
impl ProfileFetcher {
    pub fn fetch(
        &self,
        token: Option<&str>,
        now: impl Fn() -> SystemTime,
    ) -> Result<ProfilePage, FetchError> {
        let previous = token.map(Position::parse).transpose()?;
        let call = new_trigger_credential_call(
            &self.connection,
            &TriggerRef::new("linkedin", "profileChanged"),
        )
        .map_err(|_| FetchError::Failed("invalid LinkedIn Trigger reference".into()))?;
        let response = self.client.read_user_info(&call).map_err(|error| {
            FetchError::Failed(
                match error {
                    crate::query::RequestFailure::Credentials => {
                        "LinkedIn authorization is unavailable or revoked"
                    }
                    crate::query::RequestFailure::Unavailable => {
                        "LinkedIn UserInfo request could not reach LinkedIn"
                    }
                }
                .into(),
            )
        })?;
        if response.body.is_none() {
            return Err(FetchError::Failed(
                "LinkedIn UserInfo response exceeds the configured size limit".into(),
            ));
        }
        if response.status == 429 {
            return Err(FetchError::RateLimited(Duration::from_secs_f64(
                providerhttp::parse_retry_after(&response.retry_after, now()),
            )));
        }
        if !(200..300).contains(&response.status) {
            let message = match response.status {
                401 => {
                    "LinkedIn authorization is invalid or revoked; reconnect the connection".into()
                }
                403 => "LinkedIn authorization is forbidden or lacks the openid or profile scope"
                    .into(),
                status => format!("LinkedIn UserInfo request returned HTTP {status}"),
            };
            return Err(FetchError::Failed(message));
        }
        let current = response.claims().map_err(|error| {
            FetchError::Failed(
                match error {
                    profile::InvalidProfile::Malformed => {
                        "LinkedIn returned an invalid UserInfo response"
                    }
                    profile::InvalidProfile::MissingSubject => {
                        "LinkedIn returned a UserInfo response without a valid sub claim"
                    }
                }
                .into(),
            )
        })?;
        observe(previous, current, now())
    }
}
fn observe(
    previous: Option<Position>,
    current: ProfileClaims,
    time: SystemTime,
) -> Result<ProfilePage, FetchError> {
    let after = Tracked::from(&current);
    let hash =
        digest(&to_go_json_vec(&after).map_err(|error| FetchError::Failed(error.to_string()))?);
    let mut events = Vec::new();
    let mut sequence = 0;
    if let Some(previous) = previous {
        if current.subject != previous.subject {
            return Err(FetchError::InvalidCursor);
        }
        sequence = previous.sequence;
        if hash != previous.hash {
            let before = Tracked::from(&previous.profile);
            let changed_fields = [
                ("name", before.name != after.name),
                ("givenName", before.given_name != after.given_name),
                ("familyName", before.family_name != after.family_name),
                ("email", before.email != after.email),
                (
                    "emailVerified",
                    before.email_verified != after.email_verified,
                ),
                ("pictureUrl", before.picture != after.picture),
                ("locale", before.locale != after.locale),
            ]
            .into_iter()
            .filter(|(_, changed)| *changed)
            .map(|(field, _)| field.to_owned())
            .collect();
            let identity = format!(
                "{}\0{}\0{}\0{}",
                current.subject, previous.hash, hash, sequence
            );
            events.push(TriggerEvent {
                id: format!("linkedin-profile-{}", digest(identity.as_bytes())),
                occurred_at: Rfc3339NanoTimestamp::from_system_time_utc(time),
                payload: ProfileChangedEvent {
                    subject: current.subject.clone(),
                    previous: previous.profile,
                    current: current.clone(),
                    changed_fields,
                },
            });
            sequence = sequence.wrapping_add(1);
        }
    }
    let token = to_go_json_string(&Position {
        version: 1,
        subject: current.subject.clone(),
        hash,
        sequence,
        profile: current,
    })
    .map_err(|error| FetchError::Failed(error.to_string()))?;
    Ok(ProfilePage { token, events })
}

#[cfg(test)]
mod tests {
    use super::*;
    use base64::{Engine, engine::general_purpose::STANDARD};
    use serde_json::Value;
    fn fixture() -> Value {
        serde_json::from_str(include_str!("../tests/support/profile-go.json")).unwrap()
    }
    #[test]
    fn raw_claims_match_go_json_and_hash() {
        for row in fixture()["claims"].as_array().unwrap() {
            let bytes = STANDARD.decode(row["body"].as_str().unwrap()).unwrap();
            let actual = profile::decode(&bytes);
            match row["outcome"].as_str().unwrap() {
                "invalid" => assert_eq!(actual, Err(profile::InvalidProfile::Malformed)),
                "noSubject" => assert_eq!(actual, Err(profile::InvalidProfile::MissingSubject)),
                "profile" => {
                    let profile = actual.unwrap();
                    assert_eq!(
                        to_go_json_string(&profile).unwrap(),
                        row["profile"].as_str().unwrap(),
                        "{row}"
                    );
                    assert_eq!(
                        digest(&to_go_json_vec(&Tracked::from(&profile)).unwrap()),
                        row["hash"].as_str().unwrap()
                    );
                }
                _ => panic!("unexpected outcome"),
            }
        }
    }

    struct RecordedPoll {
        step: Value,
        requests: std::sync::atomic::AtomicUsize,
    }
    impl providerhttp::ProviderHttpTransport for RecordedPoll {
        fn send(
            &self,
            request: &providerhttp::ProviderHttpRequest,
            _: Duration,
        ) -> Result<providerhttp::ProviderHttpResponse, providerhttp::ProviderHttpError> {
            self.requests
                .fetch_add(1, std::sync::atomic::Ordering::SeqCst);
            assert_eq!(request.method, "GET");
            assert_eq!(request.url, "https://api.linkedin.com/v2/userinfo");
            let headers = self.step["retryAfter"]
                .as_str()
                .map(|value| ("Retry-After".into(), value.to_string()))
                .into_iter()
                .collect();
            let body = STANDARD
                .decode(self.step["body"].as_str().unwrap())
                .unwrap();
            Ok(providerhttp::ProviderHttpResponse::new(
                self.step["status"].as_u64().unwrap_or(200) as u16,
                providerhttp::ResponseHeaders::new(headers),
                Box::new(std::io::Cursor::new(body)),
            ))
        }
    }
    #[test]
    fn polls_match_go_cursors_events_and_failures() {
        use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
        let fixture = fixture();
        let observed =
            Rfc3339NanoTimestamp::from_wire(fixture["observedAt"].as_str().unwrap()).unwrap();
        let now = SystemTime::UNIX_EPOCH
            + Duration::from_nanos(observed.unix_nanoseconds().try_into().unwrap());
        let mut saved = None;
        for step in fixture["steps"].as_array().unwrap() {
            let transport = Arc::new(RecordedPoll {
                step: step.clone(),
                requests: Default::default(),
            });
            let connection = ConnectionRef::new("linkedin", "linkedin-profile-watcher");
            let credential = crate::Credentials {
                client_id: String::new(),
                client_secret: SecretString::new(""),
                access_token: SecretString::new("fixture-private-token"),
                refresh_token: SecretString::new(""),
            };
            let client = Client::with_http_client(
                crate::Config::default(),
                Arc::new(StaticCredentialProvider::new(
                    [(connection.clone(), credential)].into(),
                )),
                providerhttp::ProviderHttpClient::with_transport(
                    transport.clone(),
                    Duration::from_secs(15),
                )
                .unwrap(),
            )
            .unwrap();
            let cursor = if step["seed"] == true {
                None
            } else {
                step["cursor"].as_str().or(saved.as_deref())
            };
            let result = ProfileFetcher {
                client: Arc::new(client),
                connection,
            }
            .fetch(cursor, || now);
            let cursor_valid = cursor.is_none_or(|token| Position::parse(token).is_ok());
            assert_eq!(
                transport.requests.load(std::sync::atomic::Ordering::SeqCst),
                usize::from(cursor_valid),
                "{}",
                step["name"]
            );
            match result {
                Ok(page) => {
                    assert!(step["error"].is_null(), "{}", step["name"]);
                    assert_eq!(page.token, step["next"], "{}", step["name"]);
                    let events = step["changes"].as_array().cloned().unwrap_or_default();
                    assert_eq!(events.len(), page.events.len());
                    for (event, expected) in page.events.iter().zip(events) {
                        assert_eq!(event.id, expected["id"]);
                        assert_eq!(event.occurred_at.as_wire_str(), expected["occurredAt"]);
                        assert_eq!(
                            to_go_json_string(&event.payload).unwrap(),
                            expected["payload"]
                        );
                    }
                    saved = Some(page.token);
                }
                Err(FetchError::RateLimited(after)) => {
                    let delay = after.as_secs();
                    let expected = if delay >= 60 {
                        format!("rateLimited:{}m{}s", delay / 60, delay % 60)
                    } else {
                        format!("rateLimited:{delay}s")
                    };
                    assert_eq!(expected, step["error"]);
                }
                Err(error) => assert_eq!(error.to_string(), step["error"], "{}", step["name"]),
            }
        }
    }
}
