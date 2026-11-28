// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.clickhouse;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ListDatabasesInput requests the first bounded metadata page. */
@com.fasterxml.jackson.databind.annotation.JsonSerialize
public final class ListDatabasesInput {
    /** Construct the ListDatabasesInput wire value. */
    @JsonCreator
    public ListDatabasesInput() {}
}
