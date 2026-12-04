// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** CreateSMSInput creates a draft or sends an outbound SMS from Close. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class CreateSMSInput {
    /** LeadID identifies the parent lead. */
    public final String leadId;

    /** Status is draft or outbox; outbox sends the SMS. */
    public final String status;

    /** LocalPhone is a Close internal E.164 sender number. */
    public final String localPhone;

    /** RemotePhone is the recipient E.164 number. */
    public final String remotePhone;

    /** Text is nonempty SMS content. */
    public final String text;

    /** Construct the CreateSMSInput value. */
    @JsonCreator
    public CreateSMSInput(
            @JsonProperty("leadId") String leadId,
            @JsonProperty("status") String status,
            @JsonProperty("localPhone") String localPhone,
            @JsonProperty("remotePhone") String remotePhone,
            @JsonProperty("text") String text) {
        this.leadId = leadId == null ? "" : leadId;
        this.status = status == null ? "" : status;
        this.localPhone = localPhone == null ? "" : localPhone;
        this.remotePhone = remotePhone == null ? "" : remotePhone;
        this.text = text == null ? "" : text;
    }
}
