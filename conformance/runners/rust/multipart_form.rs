// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use base64::{Engine, engine::general_purpose::STANDARD};
use serde_json::Value;
use std::collections::BTreeMap;

/// Compare an ordered form with the binary parts recorded by Go.
pub fn assert_parts(content_type: &str, bytes: &[u8], parts: &Value) {
    assert_parts_for_type("multipart/form-data", content_type, bytes, parts);
}

/// Compare a recorded multipart request including its declared MIME subtype.
pub fn assert_parts_for_type(
    expected_type: &str,
    content_type: &str,
    mut bytes: &[u8],
    parts: &Value,
) {
    let (media_type, parameter) = content_type.split_once(';').expect("missing boundary");
    assert!(media_type.trim().eq_ignore_ascii_case(expected_type));
    let (name, value) = parameter.trim().split_once('=').expect("missing boundary");
    assert!(name.trim().eq_ignore_ascii_case("boundary"));
    let value = value.trim();
    let boundary = if value.starts_with('"') {
        value
            .strip_prefix('"')
            .and_then(|text| text.strip_suffix('"'))
            .expect("invalid quoted boundary")
    } else {
        value
    };
    assert!(!boundary.is_empty() && !boundary.contains([';', '\r', '\n']));
    let delimiter = format!("--{boundary}");
    for part in parts.as_array().expect("ordered form parts") {
        bytes = bytes
            .strip_prefix(delimiter.as_bytes())
            .and_then(|tail| tail.strip_prefix(b"\r\n"))
            .expect("missing form part");
        let end = bytes
            .windows(4)
            .position(|v| v == b"\r\n\r\n")
            .expect("missing part headers");
        let mut actual: BTreeMap<String, Vec<&str>> = BTreeMap::new();
        for line in std::str::from_utf8(&bytes[..end]).unwrap().split("\r\n") {
            let (name, value) = line.split_once(':').expect("invalid part header");
            actual
                .entry(name.to_ascii_lowercase())
                .or_default()
                .push(value.trim());
        }
        let headers = part["headers"].as_object().unwrap();
        assert_eq!(actual.len(), headers.len(), "part header count");
        for (name, values) in headers {
            assert_eq!(
                serde_json::to_value(actual.get(&name.to_ascii_lowercase())).unwrap(),
                *values,
                "part header differs"
            );
        }
        let expected = STANDARD
            .decode(part["bodyBase64"].as_str().unwrap())
            .unwrap();
        bytes = bytes[end + 4..]
            .strip_prefix(expected.as_slice())
            .and_then(|tail| tail.strip_prefix(b"\r\n"))
            .expect("part payload differs");
    }
    let ending = bytes
        .strip_prefix(delimiter.as_bytes())
        .and_then(|tail| tail.strip_prefix(b"--"))
        .expect("missing closing delimiter");
    assert!(
        ending.is_empty() || ending == b"\r\n",
        "invalid closing delimiter"
    );
}
