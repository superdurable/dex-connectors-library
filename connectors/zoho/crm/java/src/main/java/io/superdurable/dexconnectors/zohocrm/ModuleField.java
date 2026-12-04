// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Metadata for one field in a Zoho CRM module. */
public final class ModuleField {
    /** Name used in Zoho CRM API calls. */
    public final String apiName;
    /** Original display label. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String displayLabel;
    /** Provider field type. */
    public final String dataType;
    /** Whether the field was created by the organization. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isCustom;
    /** Whether the connected user can only read the field. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isReadOnly;
    /** Whether all new records require the field. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isSystemMandatory;
    /** Whether the field forbids duplicate values. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isUnique;
    /** Maximum field length, or zero when the provider omits it. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long length;
    /** Module targeted by a lookup field. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String lookupModule;
    /** Picklist options in provider order. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<PicklistValue> picklistValues;

    /**
     * Construct this value from its record fields.
     *
     * @param apiName Name used in Zoho CRM API calls.
     * @param displayLabel Original display label.
     * @param dataType Provider field type.
     * @param isCustom Whether the field was created by the organization.
     * @param isReadOnly Whether the connected user can only read the field.
     * @param isSystemMandatory Whether all new records require the field.
     * @param isUnique Whether the field forbids duplicate values.
     * @param length Maximum field length, or zero when the provider omits it.
     * @param lookupModule Module targeted by a lookup field.
     * @param picklistValues Picklist options in provider order.
     */
    @JsonCreator
    public ModuleField(
            @JsonProperty("apiName") String apiName,
            @JsonProperty("displayLabel") String displayLabel,
            @JsonProperty("dataType") String dataType,
            @JsonProperty("isCustom") boolean isCustom,
            @JsonProperty("isReadOnly") boolean isReadOnly,
            @JsonProperty("isSystemMandatory") boolean isSystemMandatory,
            @JsonProperty("isUnique") boolean isUnique,
            @JsonProperty("length") long length,
            @JsonProperty("lookupModule") String lookupModule,
            @JsonProperty("picklistValues") List<PicklistValue> picklistValues) {
        this.apiName = apiName == null ? "" : apiName;
        this.displayLabel = displayLabel == null ? "" : displayLabel;
        this.dataType = dataType == null ? "" : dataType;
        this.isCustom = isCustom;
        this.isReadOnly = isReadOnly;
        this.isSystemMandatory = isSystemMandatory;
        this.isUnique = isUnique;
        this.length = length;
        this.lookupModule = lookupModule == null ? "" : lookupModule;
        this.picklistValues = picklistValues == null ? Collections.emptyList()
                : Collections.unmodifiableList(new ArrayList<>(picklistValues));
    }
}
