// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use sha2::{Digest, Sha256};
use std::collections::BTreeMap;

pub(crate) struct DigestChallenge {
    realm: String,
    nonce: String,
    opaque: Option<String>,
    algorithm: String,
}
impl DigestChallenge {
    pub(crate) fn parse(header: &str) -> Option<Self> {
        if header.len() > 8192 || !header.get(..7)?.eq_ignore_ascii_case("digest ") {
            return None;
        }
        let mut params = BTreeMap::new();
        let mut rest = header[7..].trim();
        while !rest.is_empty() {
            let (name, after) = rest.split_once('=')?;
            let name = name.trim().to_ascii_lowercase();
            if name.is_empty() || params.contains_key(&name) {
                return None;
            }
            let value;
            rest = after.trim();
            if let Some(quoted) = rest.strip_prefix('"') {
                let mut chars = quoted.char_indices();
                let mut text = String::new();
                loop {
                    let (index, c) = chars.next()?;
                    match c {
                        '\\' => text.push(chars.next()?.1),
                        '"' => {
                            rest = quoted[index + 1..].trim();
                            break;
                        }
                        _ => text.push(c),
                    }
                }
                value = text;
            } else {
                let end = rest.find(',').unwrap_or(rest.len());
                value = rest[..end].trim().to_owned();
                rest = &rest[end..];
            }
            if value.is_empty() || value.len() > 2048 || value.bytes().any(|b| b < 32 || b == 127) {
                return None;
            }
            params.insert(name, value);
            if !rest.is_empty() {
                rest = rest.strip_prefix(',')?.trim();
                if rest.is_empty() {
                    return None;
                }
            }
        }
        let realm = params.remove("realm")?;
        let nonce = params.remove("nonce")?;
        if params
            .get("stale")
            .is_some_and(|s| s.eq_ignore_ascii_case("true"))
            || !params.get("qop")?.split(',').any(|q| q.trim() == "auth")
        {
            return None;
        }
        let algorithm = params.remove("algorithm").unwrap_or_else(|| "MD5".into());
        if !matches!(
            algorithm.to_ascii_uppercase().as_str(),
            "MD5" | "MD5-SESS" | "SHA-256" | "SHA-256-SESS"
        ) {
            return None;
        }
        Some(Self {
            realm,
            nonce,
            opaque: params.remove("opaque"),
            algorithm,
        })
    }
    pub(crate) fn authorization(
        &self,
        user: &str,
        password: &str,
        uri: &str,
        nonce: [u8; 16],
    ) -> String {
        let algorithm = self.algorithm.to_ascii_uppercase();
        let hash = |text: String| {
            if algorithm.starts_with("SHA-256") {
                hex::encode(Sha256::digest(text.as_bytes()))
            } else {
                hex::encode(md5::Md5::digest(text.as_bytes()))
            }
        };
        let cnonce = hex::encode(nonce);
        let mut ha1 = hash(format!("{user}:{}:{password}", self.realm));
        if algorithm.ends_with("-SESS") {
            ha1 = hash(format!("{ha1}:{}:{cnonce}", self.nonce));
        }
        let ha2 = hash(format!("GET:{uri}"));
        let response = hash(format!("{ha1}:{}:00000001:{cnonce}:auth:{ha2}", self.nonce));
        let quote = |s: &str| format!("\"{}\"", s.replace('\\', "\\\\").replace('"', "\\\""));
        let mut result = format!(
            "Digest username={}, realm={}, nonce={}, uri={}, response={}, algorithm={}, qop=auth, nc=00000001, cnonce={}",
            quote(user),
            quote(&self.realm),
            quote(&self.nonce),
            quote(uri),
            quote(&response),
            self.algorithm,
            quote(&cnonce)
        );
        if let Some(opaque) = &self.opaque {
            result.push_str(&format!(", opaque={}", quote(opaque)));
        }
        result
    }
}
