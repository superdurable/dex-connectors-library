// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xtwitter;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Selection for a public Post lookup. */
public final class GetPostInput {
    /** Decimal Post ID from its public URL. */
    public final String postId;

    /** Construct the selection for a public Post lookup. */
    @JsonCreator
    public GetPostInput(@JsonProperty("postId") String postId) {
        this.postId = postId == null ? "" : postId;
    }
}
