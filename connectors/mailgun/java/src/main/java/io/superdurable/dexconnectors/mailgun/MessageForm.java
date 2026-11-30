// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mailgun;

import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.Pattern;

final class MessageForm {
    private static final Pattern WHITESPACE = Pattern.compile("(?U)^\\s|\\s\\z");
    final String boundary = UUID.randomUUID().toString();
    private final StringBuilder parts = new StringBuilder();

    byte[] bytes() {
        return (parts + "--" + boundary + "--\r\n").getBytes(StandardCharsets.UTF_8);
    }

    static MessageForm encode(SendMessageInput input) {
        if (input == null
                || !MailboxPages.DOMAIN.matcher(input.domainName).matches()
                || input.domainName.contains("..")
                || !address(input.from)
                || input.to == null
                || input.to.isEmpty()
                || input.to.size() > 1000
                || input.subject.matches("(?U)\\s*")
                || !line(input.subject, 998)
                || (input.text.isEmpty() && input.html.isEmpty()))
            throw new IllegalArgumentException();
        MessageForm form = new MessageForm();
        form.add("from", input.from);
        form.add("subject", input.subject);
        form.recipients("to", input.to);
        form.recipients("cc", input.cc);
        form.recipients("bcc", input.bcc);
        if (!input.replyTo.isEmpty()) {
            if (!address(input.replyTo)) throw new IllegalArgumentException();
            form.add("h:Reply-To", input.replyTo);
        }
        if (!input.text.isEmpty()) form.add("text", input.text);
        if (!input.html.isEmpty()) form.add("html", input.html);
        if (input.tags != null)
            for (String tag : input.tags) {
                if (!line(tag, 128) || tag.isEmpty()) throw new IllegalArgumentException();
                form.add("o:tag", tag);
            }
        if (input.customHeaders != null)
            for (MessageHeader header : input.customHeaders) {
                if (header == null
                        || !header.name.matches("[A-Za-z][A-Za-z0-9-]{0,98}")
                        || !line(header.value, 998)) throw new IllegalArgumentException();
                form.add("h:" + header.name, header.value);
            }
        return form;
    }

    private static boolean address(String address) {
        return line(address, 254)
                && address.contains("@")
                && !address.contains("<")
                && !address.contains(">")
                && !WHITESPACE.matcher(address).find();
    }

    static boolean line(String value, int limit) {
        return value != null
                && !value.contains("\r")
                && !value.contains("\n")
                && value.getBytes(StandardCharsets.UTF_8).length <= limit;
    }

    private void recipients(String field, List<String> values) {
        if (values == null) return;
        for (String recipient : values) {
            if (!address(recipient)) throw new IllegalArgumentException();
            add(field, recipient);
        }
    }

    private void add(String name, String value) {
        parts.append("--")
                .append(boundary)
                .append("\r\nContent-Disposition: form-data; name=\"")
                .append(name)
                .append("\"\r\n\r\n")
                .append(value)
                .append("\r\n");
    }
}
