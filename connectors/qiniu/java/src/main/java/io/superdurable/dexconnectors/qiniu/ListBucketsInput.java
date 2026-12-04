// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qiniu;

import com.fasterxml.jackson.annotation.JsonValue;

import java.util.Collections;
import java.util.Map;

/** Request the bucket names owned by the signing account. */
public final class ListBucketsInput {
    @JsonValue
    private Map<String, Object> fields() {
        return Collections.emptyMap();
    }
}
