// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.ucloud;

import com.fasterxml.jackson.annotation.JsonValue;

import java.util.Collections;
import java.util.Map;

/** Request the configured app’s region list. */
public final class GetRegionInput {
    @JsonValue
    private Map<String, Object> fields() {
        return Collections.emptyMap();
    }
}
