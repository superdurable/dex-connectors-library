// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.core.JsonParser;
import com.fasterxml.jackson.core.JsonToken;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectReader;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.io.IOException;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

final class IssueChangeCursor {
    static final long LOOKBACK_MS = 120_000;
    private static final int MAXIMUM_VERSIONS = 1000;
    private static final ObjectReader FIELD_READER =
            JiraClient.JSON.reader().without(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);

    String cloudId = "";
    String project = "";
    long updatedThrough;
    List<String> seenVersions = Collections.emptyList();
    String pageToken = "";
    long searchMinutes;
    long searchStartedAt;
    long searchFloor;

    static IssueChangeCursor decode(String token) throws IssueChangeFetcher.InvalidCursor {
        IssueChangeCursor cursor = new IssueChangeCursor();
        try (JsonParser parser = JiraClient.JSON.getFactory().createParser(token)) {
            if (parser.nextToken() != JsonToken.START_OBJECT) throw new IssueChangeFetcher.InvalidCursor();
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String field = parser.currentName().toLowerCase(Locale.ROOT);
                parser.nextToken();
                JsonNode value = FIELD_READER.readTree(parser);
                // Go matches field names without case and leaves scalars unchanged when null.
                if (value.isNull() && !"seenversions".equals(field)) continue;
                switch (field) {
                    case "cloudid": cursor.cloudId = JiraIssueWire.text(value); break;
                    case "project": cursor.project = JiraIssueWire.text(value); break;
                    case "updatedthrough": cursor.updatedThrough = millis(value); break;
                    case "seenversions":
                        List<String> versions = new ArrayList<>();
                        for (JsonNode version : JiraIssueWire.array(value)) versions.add(JiraIssueWire.text(version));
                        cursor.seenVersions = versions;
                        break;
                    case "pagetoken": cursor.pageToken = JiraIssueWire.text(value); break;
                    case "searchminutes": cursor.searchMinutes = millis(value); break;
                    case "searchstartedat": cursor.searchStartedAt = millis(value); break;
                    case "searchfloor": cursor.searchFloor = millis(value); break;
                    default: break;
                }
            }
            if (parser.currentToken() != JsonToken.END_OBJECT || parser.nextToken() != null
                    || cursor.cloudId.isEmpty() || cursor.updatedThrough <= 0
                    || !cursor.pageToken.isEmpty()
                        && (cursor.searchMinutes < 1 || cursor.searchStartedAt <= 0 || cursor.searchFloor <= 0)) {
                throw new IssueChangeFetcher.InvalidCursor();
            }
            return cursor;
        } catch (IOException | IllegalArgumentException invalid) {
            throw new IssueChangeFetcher.InvalidCursor();
        }
    }

    String encode() {
        return toWire().toString().replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
                .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029");
    }

    ObjectNode toWire() {
        ObjectNode wire = JiraClient.JSON.createObjectNode().put("cloudId", cloudId);
        if (!project.isEmpty()) wire.put("project", project);
        wire.put("updatedThrough", updatedThrough);
        if (!seenVersions.isEmpty()) wire.set("seenVersions", JiraClient.JSON.valueToTree(seenVersions));
        if (!pageToken.isEmpty()) wire.put("pageToken", pageToken);
        if (searchMinutes != 0) wire.put("searchMinutes", searchMinutes);
        if (searchStartedAt != 0) wire.put("searchStartedAt", searchStartedAt);
        if (searchFloor != 0) wire.put("searchFloor", searchFloor);
        return wire;
    }

    static List<String> recentVersions(List<String> previous, List<IssueVersion> delivered, long updatedThrough) {
        long threshold = updatedThrough - LOOKBACK_MS;
        Map<String, Long> versions = new HashMap<>();
        for (String key : previous) {
            int separator = key.lastIndexOf('@');
            if (separator < 1) continue;
            try {
                long millis = Long.parseLong(key.substring(separator + 1));
                if (millis >= threshold) versions.put(key, millis);
            } catch (NumberFormatException invalid) {
                // Ignore a malformed old version. Its refetch will retain the same event ID.
            }
        }
        for (IssueVersion version : delivered) {
            if (version.updated >= threshold) versions.put(version.key(), version.updated);
        }
        List<String> keys = new ArrayList<>(versions.keySet());
        keys.sort(Comparator.<String, Long>comparing(versions::get).reversed().thenComparing(Comparator.naturalOrder()));
        if (keys.size() > MAXIMUM_VERSIONS) keys.subList(MAXIMUM_VERSIONS, keys.size()).clear();
        Collections.sort(keys);
        return keys;
    }

    private static long millis(JsonNode value) {
        if (!value.isIntegralNumber() || !value.canConvertToLong()) throw new IllegalArgumentException("Invalid Jira time");
        return value.longValue();
    }

    static final class IssueVersion {
        final String id;
        final long updated;

        IssueVersion(String id, long updated) {
            this.id = id;
            this.updated = updated;
        }

        String key() {
            return id + "@" + updated;
        }
    }
}
