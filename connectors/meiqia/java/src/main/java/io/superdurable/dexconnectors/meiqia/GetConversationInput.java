// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.meiqia;

import com.fasterxml.jackson.annotation.*;

/** Meiqia conversation lookup input. */
public final class GetConversationInput {
    /** Positive provider identifier. */
    public final long conversationID;

    /** Restore the conversation fields from Dex. */
    @JsonCreator
    public GetConversationInput(@JsonProperty("conversationID") long conversationID) {
        this.conversationID = conversationID;
    }
}
