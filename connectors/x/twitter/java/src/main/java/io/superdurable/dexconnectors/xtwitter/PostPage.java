// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xtwitter;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** One page of matching recent public Posts. */
public final class PostPage {
    /** Matching public Posts in provider order. */
    public final List<PostMetadata> data;

    /** Continuation token, or empty on the last page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextToken;

    /** Construct the one page of matching recent public Posts. */
    @JsonCreator
    public PostPage(
            @JsonProperty("data") List<PostMetadata> data,
            @JsonProperty("nextToken") String nextToken) {
        this.data = Collections.unmodifiableList(new ArrayList<>(data));
        this.nextToken = nextToken == null ? "" : nextToken;
    }
}
