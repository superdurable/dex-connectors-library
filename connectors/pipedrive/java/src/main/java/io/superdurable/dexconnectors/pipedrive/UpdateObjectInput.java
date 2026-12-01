// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;

import java.util.*;

/** Set fields on a person, organization, or deal. */
public final class UpdateObjectInput {
    /** Pipedrive object type, persons, organizations, or deals. */
    public final String objectType;

    /** Positive decimal record ID. */
    public final String objectId;

    /** Standard field names and JSON values. JSON null clears a value when allowed. */
    public final Map<String, JsonNode> fields;

    /** Custom field keys and JSON values. JSON null clears a value when allowed. */
    public final Map<String, JsonNode> customFields;

    /** Construct an immutable field selection. */
    @JsonCreator
    public UpdateObjectInput(
            @JsonProperty("objectType") String objectType,
            @JsonProperty("objectId") String objectId,
            @JsonProperty("fields") Map<String, JsonNode> fields,
            @JsonProperty("customFields") Map<String, JsonNode> customFields) {
        this.objectType = objectType == null ? "" : objectType;
        this.objectId = objectId == null ? "" : objectId;
        this.fields =
                fields == null
                        ? Collections.emptyMap()
                        : Collections.unmodifiableMap(new LinkedHashMap<>(fields));
        this.customFields =
                customFields == null
                        ? Collections.emptyMap()
                        : Collections.unmodifiableMap(new LinkedHashMap<>(customFields));
    }
}
