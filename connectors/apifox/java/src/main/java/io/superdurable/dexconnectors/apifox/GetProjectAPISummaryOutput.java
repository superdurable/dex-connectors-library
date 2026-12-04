// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.apifox;

import com.fasterxml.jackson.annotation.*;

/** Summary of the exported OpenAPI document. */
public final class GetProjectAPISummaryOutput {
    /** OpenAPI info title, up to 256 UTF-8 bytes. */
    public final String title;

    /** OpenAPI info version, up to 64 UTF-8 bytes. */
    public final String version;

    /** Number of HTTP method entries across all paths. */
    public final int endpointCount;

    /** Restore a public project summary from Dex. */
    @JsonCreator
    public GetProjectAPISummaryOutput(
            @JsonProperty("title") String title,
            @JsonProperty("version") String version,
            @JsonProperty("endpointCount") int endpointCount) {
        this.title = title;
        this.version = version;
        this.endpointCount = endpointCount;
    }
}
