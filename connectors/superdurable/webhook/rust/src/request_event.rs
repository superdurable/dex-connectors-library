// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, Config, Credentials, config::validate_pointer, new_request_verifier};
use dex_connectors_sdk::{
    ConnectionRef, Rfc3339NanoTimestamp, ValidationError,
    trigger::{TriggerError, TriggerEvent, TriggerFilter},
    webhooktrigger::{WebhookEndpoint, WebhookEndpointConfig, WebhookEventDecoder, WebhookRequest},
};
use serde::{Deserialize, Serialize};
use serde_json::value::RawValue;
use sha2::{Digest, Sha256};
use std::{collections::BTreeMap, sync::Arc};

/// One authenticated webhook delivery. The content type determines which body field is present.
#[derive(Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct WebhookRequestEvent {
    /// Lowercase media type without parameters.
    pub content_type: String,
    /// Configured request headers joined in arrival order, with canonical HTTP names.
    #[serde(default, skip_serializing_if = "BTreeMap::is_empty")]
    pub headers: BTreeMap<String, String>,
    /// Verified JSON value with its original number and string encodings.
    #[serde(
        default,
        deserialize_with = "crate::deserialize_present_json",
        skip_serializing_if = "Option::is_none"
    )]
    pub json_body: Option<Box<RawValue>>,
    /// URL-decoded form fields, preserving repeated values in arrival order.
    #[serde(default, skip_serializing_if = "BTreeMap::is_empty")]
    pub form_body: BTreeMap<String, Vec<String>>,
    /// UTC receipt time recorded by the endpoint.
    pub received_at: Rfc3339NanoTimestamp,
}

impl WebhookRequestEvent {
    fn scalar(&self, pointer: &str) -> Option<String> {
        let mut tokens = pointer
            .strip_prefix('/')?
            .split('/')
            .map(|s| s.replace("~1", "/").replace("~0", "~"));
        if let Some(body) = &self.json_body {
            let mut value = body.as_ref();
            for token in tokens {
                value = match value.get().as_bytes().first()? {
                    b'{' => serde_json::from_str::<BTreeMap<String, &RawValue>>(value.get())
                        .ok()?
                        .remove(&token)?,
                    b'[' => *serde_json::from_str::<Vec<&RawValue>>(value.get())
                        .ok()?
                        .get(array_index(&token)?)?,
                    _ => return None,
                };
            }
            let raw = value.get();
            match raw.as_bytes().first()? {
                b'"' => serde_json::from_str(raw).ok(),
                b'-' | b'0'..=b'9' | b't' | b'f' => Some(raw.into()),
                _ => None,
            }
        } else {
            let name = tokens.next()?;
            let index = array_index(&tokens.next()?)?;
            if tokens.next().is_some() {
                return None;
            }
            self.form_body.get(&name)?.get(index).cloned()
        }
    }
}

fn array_index(text: &str) -> Option<usize> {
    if text.is_empty()
        || (text.len() > 1 && text.starts_with('0'))
        || !text.bytes().all(|b| b.is_ascii_digit())
    {
        return None;
    }
    text.parse().ok()
}

/// Event selection for a requestReceived binding. Empty settings accept every verified event.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase", deny_unknown_fields)]
pub struct RequestReceivedTriggerConfiguration {
    /// RFC 6901 pointer to a string, number, or boolean in the body.
    pub match_pointer: String,
    /// Scalar values accepted at the pointer.
    pub match_values: Vec<String>,
}

impl RequestReceivedTriggerConfiguration {
    /// Build a deterministic source filter. A pointer must be paired with at least one value.
    pub fn into_filter(
        self,
    ) -> Result<Option<TriggerFilter<WebhookRequestEvent>>, ValidationError> {
        if self.match_pointer.is_empty() && self.match_values.is_empty() {
            return Ok(None);
        }
        validate_pointer(&self.match_pointer)?;
        if self.match_values.is_empty() {
            return Err(ValidationError::new(
                "Webhook match values are required with a pointer",
            ));
        }
        Ok(Some(Box::new(move |event| {
            event
                .payload
                .scalar(&self.match_pointer)
                .is_some_and(|s| self.match_values.contains(&s))
        })))
    }
}

/// Build a decoder for verified JSON or URL-encoded forms. Invalid bodies and IDs fail the request.
pub fn new_request_decoder(
    mut config: Config,
) -> Result<WebhookEventDecoder<WebhookRequestEvent>, ValidationError> {
    config.apply_defaults_and_validate()?;
    Ok(Box::new(move |request| {
        decode_event(&config, request).map(Some)
    }))
}

fn decode_event(
    config: &Config,
    request: &WebhookRequest,
) -> Result<TriggerEvent<WebhookRequestEvent>, TriggerError> {
    let media: mime::Mime = request
        .header("content-type")
        .ok_or("Missing webhook content type")?
        .parse()?;
    let mut payload = WebhookRequestEvent {
        content_type: media.essence_str().into(),
        headers: BTreeMap::new(),
        json_body: None,
        form_body: BTreeMap::new(),
        received_at: request.received_at.to_utc(),
    };
    match media.essence_str() {
        "application/json" => payload.json_body = Some(serde_json::from_slice(&request.body)?),
        "application/x-www-form-urlencoded" => {
            for (i, b) in request.body.iter().enumerate() {
                if *b == b';'
                    || (*b == b'%'
                        && !request
                            .body
                            .get(i + 1..i + 3)
                            .is_some_and(|digits| digits.iter().all(u8::is_ascii_hexdigit)))
                {
                    return Err("Invalid webhook form encoding".into());
                }
            }
            for (name, value) in form_urlencoded::parse(&request.body) {
                payload
                    .form_body
                    .entry(name.into_owned())
                    .or_default()
                    .push(value.into_owned());
            }
        }
        _ => return Err("Unsupported webhook content type".into()),
    }
    for name in &config.forwarded_headers {
        let values = request.header_values(name);
        if !values.is_empty() {
            let mut canonical = name.to_ascii_lowercase().into_bytes();
            let mut upper = true;
            for ch in &mut canonical {
                if upper {
                    ch.make_ascii_uppercase();
                }
                upper = *ch == b'-';
            }
            payload
                .headers
                .insert(String::from_utf8(canonical)?, values.join(", "));
        }
    }
    let id = if config.verification == "standardWebhooks" {
        request.header("webhook-id").unwrap_or_default().to_owned()
    } else if let Some(value) = request
        .header(&config.event_id_header)
        .filter(|s| !config.event_id_header.is_empty() && !s.is_empty())
    {
        value.into()
    } else if !config.event_id_pointer.is_empty() {
        payload
            .scalar(&config.event_id_pointer)
            .ok_or("Invalid webhook event ID pointer target")?
    } else {
        format!("{:x}", Sha256::digest(&request.body))
    };
    if id.is_empty() || id.len() > 256 || !id.bytes().all(|b| b.is_ascii_graphic()) {
        return Err("Invalid webhook event ID".into());
    }
    Ok(TriggerEvent {
        id,
        occurred_at: payload.received_at.clone(),
        payload,
    })
}

impl Client {
    /// Construct a shared endpoint for one webhook connection. Register all binding sources on this endpoint.
    pub fn request_received_endpoint(
        &self,
        name: &str,
    ) -> Result<WebhookEndpoint<Credentials, WebhookRequestEvent>, ValidationError> {
        let mut config = WebhookEndpointConfig::new(
            "webhook",
            "requestReceived",
            ConnectionRef::new("webhook", name),
            self.credentials.clone(),
            new_request_verifier(self.config.clone())?,
            new_request_decoder(self.config.clone())?,
            self.config.max_body_bytes,
        );
        let clock = Arc::clone(&self.clock);
        config.clock = Some(Box::new(move || {
            Rfc3339NanoTimestamp::from_system_time_utc(clock())
        }));
        WebhookEndpoint::new(config)
    }
}
