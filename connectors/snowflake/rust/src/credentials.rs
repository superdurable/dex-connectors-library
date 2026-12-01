// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use base64::{
    Engine,
    engine::general_purpose::{STANDARD, URL_SAFE_NO_PAD},
};
use dex_connectors_sdk::{SecretString, ValidationError, providerhttp};
use ring::{digest, rand, rsa, signature};
use serde_json::{Map, Value, json};
use std::time::{SystemTime, UNIX_EPOCH};

/// Snowflake credential material resolved when each attempt runs.
#[derive(Clone)]
pub struct Credentials {
    user: Option<String>,
    secret: SecretString,
}

impl Credentials {
    /// Use a Snowflake programmatic access token.
    pub fn programmatic_access_token(token: SecretString) -> Self {
        Self {
            user: None,
            secret: token,
        }
    }

    /// Use a login name and an unencrypted PEM RSA key in PKCS #1 or PKCS #8 form.
    pub fn key_pair(user: String, private_key: SecretString) -> Self {
        Self {
            user: Some(user),
            secret: private_key,
        }
    }

    pub(crate) fn decode(fields: &Map<String, Value>) -> Result<Self, ValidationError> {
        let invalid = || ValidationError::new("invalid Snowflake credential fields");
        for (field, value) in fields {
            if !matches!(
                field.as_str(),
                "user" | "private_key" | "programmatic_access_token" | "auth_method"
            ) || !(value.is_string() || value.is_null())
            {
                return Err(invalid());
            }
        }
        let get = |key: &str| -> &str { fields.get(key).and_then(Value::as_str).unwrap_or("") };
        match get("auth_method") {
            "" | "key-pair" if !get("user").is_empty() && !get("private_key").is_empty() => Ok(
                Self::key_pair(get("user").into(), SecretString::new(get("private_key"))),
            ),
            "programmatic-access-token" if !get("programmatic_access_token").is_empty() => {
                Ok(Self::programmatic_access_token(SecretString::new(get(
                    "programmatic_access_token",
                ))))
            }
            _ => Err(invalid()),
        }
    }

    pub(crate) fn authorization(
        &self,
        account: &str,
        now: SystemTime,
    ) -> Result<(SecretString, &'static str), ValidationError> {
        if let Some(user) = &self.user {
            return Ok((sign(account, user, &self.secret, now)?, "KEYPAIR_JWT"));
        }
        if !providerhttp::is_header_safe_credential(self.secret.reveal()) {
            return Err(ValidationError::new("invalid Snowflake access token"));
        }
        Ok((self.secret.clone(), "PROGRAMMATIC_ACCESS_TOKEN"))
    }
}

pub(crate) fn valid_identifier(text: &str) -> bool {
    !text.is_empty()
        && text == text.trim()
        && text.len() <= 255
        && !text
            .chars()
            .any(|character| character == '"' || character.is_control())
}

fn sign(
    account: &str,
    user: &str,
    secret: &SecretString,
    now: SystemTime,
) -> Result<SecretString, ValidationError> {
    let invalid = || ValidationError::new("Snowflake key-pair authorization failed");
    if !valid_identifier(user) {
        return Err(invalid());
    }
    let pem = pem::parse(secret.reveal().trim()).map_err(|_| invalid())?;
    let key = match pem.tag() {
        "PRIVATE KEY" => rsa::KeyPair::from_pkcs8(pem.contents()),
        "RSA PRIVATE KEY" => rsa::KeyPair::from_der(pem.contents()),
        _ => return Err(invalid()),
    }
    .map_err(|_| invalid())?;
    let fingerprint = STANDARD.encode(
        digest::digest(&digest::SHA256, &subject_public_key(key.public().as_ref())).as_ref(),
    );
    let subject = format!("{account}.{}", user.to_uppercase());
    let issued_at = now
        .duration_since(UNIX_EPOCH)
        .map_err(|_| invalid())?
        .as_secs();
    let claims = json!({"iss":format!("{subject}.SHA256:{fingerprint}"),"sub":subject,"iat":issued_at,"exp":issued_at+3540});
    let header = URL_SAFE_NO_PAD.encode(br#"{"alg":"RS256","typ":"JWT"}"#);
    let message = format!("{header}.{}", URL_SAFE_NO_PAD.encode(claims.to_string()));
    let mut signature = vec![0; key.public().modulus_len()];
    key.sign(
        &signature::RSA_PKCS1_SHA256,
        &rand::SystemRandom::new(),
        message.as_bytes(),
        &mut signature,
    )
    .map_err(|_| invalid())?;
    Ok(SecretString::new(format!(
        "{message}.{}",
        URL_SAFE_NO_PAD.encode(signature)
    )))
}

fn subject_public_key(pkcs1: &[u8]) -> Vec<u8> {
    // DER rsaEncryption AlgorithmIdentifier with NULL parameters.
    let mut sequence = vec![
        0x30, 0x0d, 0x06, 0x09, 0x2a, 0x86, 0x48, 0x86, 0xf7, 0x0d, 0x01, 0x01, 0x01, 0x05, 0x00,
    ];
    let mut bits = Vec::with_capacity(pkcs1.len() + 1);
    bits.push(0);
    bits.extend_from_slice(pkcs1);
    append_der(&mut sequence, 0x03, &bits);
    let mut result = Vec::new();
    append_der(&mut result, 0x30, &sequence);
    result
}

fn append_der(output: &mut Vec<u8>, tag: u8, bytes: &[u8]) {
    output.push(tag);
    if bytes.len() < 128 {
        output.push(bytes.len() as u8);
    } else {
        let length = bytes.len().to_be_bytes();
        let first = length
            .iter()
            .position(|byte| *byte != 0)
            .expect("nonzero DER length");
        output.push(0x80 | (length.len() - first) as u8);
        output.extend_from_slice(&length[first..]);
    }
    output.extend_from_slice(bytes);
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::Duration;

    #[test]
    fn jwt_has_the_snowflake_fingerprint_and_valid_signature() {
        let material = include_str!("../tests/support/inert_test_rsa_pkcs8.pem");
        let key = rsa::KeyPair::from_pkcs8(pem::parse(material).unwrap().contents()).unwrap();
        let token = sign(
            "MYORG-ANALYTICS",
            "dex_service",
            &SecretString::new(material),
            UNIX_EPOCH + Duration::from_secs(1_767_225_600),
        )
        .unwrap();
        let (message, signed) = token.reveal().rsplit_once('.').unwrap();
        signature::UnparsedPublicKey::new(
            &signature::RSA_PKCS1_2048_8192_SHA256,
            key.public().as_ref(),
        )
        .verify(message.as_bytes(), &URL_SAFE_NO_PAD.decode(signed).unwrap())
        .unwrap();
        let (_, payload) = message.split_once('.').unwrap();
        let claims: Value =
            serde_json::from_slice(&URL_SAFE_NO_PAD.decode(payload).unwrap()).unwrap();
        assert_eq!(
            claims,
            json!({
                "iss":"MYORG-ANALYTICS.DEX_SERVICE.SHA256:MTlv+wS7x6v55ykGReowyCYbXwXz1doIu+fPQV7bxpw=",
                "sub":"MYORG-ANALYTICS.DEX_SERVICE",
                "iat":1_767_225_600_u64,
                "exp":1_767_229_140_u64,
            })
        );
    }
}
