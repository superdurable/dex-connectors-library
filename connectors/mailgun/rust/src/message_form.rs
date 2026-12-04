// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{SendMessageInput, mailbox_pages::valid_domain};

fn address(value: &str) -> bool {
    value.contains('@')
        && value.len() <= 254
        && value.trim() == value
        && !value.contains(['\r', '\n', '<', '>'])
}
pub(crate) fn fields(input: &SendMessageInput) -> Option<Vec<(String, &str)>> {
    if !valid_domain(&input.domain_name)
        || input.domain_name.contains("..")
        || !address(&input.from)
        || !(1..=1000).contains(&input.to.len())
        || input.subject.trim().is_empty()
        || input.subject.len() > 998
        || input.subject.contains(['\r', '\n'])
        || (input.text.is_empty() && input.html.is_empty())
    {
        return None;
    }
    let mut fields = vec![
        ("from".to_owned(), input.from.as_str()),
        ("subject".into(), input.subject.as_str()),
    ];
    for (field, addresses) in [("to", &input.to), ("cc", &input.cc), ("bcc", &input.bcc)] {
        for recipient in addresses {
            if !address(recipient) {
                return None;
            }
            fields.push((field.into(), recipient));
        }
    }
    if !input.reply_to.is_empty() {
        if !address(&input.reply_to) {
            return None;
        }
        fields.push(("h:Reply-To".into(), &input.reply_to));
    }
    for (name, value) in [("text", &input.text), ("html", &input.html)] {
        if !value.is_empty() {
            fields.push((name.into(), value));
        }
    }
    for tag in &input.tags {
        if !(1..=128).contains(&tag.len()) || tag.contains(['\r', '\n']) {
            return None;
        }
        fields.push(("o:tag".into(), tag));
    }
    for header in &input.custom_headers {
        let name = header.name.as_bytes();
        if !(1..=99).contains(&name.len())
            || !name[0].is_ascii_alphabetic()
            || !name.iter().all(|b| b.is_ascii_alphanumeric() || *b == b'-')
            || header.value.len() > 998
            || header.value.contains(['\r', '\n'])
        {
            return None;
        }
        fields.push((format!("h:{}", header.name), &header.value));
    }
    Some(fields)
}
pub(crate) fn encode(fields: Vec<(String, &str)>) -> Option<(String, Vec<u8>)> {
    let mut nonce = [0u8; 30];
    getrandom::fill(&mut nonce).ok()?;
    let boundary = hex::encode(nonce);
    let mut body = String::new();
    for (name, value) in fields {
        body.push_str(&format!(
            "--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n"
        ));
        body.push_str(value);
        body.push_str("\r\n");
    }
    body.push_str(&format!("--{boundary}--\r\n"));
    Some((
        format!("multipart/form-data; boundary={boundary}"),
        body.into_bytes(),
    ))
}
