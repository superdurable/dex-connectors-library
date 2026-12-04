// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.figma;

import com.fasterxml.jackson.annotation.*;

/** Input for the GetFileComments query. */
public final class GetFileCommentsInput {
    /** Key of the file whose comments to read. */
    public final String fileKey;

    /** Construct the GetFileCommentsInput value used by Dex Flows. */
    @JsonCreator
    public GetFileCommentsInput(@JsonProperty("fileKey") String fileKey) {
        this.fileKey = fileKey;
    }
}
