// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qince;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/** The authorized department directory. */
public final class ListDepartmentsOutput {
    /** Departments in provider order. */
    public final List<Department> departments;

    /** Restore a department page returned by Dex. */
    @JsonCreator
    public ListDepartmentsOutput(@JsonProperty("departments") List<Department> departments) {
        this.departments =
                java.util.Collections.unmodifiableList(new java.util.ArrayList<>(departments));
    }

    /** Public metadata for one department. */
    public static final class Department {
        /** Department identifier. */
        public final String id;

        /** Department display name. */
        public final String name;

        /** Provider department code. */
        public final String code;

        /** Whether the department is active. */
        public final boolean active;

        /** Restore department metadata from a Dex result. */
        @JsonCreator
        public Department(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("code") String code,
                @JsonProperty("active") boolean active) {
            this.id = id;
            this.name = name;
            this.code = code;
            this.active = active;
        }
    }
}
