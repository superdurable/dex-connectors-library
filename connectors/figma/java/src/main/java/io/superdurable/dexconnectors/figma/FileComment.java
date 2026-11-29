// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.figma;

import com.fasterxml.jackson.annotation.*;

/** The identity and text of one comment. */
public final class FileComment {
    /** Provider-assigned comment ID. */
    public final String id;

    /** Comment text. */
    public final String message;

    /** Construct the FileComment value used by Dex Flows. */
    @JsonCreator
    public FileComment(@JsonProperty("id") String id, @JsonProperty("message") String message) {
        this.id = id;
        this.message = message;
    }
}
