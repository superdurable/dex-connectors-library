// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.instagrambusiness;

import com.fasterxml.jackson.annotation.*;

/** Select a professional account. */
public final class GetAccountInput {
    /** Professional Instagram account ID linked to a Page. */
    public final String igUserId;

    /** Construct the wire value for this request. */
    @JsonCreator
    public GetAccountInput(@JsonProperty("igUserId") String igUserId) {
        this.igUserId = igUserId == null ? "" : igUserId;
    }
}
