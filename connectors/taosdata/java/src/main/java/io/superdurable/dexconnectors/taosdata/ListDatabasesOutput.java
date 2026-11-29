// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.taosdata;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** Database rows in provider order. */
public final class ListDatabasesOutput {
    /** Metadata for accessible databases. */
    public final List<DatabaseMetadata> databases;

    /** Restore the metadata returned by a query. */
    @JsonCreator
    public ListDatabasesOutput(@JsonProperty("databases") List<DatabaseMetadata> databases) {
        this.databases = databases;
    }
}
