// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.instagrambusiness;

import com.fasterxml.jackson.annotation.*;

/** Select one media object. */
public final class GetMediaInput {
    /** Instagram media object ID. */
    public final String mediaId;

    /** Construct the wire value for this request. */
    @JsonCreator
    public GetMediaInput(@JsonProperty("mediaId") String mediaId) {
        this.mediaId = mediaId == null ? "" : mediaId;
    }
}
