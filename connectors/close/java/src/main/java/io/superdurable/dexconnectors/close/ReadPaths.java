// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

final class ReadPaths {
    private ReadPaths() {}

    static String identifier(String value, String prefix) {
        if (value == null || !value.startsWith(prefix) || !value.matches("[A-Za-z0-9_-]{1,128}"))
            throw new IllegalArgumentException("Invalid Close record identifier");
        return value;
    }

    static String detail(String collection, String id, String prefix) {
        return collection + identifier(id, prefix) + "/";
    }

    static String page(String collection, String lead, long skip, long limit, long maximum) {
        if (skip < 0 || limit < 0 || limit > maximum)
            throw new IllegalArgumentException("Invalid Close page window");
        long size = limit == 0 ? 100 : limit;
        if (lead == null) return collection + "?_skip=" + skip + "&_limit=" + size;
        return collection
                + "?_limit="
                + size
                + "&_skip="
                + skip
                + (collection.equals("/task/") ? "&_type=lead" : "")
                + "&lead_id="
                + identifier(lead, "lead_");
    }
}
