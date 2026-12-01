// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import com.fasterxml.jackson.annotation.*;

/** Identity, destination, and state of one outbound message. */
public final class OutboundMessage {
    /** Stable Hootsuite message ID. */
    public final String id;

    /** Provider-assigned message state. */
    public final String state;

    /** Destination profile ID. */
    public final String socialProfileId;

    /** Scheduled send time when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String scheduledSendTime;

    /** Construct the OutboundMessage value. */
    @JsonCreator
    public OutboundMessage(
            @JsonProperty("id") String id,
            @JsonProperty("state") String state,
            @JsonProperty("socialProfileId") String socialProfileId,
            @JsonProperty("scheduledSendTime") String scheduledSendTime) {
        this.id = id == null ? "" : id;
        this.state = state == null ? "" : state;
        this.socialProfileId = socialProfileId == null ? "" : socialProfileId;
        this.scheduledSendTime = scheduledSendTime == null ? "" : scheduledSendTime;
    }
}
