// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.figma;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.annotation.JsonDeserialize;

/** One selected Figma document node. */
public final class FileNode {
    /** Selected document subtree. */
    public final JsonNode document;

    /** Construct the FileNode value used by Dex Flows. */
    @JsonCreator
    public FileNode(
            @JsonProperty("document") @JsonDeserialize(using = FigmaDocumentReader.class)
                    JsonNode document) {
        this.document = document;
    }
}
