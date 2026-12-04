// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** SMSActivity contains a Close SMS activity. */
public final class SMSActivity {
    /** ID is the provider-assigned activity identifier. */
    public final String id;

    /** LeadID identifies the parent lead. */
    public final String leadId;

    /** Status is the Close delivery state. */
    public final String status;

    /** Text is the message content. */
    public final String text;

    /** LocalPhone is the sender E.164 number. */
    public final String localPhone;

    /** RemotePhone is the recipient E.164 number. */
    public final String remotePhone;

    /** Construct the SMSActivity value. */
    @JsonCreator
    public SMSActivity(
            @JsonProperty("id") String id,
            @JsonProperty("leadId") String leadId,
            @JsonProperty("status") String status,
            @JsonProperty("text") String text,
            @JsonProperty("localPhone") String localPhone,
            @JsonProperty("remotePhone") String remotePhone) {
        this.id = id == null ? "" : id;
        this.leadId = leadId == null ? "" : leadId;
        this.status = status == null ? "" : status;
        this.text = text == null ? "" : text;
        this.localPhone = localPhone == null ? "" : localPhone;
        this.remotePhone = remotePhone == null ? "" : remotePhone;
    }
}
