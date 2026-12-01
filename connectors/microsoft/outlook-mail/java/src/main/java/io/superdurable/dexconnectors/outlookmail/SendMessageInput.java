// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.Collections;
import java.util.List;

/** One new plain-text message. */
public final class SendMessageInput {
    /** Bare recipient addresses. At least one is required. */
    public final List<String> to;
    /** Bare addresses that receive a copy. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> cc;
    /** Bare addresses that receive a blind copy. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> bcc;
    /** Bare reply addresses. An empty list uses the mailbox address. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> replyTo;
    /** One subject line of at most 255 Unicode code points. */
    public final String subject;
    /** Plain-text message body of at most 512 KiB. */
    public final String text;

    /**
     * Construct the operation value.
     *
     * @param to Bare recipient addresses. At least one is required.
     * @param cc Bare addresses that receive a copy.
     * @param bcc Bare addresses that receive a blind copy.
     * @param replyTo Bare reply addresses. An empty list uses the mailbox address.
     * @param subject One subject line of at most 255 Unicode code points.
     * @param text Plain-text message body of at most 512 KiB.
     */
    @JsonCreator
    public SendMessageInput(
            @JsonProperty("to") List<String> to,
            @JsonProperty("cc") List<String> cc,
            @JsonProperty("bcc") List<String> bcc,
            @JsonProperty("replyTo") List<String> replyTo,
            @JsonProperty("subject") String subject,
            @JsonProperty("text") String text) {
        this.to = to == null ? Collections.emptyList() : MessageResults.immutableList(to);
        this.cc = cc == null ? Collections.emptyList() : MessageResults.immutableList(cc);
        this.bcc = bcc == null ? Collections.emptyList() : MessageResults.immutableList(bcc);
        this.replyTo = replyTo == null ? Collections.emptyList() : MessageResults.immutableList(replyTo);
        this.subject = subject == null ? "" : subject;
        this.text = text == null ? "" : text;
    }
}
