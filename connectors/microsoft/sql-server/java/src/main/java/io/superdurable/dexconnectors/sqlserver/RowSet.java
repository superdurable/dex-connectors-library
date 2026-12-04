// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sqlserver;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.annotation.JsonDeserialize;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;

/** Column metadata and a bounded collection of rows. */
public final class RowSet {
    /** Columns in the order reported by SQL Server. */
    public final List<Column> columns;
    /** Row values keyed by column alias or name. */
    public final List<Map<String, JsonNode>> rows;
    /** True when more rows or bytes were available beyond the configured limit. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean truncated;

    /**
     * Build a bounded read result.
     * @param columns metadata in statement order
     * @param rows decoded result rows
     * @param truncated whether a row or byte bound was reached
     */
    @JsonCreator
    public RowSet(@JsonProperty("columns") List<Column> columns,
            @JsonProperty("rows") @JsonDeserialize(using = ExactJson.Rows.class) List<Map<String, JsonNode>> rows,
            @JsonProperty("truncated") boolean truncated) {
        this.columns = Collections.unmodifiableList(new ArrayList<>(columns));
        this.rows = Collections.unmodifiableList(new ArrayList<>(rows));
        this.truncated = truncated;
    }

    /** SQL Server field name and type metadata. */
    public static final class Column {
        /** Field alias or column name. */
        public final String name;
        /** SQL Server wire type name. */
        public final String typeName;

        /**
         * Create the metadata for a reported result column.
         * @param name reported field alias or name
         * @param typeName SQL Server wire type name
         */
        @JsonCreator
        public Column(@JsonProperty("name") String name, @JsonProperty("typeName") String typeName) {
            this.name = name;
            this.typeName = typeName == null ? "" : typeName;
        }
    }
}
