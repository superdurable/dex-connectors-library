// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mingdao;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/** Metadata returned by listWorksheets. */
public final class ListWorksheetsOutput {
    /** worksheets are the worksheets visible to the application's authorization key. */
    public final List<Worksheet> worksheets;

    /** Restore ListWorksheetsOutput from Dex wire fields. */
    @JsonCreator
    public ListWorksheetsOutput(@JsonProperty("worksheets") List<Worksheet> worksheets) {
        this.worksheets = worksheets;
    }

    /** Public metadata for one worksheet. */
    public static final class Worksheet {
        /** id is the stable worksheet ID. */
        public final String id;

        /** name is the worksheet display name. */
        public final String name;

        /** Restore Worksheet from Dex wire fields. */
        @JsonCreator
        public Worksheet(@JsonProperty("id") String id, @JsonProperty("name") String name) {
            this.id = id == null ? "" : id;
            this.name = name == null ? "" : name;
        }
    }
}
