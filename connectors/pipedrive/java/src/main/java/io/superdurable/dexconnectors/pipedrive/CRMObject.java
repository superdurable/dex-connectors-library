// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;

import java.util.*;

/** Typed CRMObject for Pipedrive CRM. */
public final class CRMObject {
    /** Pipedrive object type. */
    public final String objectType;

    /** Positive decimal record ID. */
    public final String id;

    /** Person or organization name, or deal title. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String name;

    /** Owner user ID. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String ownerId;

    /** Linked organization ID. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String organizationId;

    /** Linked person ID. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String personId;

    /** Deal pipeline ID. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String pipelineId;

    /** Deal stage ID. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String stageId;

    /** Provider deal status. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String status;

    /** Person email addresses, with primary addresses first. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> emails;

    /** UTC creation time in RFC 3339 when known. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String addTime;

    /** UTC last update in RFC 3339 when known. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String updateTime;

    /** Whether this is a search summary. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isPartial;

    /** Exact standard JSON field values. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final Map<String, JsonNode> fields;

    /** Exact custom JSON field values keyed by provider identity. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final Map<String, JsonNode> customFields;

    /** Construct a CRMObject with blank optional values. */
    @JsonCreator
    public CRMObject(
            @JsonProperty("objectType") String objectType,
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("ownerId") String ownerId,
            @JsonProperty("organizationId") String organizationId,
            @JsonProperty("personId") String personId,
            @JsonProperty("pipelineId") String pipelineId,
            @JsonProperty("stageId") String stageId,
            @JsonProperty("status") String status,
            @JsonProperty("emails") List<String> emails,
            @JsonProperty("addTime") String addTime,
            @JsonProperty("updateTime") String updateTime,
            @JsonProperty("isPartial") boolean isPartial,
            @JsonProperty("fields") Map<String, JsonNode> fields,
            @JsonProperty("customFields") Map<String, JsonNode> customFields) {
        this.objectType = objectType == null ? "" : objectType;
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
        this.ownerId = ownerId == null ? "" : ownerId;
        this.organizationId = organizationId == null ? "" : organizationId;
        this.personId = personId == null ? "" : personId;
        this.pipelineId = pipelineId == null ? "" : pipelineId;
        this.stageId = stageId == null ? "" : stageId;
        this.status = status == null ? "" : status;
        this.emails =
                emails == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(emails));
        this.addTime = addTime == null ? "" : addTime;
        this.updateTime = updateTime == null ? "" : updateTime;
        this.isPartial = isPartial;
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
