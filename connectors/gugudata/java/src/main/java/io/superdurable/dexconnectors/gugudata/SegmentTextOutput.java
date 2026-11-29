// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gugudata;

import com.fasterxml.jackson.annotation.*;

/** Segment Chinese text into comma-separated words. */
public final class SegmentTextOutput {
    /** Segmented words in provider order. */
    public final String segmentedText;

    /** Restore the segmentText result from Dex wire fields. */
    @JsonCreator
    public SegmentTextOutput(@JsonProperty("segmentedText") String segmentedText) {
        this.segmentedText = segmentedText == null ? "" : segmentedText;
    }
}
