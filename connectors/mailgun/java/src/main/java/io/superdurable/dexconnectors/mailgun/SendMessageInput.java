// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mailgun;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** Queue one message through a verified sending domain. */
public final class SendMessageInput {
    /** Verified sending domain. */
    public final String domainName;

    /** Authorized sender address. */
    public final String from;

    /** One to 1000 primary recipients. */
    public final List<String> to;

    /** Optional visible copy recipients. */
    public final List<String> cc;

    /** Optional blind copy recipients. */
    public final List<String> bcc;

    /** Optional reply address. */
    public final String replyTo;

    /** Message subject up to 998 UTF-8 bytes. */
    public final String subject;

    /** Plain text body. Supply text or HTML. */
    public final String text;

    /** HTML body. */
    public final String html;

    /** Optional analytics tags. */
    public final List<String> tags;

    /** Optional additional email headers. */
    public final List<MessageHeader> customHeaders;

    /** Construct the SendMessageInput value. */
    @JsonCreator
    public SendMessageInput(
            @JsonProperty("domainName") String domainName,
            @JsonProperty("from") String from,
            @JsonProperty("to") List<String> to,
            @JsonProperty("cc") List<String> cc,
            @JsonProperty("bcc") List<String> bcc,
            @JsonProperty("replyTo") String replyTo,
            @JsonProperty("subject") String subject,
            @JsonProperty("text") String text,
            @JsonProperty("html") String html,
            @JsonProperty("tags") List<String> tags,
            @JsonProperty("customHeaders") List<MessageHeader> customHeaders) {
        this.domainName = domainName == null ? "" : domainName;
        this.from = from == null ? "" : from;
        this.to = to;
        this.cc = cc;
        this.bcc = bcc;
        this.replyTo = replyTo == null ? "" : replyTo;
        this.subject = subject == null ? "" : subject;
        this.text = text == null ? "" : text;
        this.html = html == null ? "" : html;
        this.tags = tags;
        this.customHeaders = customHeaders;
    }
}
