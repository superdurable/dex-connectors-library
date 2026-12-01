// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Field information in the provider’s original order. */
public final class ListModuleFieldsOutput {
    /** Module API name. */
    public final String module;
    /** Field metadata in provider order. */
    public final List<ModuleField> fields;

    /**
     * Construct this value from its record fields.
     *
     * @param module Module API name.
     * @param fields Field metadata in provider order.
     */
    @JsonCreator
    public ListModuleFieldsOutput(
            @JsonProperty("module") String module,
            @JsonProperty("fields") List<ModuleField> fields) {
        this.module = module == null ? "" : module;
        this.fields = fields == null ? Collections.emptyList()
                : Collections.unmodifiableList(new ArrayList<>(fields));
    }
}
