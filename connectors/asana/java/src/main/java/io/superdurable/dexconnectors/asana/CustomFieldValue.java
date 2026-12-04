// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/**
 * CustomFieldValue is one custom field's value on a task. DisplayValue is Asana's text rendering
 * for every field type; the typed value is set for text, number, enum, and multi-enum fields.
 */
public final class CustomFieldValue {
    /** ID is the custom field's gid. */
    @JsonProperty("id")
    public final String id;

    /** Name is the custom field name. */
    @JsonProperty("name")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String name;

    /**
     * Type is Asana's resource_subtype, such as text, number, enum, multi_enum, date, or people.
     */
    @JsonProperty("type")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String type;

    /** DisplayValue is the value as Asana displays it, or empty for an unset field. */
    @JsonProperty("displayValue")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String displayValue;

    /** TextValue is a text field's value. */
    @JsonProperty("textValue")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final String textValue;

    /** NumberValue is a number field's value. */
    @JsonProperty("numberValue")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Double numberValue;

    /** EnumOption is an enum field's selected option. */
    @JsonProperty("enumOption")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final EnumOptionReference enumOption;

    /** MultiEnumOptions lists a multi-enum field's selected options. */
    @JsonProperty("multiEnumOptions")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<EnumOptionReference> multiEnumOptions;

    /** Construct CustomFieldValue from its wire fields. */
    @JsonCreator
    public CustomFieldValue(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("type") String type,
            @JsonProperty("displayValue") String displayValue,
            @JsonProperty("textValue") String textValue,
            @JsonProperty("numberValue") Double numberValue,
            @JsonProperty("enumOption") EnumOptionReference enumOption,
            @JsonProperty("multiEnumOptions") List<EnumOptionReference> multiEnumOptions) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
        this.type = type == null ? "" : type;
        this.displayValue = displayValue == null ? "" : displayValue;
        this.textValue = textValue;
        this.numberValue = numberValue;
        this.enumOption = enumOption;
        this.multiEnumOptions =
                multiEnumOptions == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(multiEnumOptions));
    }
}
