// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Config, Credentials,
    send_event::{signature, signing_key},
};
use base64::{
    Engine, alphabet,
    engine::{GeneralPurpose, general_purpose::PAD},
};
use dex_connectors_sdk::{
    ValidationError,
    trigger::TriggerError,
    webhooktrigger::{WebhookRequest, WebhookRequestVerifier, WebhookVerificationUnavailableError},
};
use hmac::{Hmac, Mac};
use sha2::{Digest, Sha256};
use subtle::ConstantTimeEq;

/// Build the requestReceived endpoint's verifier. Credentials are resolved for each request.
/// An absent or malformed connection key makes verification temporarily unavailable.
pub fn new_request_verifier(
    mut config: Config,
) -> Result<WebhookRequestVerifier<Credentials>, ValidationError> {
    config.apply_defaults_and_validate()?;
    Ok(Box::new(move |request, credentials, _| {
        let secret = credentials.signing_secret.reveal();
        if secret.is_empty() {
            return Err(Box::new(WebhookVerificationUnavailableError::default()));
        }
        match config.verification.as_str() {
            "standardWebhooks" => {
                verify_standard(request, secret, config.timestamp_tolerance_seconds)
            }
            "sharedToken" => {
                let token = request.header(&config.token_header).unwrap_or_default();
                if bool::from(Sha256::digest(token).ct_eq(&Sha256::digest(secret))) {
                    Ok(())
                } else {
                    Err("Webhook token does not match".into())
                }
            }
            _ => {
                let encoded = request
                    .header(&config.signature_header)
                    .and_then(|value| value.trim().strip_prefix(&config.signature_prefix))
                    .ok_or("Missing webhook signature or prefix")?;
                let signature = if config.signature_encoding == "base64" {
                    decode_base64(encoded)
                } else {
                    let mut bytes = Vec::new();
                    for pair in encoded.as_bytes().chunks(2) {
                        if pair.len() != 2 || !pair.iter().all(u8::is_ascii_hexdigit) {
                            return Err("Invalid webhook signature encoding".into());
                        }
                        bytes.push(u8::from_str_radix(std::str::from_utf8(pair)?, 16)?);
                    }
                    Some(bytes)
                }
                .ok_or("Invalid webhook signature encoding")?;
                let mut mac = Hmac::<Sha256>::new_from_slice(secret.as_bytes())?;
                mac.update(&request.body);
                mac.verify_slice(&signature)
                    .map_err(|_| "Webhook signature does not match".into())
            }
        }
    }))
}

fn decode_base64(encoded: &str) -> Option<Vec<u8>> {
    GeneralPurpose::new(
        &alphabet::STANDARD,
        PAD.with_decode_allow_trailing_bits(true),
    )
    .decode(encoded.replace(['\r', '\n'], ""))
    .ok()
}

fn verify_standard(
    request: &WebhookRequest,
    secret: &str,
    tolerance: u64,
) -> Result<(), TriggerError> {
    let key = signing_key(secret).map_err(|_| WebhookVerificationUnavailableError::default())?;
    let id = request
        .header("webhook-id")
        .filter(|id| !id.is_empty())
        .ok_or("Missing webhook ID")?;
    let timestamp = request
        .header("webhook-timestamp")
        .ok_or("Missing webhook timestamp")?;
    let seconds: i64 = timestamp.parse().map_err(|_| "Invalid webhook timestamp")?;
    let offset =
        (request.received_at.unix_nanoseconds() - i128::from(seconds) * 1_000_000_000).abs();
    if offset > i128::from(tolerance) * 1_000_000_000 {
        return Err("Webhook timestamp outside tolerance".into());
    }
    let expected = signature(&key, id, timestamp, &request.body);
    if request
        .header("webhook-signature")
        .unwrap_or_default()
        .split_whitespace()
        .filter_map(|entry| entry.strip_prefix("v1,").and_then(decode_base64))
        .any(|candidate| bool::from(expected.as_slice().ct_eq(&candidate)))
    {
        Ok(())
    } else {
        Err("No matching webhook signature".into())
    }
}
