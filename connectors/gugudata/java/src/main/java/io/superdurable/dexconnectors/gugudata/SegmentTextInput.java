// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gugudata;

import com.fasterxml.jackson.annotation.*;

/** Input to the segmentText query. */
public final class SegmentTextInput {
    /** Nonblank text of at most 2000 UTF-16 code units. */
    public final String text;

    /** Construct the SegmentTextInput wire value. */
    @JsonCreator
    public SegmentTextInput(@JsonProperty("text") String text) {
        this.text = text == null ? "" : text;
    }
}
