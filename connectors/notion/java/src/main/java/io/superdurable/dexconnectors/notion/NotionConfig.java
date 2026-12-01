// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import java.time.Duration;
import java.util.Iterator;
import java.util.Map;

/** Ordinary Notion connection settings, with the manifest defaults for an empty configuration. */
public final class NotionConfig {
    final String endpoint;
    final int maxResponseBytes;
    final Duration pollInterval;
    final int pollPageSize;

    /** Decode the optional endpoint, response byte limit, polling duration in nanoseconds and page size. */
    public NotionConfig(JsonNode settings) {
        String endpoint = "https://api.notion.com";
        int maxResponseBytes = 4 << 20;
        long pollInterval = Duration.ofSeconds(30).toNanos();
        int pollPageSize = 100;
        if (settings != null && !settings.isNull()) {
            if (!settings.isObject()) throw new IllegalArgumentException("Expected Notion connection settings");
            Iterator<Map.Entry<String, JsonNode>> entries = settings.fields();
            while (entries.hasNext()) {
                Map.Entry<String, JsonNode> entry = entries.next();
                JsonNode value = entry.getValue();
                if (value.isNull() || (value.isTextual() && value.textValue().isEmpty())) continue;
                switch (entry.getKey()) {
                    case "endpoint":
                        if (!value.isTextual()) throw new IllegalArgumentException("Invalid Notion endpoint");
                        endpoint = ProviderHttp.validateBaseUrl(value.textValue());
                        break;
                    case "maxResponseBytes":
                        maxResponseBytes = (int) count(value, Integer.MAX_VALUE, maxResponseBytes);
                        break;
                    case "pollInterval":
                        pollInterval = count(value, Long.MAX_VALUE, pollInterval);
                        if (pollInterval < Duration.ofSeconds(5).toNanos())
                            throw new IllegalArgumentException("Notion poll interval requires at least five seconds");
                        break;
                    case "pollPageSize":
                        pollPageSize = (int) count(value, 100, pollPageSize);
                        break;
                    default:
                        throw new IllegalArgumentException("Unexpected Notion configuration field");
                }
            }
        }
        this.endpoint = endpoint;
        this.maxResponseBytes = maxResponseBytes;
        this.pollInterval = Duration.ofNanos(pollInterval);
        this.pollPageSize = pollPageSize;
    }

    private static long count(JsonNode value, long maximum, long fallback) {
        if (!value.isIntegralNumber() || !value.canConvertToLong()
                || value.longValue() < 0 || value.longValue() > maximum)
            throw new IllegalArgumentException("Invalid Notion connection limit");
        return value.longValue() == 0 ? fallback : value.longValue();
    }
}
