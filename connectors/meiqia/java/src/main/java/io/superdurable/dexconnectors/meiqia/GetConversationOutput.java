// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.meiqia;

import com.fasterxml.jackson.annotation.*;

/** Meiqia conversation metadata returned by the provider. */
public final class GetConversationOutput {
    /** Positive provider identifier. */
    public final long conversationID;

    /** Provider started at. */
    public final String startedAt;

    /** Provider ended at. */
    public final String endedAt;

    /** Provider main channel. */
    public final String mainChannel;

    /** Restore the conversation fields from Dex. */
    @JsonCreator
    public GetConversationOutput(
            @JsonProperty("conversationID") long conversationID,
            @JsonProperty("startedAt") String startedAt,
            @JsonProperty("endedAt") String endedAt,
            @JsonProperty("mainChannel") String mainChannel) {
        this.conversationID = conversationID;
        this.startedAt = startedAt;
        this.endedAt = endedAt;
        this.mainChannel = mainChannel;
    }
}
