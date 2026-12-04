// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.figma;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** Input for the GetFileNodes query. */
public final class GetFileNodesInput {
    /** Key from a Figma file or branch URL. */
    public final String fileKey;

    /** One to 100 node IDs in the form 1:2. */
    public final List<String> nodeIds;

    /** Construct the GetFileNodesInput value used by Dex Flows. */
    @JsonCreator
    public GetFileNodesInput(
            @JsonProperty("fileKey") String fileKey,
            @JsonProperty("nodeIds") List<String> nodeIds) {
        this.fileKey = fileKey;
        this.nodeIds = nodeIds;
    }
}
