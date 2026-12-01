// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;

import java.util.*;

/** Create or update one person by email or one organization by name. */
public final class UpsertObjectInput {
    /** Pipedrive object type, persons or organizations. */
    public final String objectType;

    /** Identity field, email for persons or name for organizations. */
    public final String idProperty;

    /** Plain email address or exact organization name, matched without regard to case. */
    public final String idValue;

    /** Standard JSON fields to set, excluding the identity field; persons require a name. */
    public final Map<String, JsonNode> fields;

    /** Custom JSON fields keyed by their provider identity. */
    public final Map<String, JsonNode> customFields;

    /** Construct the identity and field selection used by the upsert. */
    @JsonCreator
    public UpsertObjectInput(
            @JsonProperty("objectType") String objectType,
            @JsonProperty("idProperty") String idProperty,
            @JsonProperty("idValue") String idValue,
            @JsonProperty("fields") Map<String, JsonNode> fields,
            @JsonProperty("customFields") Map<String, JsonNode> customFields) {
        this.objectType = objectType == null ? "" : objectType;
        this.idProperty = idProperty == null ? "" : idProperty;
        this.idValue = idValue == null ? "" : idValue;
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
