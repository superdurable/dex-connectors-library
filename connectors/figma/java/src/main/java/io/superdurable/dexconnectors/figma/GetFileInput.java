// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.figma;

import com.fasterxml.jackson.annotation.*;

/** Input for the GetFile query. */
public final class GetFileInput {
    /** Key from a Figma file or branch URL. */
    public final String fileKey;

    /** Construct the GetFileInput value used by Dex Flows. */
    @JsonCreator
    public GetFileInput(@JsonProperty("fileKey") String fileKey) {
        this.fileKey = fileKey;
    }
}
