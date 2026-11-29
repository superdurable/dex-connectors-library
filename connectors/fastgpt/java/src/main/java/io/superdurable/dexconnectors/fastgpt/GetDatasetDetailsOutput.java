// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fastgpt;

import com.fasterxml.jackson.annotation.*;

/** Read metadata for a FastGPT knowledge base. */
public final class GetDatasetDetailsOutput {
    /** ID assigned to the knowledge base. */
    public final String id;

    /** Knowledge base title. */
    public final String name;

    /** Provider knowledge base type. */
    public final String type;

    /** Provider knowledge base status. */
    public final String status;

    /** Restore the getDatasetDetails result from Dex wire fields. */
    @JsonCreator
    public GetDatasetDetailsOutput(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("type") String type,
            @JsonProperty("status") String status) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
        this.type = type == null ? "" : type;
        this.status = status == null ? "" : status;
    }
}
