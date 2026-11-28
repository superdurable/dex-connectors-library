// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.instagrambusiness;

import com.fasterxml.jackson.annotation.*;

/** Select a page of account media. */
public final class ListMediaInput {
    /** Professional Instagram account ID. */
    public final String igUserId;

    /** Opaque cursor from the prior page, or empty for the first page. */
    public final String after;

    /** Construct the wire value for this request. */
    @JsonCreator
    public ListMediaInput(
            @JsonProperty("igUserId") String igUserId, @JsonProperty("after") String after) {
        this.igUserId = igUserId == null ? "" : igUserId;
        this.after = after == null ? "" : after;
    }
}
