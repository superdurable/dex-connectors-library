// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, fields::Fields, reply};
use dex_connectors_sdk::{
    FailureKind, SecretString,
    providerhttp::{ProviderHttpRequest, is_header_safe_credential},
};
use sha2::{Digest, Sha256};
use std::{
    collections::HashMap,
    sync::{Arc, Mutex},
    time::{Duration, Instant},
};

type TokenSlot = Mutex<Option<(SecretString, Instant)>>;

#[derive(Eq, Hash, PartialEq)]
struct TokenCacheKey {
    corp_id: String,
    secret_fingerprint: [u8; 32],
}

#[derive(Default)]
pub(super) struct AccessTokens {
    slots: Mutex<HashMap<TokenCacheKey, Arc<TokenSlot>>>,
}

pub(super) enum TokenError {
    Retry(FailureKind),
    Rejected(FailureKind),
}

pub(super) struct AccessToken {
    slot: Arc<TokenSlot>,
    pub value: SecretString,
}

impl AccessToken {
    pub fn invalidate(&self) {
        let mut entry = self.slot.lock().unwrap();
        if entry
            .as_ref()
            .is_some_and(|(value, _)| *value == self.value)
        {
            *entry = None;
        }
    }
}

impl Client {
    pub(super) fn access_token(
        &self,
        corp_id: &str,
        secret: &SecretString,
    ) -> Result<AccessToken, TokenError> {
        let key = TokenCacheKey {
            corp_id: corp_id.to_owned(),
            secret_fingerprint: Sha256::digest(secret.reveal().as_bytes()).into(),
        };
        let slot = self
            .access_tokens
            .slots
            .lock()
            .unwrap()
            .entry(key)
            .or_default()
            .clone();
        let mut entry = slot.lock().unwrap();
        let value = match entry.as_ref() {
            Some((value, expires)) if Instant::now() < *expires => value.clone(),
            _ => {
                let query = form_urlencoded::Serializer::new(String::new())
                    .append_pair("corpid", corp_id)
                    .append_pair("corpsecret", secret.reveal())
                    .finish();
                let request = ProviderHttpRequest::new(
                    "GET",
                    format!("{}/cgi-bin/gettoken?{query}", self.endpoint),
                )
                .header("Accept", "application/json");
                let response = self
                    .http
                    .send_traced(&request)
                    .map_err(|_| TokenError::Retry(FailureKind::Transport))?;
                match response.status() {
                    200 => {}
                    429 => return Err(TokenError::Retry(FailureKind::RateLimit)),
                    status if reply::definite_refusal(status) => {
                        return Err(TokenError::Rejected(FailureKind::ProviderRejection));
                    }
                    _ => return Err(TokenError::Retry(FailureKind::Availability)),
                }
                let body = reply::Reply::read(response, self.max_response_bytes)
                    .body
                    .map_err(TokenError::Retry)?;
                let (value, lifetime) = decode(&body)?;
                let expiry = Instant::now()
                    .checked_add(lifetime)
                    .ok_or(TokenError::Retry(FailureKind::Protocol))?;
                *entry = Some((value.clone(), expiry));
                value
            }
        };
        drop(entry);
        Ok(AccessToken { slot, value })
    }
}

fn decode(body: &[u8]) -> Result<(SecretString, Duration), TokenError> {
    let protocol = || TokenError::Retry(FailureKind::Protocol);
    let code = reply::errcode(body).ok_or_else(protocol)?;
    let fields: Fields =
        serde_json::from_str(&String::from_utf8_lossy(body)).map_err(|_| protocol())?;
    let mut token = String::new();
    let mut seconds = 0_i64;
    for (key, value) in fields.0 {
        if value.get() == "null" {
            continue;
        }
        if key.eq_ignore_ascii_case("access_token") {
            token = serde_json::from_str(value.get()).map_err(|_| protocol())?;
        } else if key.eq_ignore_ascii_case("expires_in") {
            seconds = serde_json::from_str(value.get()).map_err(|_| protocol())?;
        }
    }
    if matches!(code, -1 | 45009 | 45033) {
        return Err(TokenError::Retry(reply::provider_failure(code)));
    }
    if code != 0 {
        return Err(TokenError::Rejected(reply::provider_failure(code)));
    }
    if !is_header_safe_credential(&token) || token.len() > 512 || seconds <= 0 {
        return Err(protocol());
    }
    let lifetime = Duration::from_secs(seconds as u64);
    let usable = if seconds > 600 {
        lifetime - Duration::from_secs(300)
    } else {
        lifetime / 2
    };
    Ok((SecretString::new(token), usable))
}

#[cfg(test)]
mod tests {
    use super::*;
    use dex_connectors_sdk::{StaticCredentialProvider, providerhttp::*};
    use std::{
        io::Cursor,
        sync::{
            Barrier,
            atomic::{AtomicUsize, Ordering},
        },
    };

    struct TokenService(AtomicUsize);
    impl ProviderHttpTransport for TokenService {
        fn send(
            &self,
            _: &ProviderHttpRequest,
            _: Duration,
        ) -> Result<ProviderHttpResponse, ProviderHttpError> {
            let sequence = self.0.fetch_add(1, Ordering::SeqCst);
            let body = format!(
                r#"{{"errcode":0,"access_token":"synthetic-{sequence}","expires_in":7200}}"#
            );
            Ok(ProviderHttpResponse::new(
                200,
                ResponseHeaders::new(vec![]),
                Box::new(Cursor::new(body)),
            ))
        }
    }

    #[test]
    fn concurrent_exchanges_rotation_and_stale_invalidation() {
        let provider = Arc::new(TokenService(AtomicUsize::new(0)));
        let client = Client::with_http_client(
            "https://qyapi.weixin.qq.com",
            256,
            Arc::new(StaticCredentialProvider::new(HashMap::new())),
            ProviderHttpClient::with_transport(provider.clone(), Duration::from_secs(5)).unwrap(),
        )
        .unwrap();
        let start = Barrier::new(8);
        let secret = SecretString::new("test-secret");
        std::thread::scope(|scope| {
            for _ in 0..8 {
                scope.spawn(|| {
                    start.wait();
                    assert_eq!(
                        client
                            .access_token("corp", &secret)
                            .ok()
                            .unwrap()
                            .value
                            .reveal(),
                        "synthetic-0"
                    );
                });
            }
        });
        let original = client.access_token("corp", &secret).ok().unwrap();
        original.invalidate();
        let renewed = client.access_token("corp", &secret).ok().unwrap();
        original.invalidate();
        assert_eq!(
            client.access_token("corp", &secret).ok().unwrap().value,
            renewed.value
        );
        assert_ne!(
            client
                .access_token("corp", &SecretString::new("rotated"))
                .ok()
                .unwrap()
                .value,
            renewed.value
        );
        assert_ne!(
            client.access_token("corp2", &secret).ok().unwrap().value,
            renewed.value
        );
        assert_eq!(provider.0.load(Ordering::SeqCst), 4);
    }

    #[test]
    fn token_lifetime_reserves_refresh_time_and_validates_protocol() {
        for (seconds, millis) in [(7200, 6_900_000), (600, 300_000), (1, 500)] {
            let body =
                format!(r#"{{"errcode":0,"access_token":"example","expires_in":{seconds}}}"#);
            assert_eq!(
                decode(body.as_bytes()).ok().unwrap().1,
                Duration::from_millis(millis)
            );
        }
        assert!(matches!(
            decode(br#"{"errcode":0,"access_token":"bad\nvalue","expires_in":1}"#),
            Err(TokenError::Retry(FailureKind::Protocol))
        ));
        assert!(matches!(
            decode(br#"{"errcode":40001}"#),
            Err(TokenError::Rejected(FailureKind::Authentication))
        ));
    }
}
