// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wecom;

import com.fasterxml.jackson.annotation.*;

/** Confirms an accepted group robot post without repeating its content. */
public final class SentGroupRobotMessage {
    /** Posted message format. */
    public final String messageType;

    /** UTF-8 length of the posted content, in bytes. */
    public final int contentBytes;

    /** Restore a post acknowledgement from Dex. */
    @JsonCreator
    public SentGroupRobotMessage(
            @JsonProperty("messageType") String messageType,
            @JsonProperty("contentBytes") int contentBytes) {
        this.messageType = messageType;
        this.contentBytes = contentBytes;
    }
}
