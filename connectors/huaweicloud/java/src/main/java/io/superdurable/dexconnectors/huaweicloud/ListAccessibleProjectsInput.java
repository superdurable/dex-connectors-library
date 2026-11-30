// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.huaweicloud;

import com.fasterxml.jackson.annotation.JsonValue;

import java.util.Collections;
import java.util.Map;

/** Request the connected IAM user's projects. */
public final class ListAccessibleProjectsInput {
    @JsonValue
    private Map<String, Object> fields() {
        return Collections.emptyMap();
    }
}
