// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xtwitter;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Public Post ID and text. */
public final class PostMetadata {
    /** Numeric X Post ID. */
    public final String id;

    /** Public Post text. */
    public final String text;

    /** Construct the public Post ID and text. */
    @JsonCreator
    public PostMetadata(@JsonProperty("id") String id, @JsonProperty("text") String text) {
        this.id = id == null ? "" : id;
        this.text = text == null ? "" : text;
    }
}
