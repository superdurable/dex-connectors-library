// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fxiaoke;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** Metadata for the CRM objects visible to the configured employee. */
public final class ListObjectMetadataOutput {
    /**
     * Provider-ordered object descriptions. Empty for a successful query with no visible objects.
     */
    public final List<ObjectMetadata> objects;

    /** Construct the result from its provider-ordered objects. */
    @JsonCreator
    public ListObjectMetadataOutput(@JsonProperty("objects") List<ObjectMetadata> objects) {
        this.objects = objects;
    }
}
