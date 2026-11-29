// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.figma;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.annotation.JsonDeserialize;

/** Metadata and document tree for a Figma file. */
public final class File {
    /** File display name. */
    public final String name;

    /** Provider timestamp, or empty when absent. */
    public final String lastModified;

    /** Complete file document, or null on failure. */
    public final JsonNode document;

    /** Construct the File value used by Dex Flows. */
    @JsonCreator
    public File(
            @JsonProperty("name") String name,
            @JsonProperty("lastModified") String lastModified,
            @JsonProperty("document") @JsonDeserialize(using = FigmaDocumentReader.class)
                    JsonNode document) {
        this.name = name;
        this.lastModified = lastModified;
        this.document = document;
    }
}
