// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** EmailActivity contains the public fields needed to work with a Close email. */
public final class EmailActivity {
    /** ID is the provider-assigned activity identifier. */
    public final String id;

    /** LeadID identifies the parent lead. */
    public final String leadId;

    /** Status is draft, outbox, scheduled, sent, inbox, or error. */
    public final String status;

    /** Subject is the email subject. */
    public final String subject;

    /** BodyText is the plaintext message body. */
    public final String bodyText;

    /** Sender is the sending email address. */
    public final String sender;

    /** To contains recipient addresses. */
    public final List<String> to;

    /** Construct the EmailActivity value. */
    @JsonCreator
    public EmailActivity(
            @JsonProperty("id") String id,
            @JsonProperty("leadId") String leadId,
            @JsonProperty("status") String status,
            @JsonProperty("subject") String subject,
            @JsonProperty("bodyText") String bodyText,
            @JsonProperty("sender") String sender,
            @JsonProperty("to") List<String> to) {
        this.id = id == null ? "" : id;
        this.leadId = leadId == null ? "" : leadId;
        this.status = status == null ? "" : status;
        this.subject = subject == null ? "" : subject;
        this.bodyText = bodyText == null ? "" : bodyText;
        this.sender = sender == null ? "" : sender;
        this.to =
                to == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(to));
    }
}
