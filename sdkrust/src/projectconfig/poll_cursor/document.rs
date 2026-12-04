// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::de::IgnoredAny;

use super::{KeyedSnapshot, KeyedSnapshotEntry, PollCursorState};
use crate::go_json::to_go_json_vec;
use crate::projectconfig::trigger_inbox::{MAXIMUM_TRIGGER_INBOX_BYTES, compact_go_raw_json};
use crate::projectconfig::{ProjectConfigError, ProjectConfigResult};

const SCHEMA: &str = "connectors.dex.dev/project-poll-cursor/v1alpha1";
const UNSEEDED: &[u8] =
    br#"{"schemaVersion":"connectors.dex.dev/project-poll-cursor/v1alpha1","state":null}"#;

/// Encode the Go project poll cursor document, preserving field order, raw values and HTML escaping.
///
/// # Errors
///
/// Returns a validation or size error for a state outside the storage contract.
pub fn encode_poll_cursor_document(
    state: Option<&PollCursorState>,
) -> ProjectConfigResult<Vec<u8>> {
    let Some(state) = state else {
        return Ok(UNSEEDED.to_vec());
    };
    state.validate()?;
    let mut out =
        br#"{"schemaVersion":"connectors.dex.dev/project-poll-cursor/v1alpha1","state":{"token":"#
            .to_vec();
    write_string(&mut out, &state.token)?;
    out.extend_from_slice(br#","snapshot":"#);
    if let Some(snapshot) = &state.snapshot {
        out.extend_from_slice(br#"{"entries":["#);
        for (index, entry) in snapshot.entries.iter().enumerate() {
            if index != 0 {
                out.push(b',');
            }
            out.extend_from_slice(br#"{"key":"#);
            write_string(&mut out, &entry.key)?;
            out.extend_from_slice(br#","hash":"#);
            write_string(&mut out, &entry.hash)?;
            out.extend_from_slice(br#","seen":"#);
            out.extend_from_slice(entry.seen.to_string().as_bytes());
            if let Some(value) = &entry.value {
                out.extend_from_slice(br#","value":"#);
                out.extend(compact_go_raw_json(value)?);
            }
            out.push(b'}');
        }
        out.extend_from_slice(b"]}");
    } else {
        out.extend_from_slice(b"null");
    }
    let last_reset = state
        .last_reset_at_unix_ms
        .map_or_else(|| "null".to_owned(), |value| value.to_string());
    let metadata = format!(
        concat!(
            r#","seededAtUnixMs":{},"committedAtUnixMs":{}"#,
            r#","commitCount":{},"resetCount":{},"lastResetAtUnixMs":{}"#
        ),
        state.seeded_at_unix_ms,
        state.committed_at_unix_ms,
        state.commit_count,
        state.reset_count,
        last_reset,
    );
    out.extend_from_slice(metadata.as_bytes());
    out.extend_from_slice(b"}}");
    if out.len() > MAXIMUM_TRIGGER_INBOX_BYTES {
        return Err(ProjectConfigError::PollCursorTooLarge);
    }
    Ok(out)
}

fn write_string(output: &mut Vec<u8>, value: &str) -> ProjectConfigResult<()> {
    output.extend(
        to_go_json_vec(value)
            .map_err(|_| ProjectConfigError::invalid("poll cursor encoding failed"))?,
    );
    Ok(())
}

/// Strictly decode one Go cursor head. An unseeded head returns `None`.
///
/// # Errors
///
/// Returns `PollCursorDocumentInvalid` for unknown fields, invalid types, an unsupported schema or invalid state.
pub fn decode_poll_cursor_document(
    contents: &[u8],
) -> ProjectConfigResult<Option<PollCursorState>> {
    let mut schema = String::new();
    let mut state = None;
    let mut visible_entries = 0;
    // Validate opaque snapshot JSON too, including Go's nesting limit.
    compact_go_raw_json(contents).map_err(|_| invalid())?;
    fields(contents.trim_ascii(), |field, raw| {
        match field {
            "schemaversion" => read_string(raw, &mut schema)?,
            "state" => {
                if raw == b"null" {
                    state = None;
                    visible_entries = 0;
                } else {
                    decode_state(
                        raw,
                        state.get_or_insert_with(PollCursorState::default),
                        &mut visible_entries,
                    )?;
                }
            }
            _ => return Err(invalid()),
        }
        Ok(())
    })?;
    if schema != SCHEMA {
        return Err(invalid());
    }
    if let Some(state) = &mut state {
        if let Some(snapshot) = &mut state.snapshot {
            snapshot.entries.truncate(visible_entries);
        }
        state.validate().map_err(|_| invalid())?;
    }
    Ok(state)
}

fn decode_state(
    raw: &[u8],
    state: &mut PollCursorState,
    visible_entries: &mut usize,
) -> ProjectConfigResult<()> {
    fields(raw, |field, raw| {
        match field {
            "token" => read_string(raw, &mut state.token)?,
            "snapshot" => {
                if raw == b"null" {
                    state.snapshot = None;
                    *visible_entries = 0;
                } else {
                    decode_snapshot(
                        raw,
                        state.snapshot.get_or_insert_with(KeyedSnapshot::default),
                        visible_entries,
                    )?;
                }
            }
            "seededatunixms" => read_integer(raw, &mut state.seeded_at_unix_ms)?,
            "committedatunixms" => read_integer(raw, &mut state.committed_at_unix_ms)?,
            "commitcount" => read_integer(raw, &mut state.commit_count)?,
            "resetcount" => read_integer(raw, &mut state.reset_count)?,
            "lastresetatunixms" => {
                state.last_reset_at_unix_ms = if raw == b"null" {
                    None
                } else {
                    Some(integer(raw)?)
                }
            }
            _ => return Err(invalid()),
        }
        Ok(())
    })
}

fn decode_snapshot(
    raw: &[u8],
    snapshot: &mut KeyedSnapshot,
    visible: &mut usize,
) -> ProjectConfigResult<()> {
    fields(raw, |field, raw| {
        if field != "entries" {
            return Err(invalid());
        }
        *visible = 0;
        if raw != b"null" {
            sequence(raw, b'[', b']', |remaining| {
                let element = take_value(remaining)?;
                // Go reuses backing elements when another entries array decodes into the same slice.
                if *visible == snapshot.entries.len() {
                    snapshot.entries.push(KeyedSnapshotEntry::default());
                }
                let entry = &mut snapshot.entries[*visible];
                *visible += 1;
                if element != b"null" {
                    fields(element, |field, raw| {
                        match field {
                            "key" => read_string(raw, &mut entry.key)?,
                            "hash" => read_string(raw, &mut entry.hash)?,
                            "seen" => read_integer(raw, &mut entry.seen)?,
                            "value" => entry.value = Some(raw.to_vec()),
                            _ => return Err(invalid()),
                        }
                        Ok(())
                    })?;
                }
                Ok(())
            })?;
        }
        if *visible == 0 {
            snapshot.entries.clear();
        }
        Ok(())
    })
}

fn fields(
    raw: &[u8],
    mut visit: impl FnMut(&str, &[u8]) -> ProjectConfigResult<()>,
) -> ProjectConfigResult<()> {
    sequence(raw, b'{', b'}', |remaining| {
        let mut name = String::new();
        read_string(take_value(remaining)?, &mut name)?;
        let name: String = name
            .chars()
            .map(|ch| match ch {
                'ſ' => 's',
                'K' => 'k',
                ch => ch.to_ascii_lowercase(),
            })
            .collect();
        *remaining = remaining
            .trim_ascii_start()
            .strip_prefix(b":")
            .ok_or_else(invalid)?;
        visit(&name, take_value(remaining)?)
    })
}

fn sequence(
    raw: &[u8],
    open: u8,
    close: u8,
    mut element: impl FnMut(&mut &[u8]) -> ProjectConfigResult<()>,
) -> ProjectConfigResult<()> {
    let mut remaining = raw
        .strip_prefix(&[open])
        .and_then(|inner| inner.strip_suffix(&[close]))
        .ok_or_else(invalid)?
        .trim_ascii();
    if remaining.is_empty() {
        return Ok(());
    }
    loop {
        element(&mut remaining)?;
        remaining = remaining.trim_ascii_start();
        if remaining.is_empty() {
            return Ok(());
        }
        remaining = remaining
            .strip_prefix(b",")
            .ok_or_else(invalid)?
            .trim_ascii_start();
    }
}

fn take_value<'a>(remaining: &mut &'a [u8]) -> ProjectConfigResult<&'a [u8]> {
    let bytes = remaining.trim_ascii_start();
    let mut stream = serde_json::Deserializer::from_slice(bytes).into_iter::<IgnoredAny>();
    stream.next().ok_or_else(invalid)?.map_err(|_| invalid())?;
    let (value, rest) = bytes.split_at(stream.byte_offset());
    *remaining = rest;
    Ok(value)
}

fn integer(raw: &[u8]) -> ProjectConfigResult<i64> {
    std::str::from_utf8(raw)
        .ok()
        .and_then(|text| text.parse().ok())
        .ok_or_else(invalid)
}

fn read_integer(raw: &[u8], value: &mut i64) -> ProjectConfigResult<()> {
    if raw != b"null" {
        *value = integer(raw)?;
    }
    Ok(())
}

fn read_string(raw: &[u8], value: &mut String) -> ProjectConfigResult<()> {
    if raw == b"null" {
        return Ok(());
    }
    let mut remaining = raw
        .strip_prefix(b"\"")
        .and_then(|text| text.strip_suffix(b"\""))
        .ok_or_else(invalid)?;
    value.clear();
    while !remaining.is_empty() {
        let end = remaining
            .iter()
            .position(|byte| *byte == b'\\')
            .unwrap_or(remaining.len());
        for chunk in remaining[..end].utf8_chunks() {
            value.push_str(chunk.valid());
            value.extend(std::iter::repeat_n(
                char::REPLACEMENT_CHARACTER,
                chunk.invalid().len(),
            ));
        }
        remaining = &remaining[end..];
        if remaining.is_empty() {
            break;
        }
        let (escape, rest) = remaining[1..].split_first().ok_or_else(invalid)?;
        remaining = rest;
        let decoded = match escape {
            b'"' => '"',
            b'/' => '/',
            b'\\' => '\\',
            b'b' => '\u{8}',
            b'f' => '\u{c}',
            b'n' => '\n',
            b'r' => '\r',
            b't' => '\t',
            b'u' => {
                let unit = hex_unit(remaining).ok_or_else(invalid)?;
                remaining = &remaining[4..];
                if (0xd800..=0xdbff).contains(&unit)
                    && let Some(low) = remaining
                        .strip_prefix(b"\\u")
                        .and_then(hex_unit)
                        .filter(|low| (0xdc00..=0xdfff).contains(low))
                {
                    remaining = &remaining[6..];
                    char::from_u32(0x10000 + ((unit - 0xd800) << 10) + low - 0xdc00)
                        .ok_or_else(invalid)?
                } else {
                    char::from_u32(unit).unwrap_or(char::REPLACEMENT_CHARACTER)
                }
            }
            _ => return Err(invalid()),
        };
        value.push(decoded);
    }
    Ok(())
}

fn hex_unit(raw: &[u8]) -> Option<u32> {
    u32::from_str_radix(std::str::from_utf8(raw.get(..4)?).ok()?, 16).ok()
}
fn invalid() -> ProjectConfigError {
    ProjectConfigError::PollCursorDocumentInvalid
}
