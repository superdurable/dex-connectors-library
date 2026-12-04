// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.doc2x;

import com.fasterxml.jackson.annotation.*;

/** Public state of a Doc2X PDF parsing task. */
public final class GetParseStatusOutput {
    /** Current processing, failed or success state. */
    public final String status;

    /** Completion percentage in the inclusive range 0–100. Missing progress defaults to zero. */
    public final int progress;

    /** Restore the filtered parse status returned to the Flow. */
    @JsonCreator
    public GetParseStatusOutput(
            @JsonProperty("status") String status, @JsonProperty("progress") int progress) {
        this.status = status;
        this.progress = progress;
    }
}
