// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Find records matching all conditions in one Zoho CRM module. */
public final class FindRecordsInput {
    /** Module API name. */
    public final String module;
    /** One to 50 field API names or lookup paths. */
    public final List<String> fields;
    /** One to ten search conditions. */
    public final List<RecordCondition> conditions;
    /** Optional explicit sort. Null sorts by ID. */
    public final RecordSort sort;
    /** Page size from 1 to 200, or zero for 10. */
    public final int limit;
    /** Number of matching records to skip. */
    public final int offset;

    /**
     * Construct the query input.
     *
     * @param module Module API name.
     * @param fields One to 50 field API names or lookup paths.
     * @param conditions One to ten search conditions.
     * @param sort Optional explicit sort. Null sorts by ID.
     * @param limit Page size from 1 to 200, or zero for 10.
     * @param offset Number of matching records to skip.
     */
    @JsonCreator
    public FindRecordsInput(
            @JsonProperty("module") String module,
            @JsonProperty("fields") List<String> fields,
            @JsonProperty("conditions") List<RecordCondition> conditions,
            @JsonProperty("sort") RecordSort sort,
            @JsonProperty("limit") int limit,
            @JsonProperty("offset") int offset) {
        this.module = module == null ? "" : module;
        this.fields = fields == null ? Collections.emptyList()
                : Collections.unmodifiableList(new ArrayList<>(fields));
        this.conditions = conditions == null ? Collections.emptyList()
                : Collections.unmodifiableList(new ArrayList<>(conditions));
        this.sort = sort;
        this.limit = limit;
        this.offset = offset;
    }
}
