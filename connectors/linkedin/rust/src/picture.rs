// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::net::Ipv6Addr;

pub(super) fn safe(raw: &str) -> String {
    parse(raw).unwrap_or_default()
}

fn parse(raw: &str) -> Option<String> {
    let (scheme, rest) = raw.split_once("://")?;
    if !scheme.eq_ignore_ascii_case("https") {
        return None;
    }
    let (before, fragment) = rest.split_once('#').unwrap_or((rest, ""));
    if before.bytes().any(|b| b < 32 || b == 127) {
        return None;
    }
    let (base, query) = before
        .split_once('?')
        .map_or((before, None), |(p, q)| (p, Some(q)));
    let (authority, path) = base
        .split_once('/')
        .map_or((base, None), |(h, p)| (h, Some(p)));
    if authority.is_empty() || authority.contains('@') {
        return None;
    }
    let host = component(authority, Part::Host)?;
    if let Some(bracket) = host.strip_prefix('[') {
        let (literal, port) = bracket.split_once(']')?;
        if !port.is_empty()
            && !port
                .strip_prefix(':')
                .is_some_and(|s| s.bytes().all(|b| b.is_ascii_digit()))
        {
            return None;
        }
        literal.split("%25").next()?.parse::<Ipv6Addr>().ok()?;
    } else {
        let (name, port) = host.split_once(':').unwrap_or((&host, ""));
        if name.is_empty() || host.contains(['[', ']']) || !port.bytes().all(|b| b.is_ascii_digit())
        {
            return None;
        }
    }
    let mut output = format!("https://{host}");
    if let Some(path) = path {
        output.push('/');
        output.push_str(&component(path, Part::Path)?);
    }
    if let Some(query) = query {
        output.push('?');
        output.push_str(query);
    }
    if !fragment.is_empty() {
        output.push('#');
        output.push_str(&component(fragment, Part::Fragment)?);
    }
    Some(output)
}
#[derive(Copy, Clone, PartialEq)]
enum Part {
    Host,
    Path,
    Fragment,
}
fn allowed(b: u8, part: Part) -> bool {
    b.is_ascii_alphanumeric()
        || b"-_.~".contains(&b)
        || match part {
            Part::Host => b"!$&'()*+,;=:[]<>\"".contains(&b),
            Part::Path => b"$&+,/:;=@".contains(&b),
            Part::Fragment => b"$&+,/:;=?@!()*".contains(&b),
        }
}
fn component(raw: &str, part: Part) -> Option<String> {
    let mut preserve = part != Part::Host;
    let mut decoded = Vec::new();
    let mut bytes = raw.bytes();
    while let Some(b) = bytes.next() {
        if b == b'%' {
            let hi = char::from(bytes.next()?).to_digit(16)?;
            let low = char::from(bytes.next()?).to_digit(16)?;
            let byte = (hi * 16 + low) as u8;
            if part == Part::Host && byte < 128 && byte != b'%' {
                return None;
            }
            decoded.push(byte);
        } else {
            if part == Part::Host && b < 128 && !allowed(b, part) {
                return None;
            }
            preserve &= allowed(b, part) || b"!$&'()*+,;=:@[]".contains(&b);
            decoded.push(b);
        }
    }
    if preserve {
        return Some(raw.to_owned());
    }
    let mut output = String::new();
    for b in decoded {
        if allowed(b, part) {
            output.push(char::from(b));
        } else {
            use std::fmt::Write;
            write!(output, "%{b:02X}").expect("write to String");
        }
    }
    Some(output)
}
