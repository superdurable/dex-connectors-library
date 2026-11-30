// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** CreateEmailInput creates a draft or sends an email from Close. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class CreateEmailInput {
    /** LeadID identifies the parent lead. */
    public final String leadId;

    /** Status is draft or outbox; outbox sends the email. */
    public final String status;

    /** Sender is required for outbox and must be an email address. */
    public final String sender;

    /** To contains one or more recipient email addresses. */
    public final List<String> to;

    /** Subject is the nonempty subject, at most 1000 characters. */
    public final String subject;

    /** BodyText is nonempty plaintext content, at most 1048576 characters. */
    public final String bodyText;

    /** Construct the CreateEmailInput value. */
    @JsonCreator
    public CreateEmailInput(
            @JsonProperty("leadId") String leadId,
            @JsonProperty("status") String status,
            @JsonProperty("sender") String sender,
            @JsonProperty("to") List<String> to,
            @JsonProperty("subject") String subject,
            @JsonProperty("bodyText") String bodyText) {
        this.leadId = leadId == null ? "" : leadId;
        this.status = status == null ? "" : status;
        this.sender = sender;
        this.to =
                to == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(to));
        this.subject = subject == null ? "" : subject;
        this.bodyText = bodyText == null ? "" : bodyText;
    }
}
