// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static io.superdurable.dexconnectors.resend.ResendClient.escape;

import java.util.Map;
import java.util.TreeMap;

final class ResourceQueryParameters {
    private ResourceQueryParameters() {}

    static Map<String, String> cursors(long limit, String after, String before) {
        if (limit < 0 || limit > 100 || (!after.isEmpty() && !before.isEmpty())) return null;
        Map<String, String> values = new TreeMap<>();
        if (limit != 0) values.put("limit", Long.toString(limit));
        values.put("after", after);
        values.put("before", before);
        return values;
    }

    static String append(String path, Map<String, String> values) {
        StringBuilder result = new StringBuilder(path);
        for (Map.Entry<String, String> entry : values.entrySet()) {
            if (entry.getValue().isEmpty()) continue;
            result.append(result.length() == path.length() ? "?" : "&")
                    .append(entry.getKey())
                    .append("=")
                    .append(escape(entry.getValue(), true));
        }
        return result.toString();
    }
}
