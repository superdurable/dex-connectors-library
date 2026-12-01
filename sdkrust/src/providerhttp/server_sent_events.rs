// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::io::{self, BufRead, BufReader, Read};

/// One complete event from a provider's text/event-stream response.
#[derive(Clone, Eq, PartialEq)]
pub struct ServerSentEvent {
    /// Last event field, or empty for the default message type.
    pub event_type: String,
    /// Data fields joined by line feeds, including empty fields.
    pub data: String,
}

/// Failure reading a bounded provider stream. Errors never contain response bytes.
#[derive(Debug)]
pub enum EventStreamError {
    /// Total byte budget exhausted, including comments and keep-alives.
    StreamTooLarge,
    /// Single line or cumulative field bytes exceeded the per-event budget.
    EventTooLarge,
    /// Provider transport failed while reading.
    Read(io::Error),
}
impl std::fmt::Display for EventStreamError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str(match self {
            Self::StreamTooLarge => "server-sent event stream exceeds its size limit",
            Self::EventTooLarge => "server-sent event exceeds its size limit",
            Self::Read(_) => "read server-sent event stream",
        })
    }
}
impl std::error::Error for EventStreamError {
    fn source(&self) -> Option<&(dyn std::error::Error + 'static)> {
        match self {
            Self::Read(e) => Some(e),
            _ => None,
        }
    }
}

/// Incrementally reads LF and CRLF terminated provider events without buffering the whole response.
pub struct ServerSentEventReader<R: Read> {
    body: BufReader<R>,
    remaining_bytes: usize,
    max_event_bytes: usize,
}
impl<R: Read> ServerSentEventReader<R> {
    /// Bind a response body and byte limits. Pass a mutable reference to retain ownership.
    pub fn new(body: R, max_total_bytes: usize, max_event_bytes: usize) -> Self {
        Self {
            body: BufReader::with_capacity(4096, body),
            remaining_bytes: max_total_bytes,
            max_event_bytes,
        }
    }
    /// Read the next event with at least one data field. EOF discards any unterminated event.
    pub fn read_event(&mut self) -> Result<Option<ServerSentEvent>, EventStreamError> {
        let mut event_type = String::new();
        let mut data = Vec::new();
        let mut has_data = false;
        let mut field_bytes = 0usize;
        let mut line = Vec::new();
        while self.read_line(&mut line)? {
            if line.is_empty() {
                if has_data {
                    return Ok(Some(ServerSentEvent {
                        event_type,
                        data: String::from_utf8_lossy(&data).into_owned(),
                    }));
                }
                event_type.clear();
                field_bytes = 0;
                continue;
            }
            if line.starts_with(b":") {
                continue;
            }
            field_bytes = field_bytes
                .checked_add(line.len())
                .filter(|n| *n <= self.max_event_bytes)
                .ok_or(EventStreamError::EventTooLarge)?;
            let (field, value) =
                line.iter()
                    .position(|b| *b == b':')
                    .map_or((line.as_slice(), &[][..]), |i| {
                        let value = &line[i + 1..];
                        (&line[..i], value.strip_prefix(b" ").unwrap_or(value))
                    });
            match field {
                b"data" => {
                    if has_data {
                        data.push(b'\n');
                    }
                    data.extend_from_slice(value);
                    has_data = true;
                }
                b"event" => event_type = String::from_utf8_lossy(value).into_owned(),
                _ => (),
            }
        }
        Ok(None)
    }
    fn read_line(&mut self, line: &mut Vec<u8>) -> Result<bool, EventStreamError> {
        line.clear();
        loop {
            let bytes = self.body.fill_buf().map_err(EventStreamError::Read)?;
            if bytes.is_empty() {
                return Ok(false);
            }
            let end = bytes.iter().position(|b| *b == b'\n');
            let count = end.map_or(bytes.len(), |i| i + 1);
            self.remaining_bytes = self
                .remaining_bytes
                .checked_sub(count)
                .ok_or(EventStreamError::StreamTooLarge)?;
            if line.len().saturating_add(count) > self.max_event_bytes.saturating_add(2) {
                return Err(EventStreamError::EventTooLarge);
            }
            line.extend_from_slice(&bytes[..end.unwrap_or(count)]);
            self.body.consume(count);
            if end.is_some() {
                if line.last() == Some(&b'\r') {
                    line.pop();
                }
                return Ok(true);
            }
        }
    }
}
