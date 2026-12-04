// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

import java.time.Instant;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Pattern;

final class CardRecords {
    static final Pattern ID = Pattern.compile("[0-9a-fA-F]{24}");
    static final Pattern SHORT_LINK = Pattern.compile("[0-9a-zA-Z]{8}");
    static final int MAXIMUM_TEXT = 16_384;
    static final int MAXIMUM_IDS = 50;
    static final Card EMPTY =
            new Card(
                    "", "", "", "", false, "", "", "", false, null, false, null, null, null, false,
                    null, null, 0, "", "", null);
    static final String SUMMARY_FIELDS =
            "id,shortLink,name,idBoard,idList,closed,due,dueComplete,start,idLabels,labels,idMembers,pos,url,shortUrl,dateLastActivity";

    private CardRecords() {}

    static Card decodeCard(JsonNode document, boolean includeDetails) {
        requireObject(document);
        String id = requiredId(text(document, "id"));
        String board = requiredId(text(document, "idBoard"));
        String list = requiredId(text(document, "idList"));
        String name = text(document, "name");
        String shortLink = text(document, "shortLink");
        String description = text(document, "desc");
        boolean isTruncated =
                includeDetails
                        && description.codePointCount(0, description.length()) > MAXIMUM_TEXT;
        if (isTruncated)
            description = description.substring(0, description.offsetByCodePoints(0, MAXIMUM_TEXT));
        JsonNode listInfo = document.path("list");
        String listName = "";
        if (!isAbsent(listInfo)) {
            requireObject(listInfo);
            String returnedName = text(listInfo, "name");
            if (includeDetails && list.equals(text(listInfo, "id"))) listName = returnedName;
        }

        List<String> memberIds = new ArrayList<>();
        for (JsonNode member : array(document, "idMembers")) {
            String memberId = text(member);
            if (memberIds.size() < MAXIMUM_IDS && validId(memberId)) memberIds.add(memberId);
        }
        List<MemberReference> members = new ArrayList<>();
        for (JsonNode member : array(document, "members")) {
            if (member.isNull()) continue;
            requireObject(member);
            MemberReference reference = member(member);
            if (includeDetails && members.size() < MAXIMUM_IDS && validId(reference.id))
                members.add(reference);
        }
        DecodedLabels labels = new DecodedLabels();
        labels.add(array(document, "idLabels"));
        labels.add(array(document, "labels"));
        JsonNode position = document.path("pos");
        if (!isAbsent(position)
                && (!position.isNumber() || !Double.isFinite(position.doubleValue()))) {
            throw new IllegalArgumentException("Invalid Trello card position");
        }
        return new Card(
                id,
                SHORT_LINK.matcher(shortLink).matches() ? shortLink : "",
                name,
                includeDetails ? description : "",
                isTruncated,
                board,
                list,
                listName,
                bool(document, "closed"),
                time(document, "due"),
                bool(document, "dueComplete"),
                time(document, "start"),
                labels.ids,
                labels.views,
                labels.seen.size() > MAXIMUM_IDS,
                memberIds,
                members,
                position.asDouble(),
                text(document, "url"),
                text(document, "shortUrl"),
                time(document, "dateLastActivity"));
    }

    static MemberReference member(JsonNode node) {
        return new MemberReference(
                text(node, "id"), text(node, "fullName"), text(node, "username"));
    }

    static boolean validId(String value) {
        return ID.matcher(value).matches();
    }

    static String requiredId(String value) {
        if (!validId(value))
            throw new IllegalArgumentException("Expected a 24-character Trello ID");
        return value;
    }

    static String text(JsonNode node, String field) {
        return text(node.path(field));
    }

    static String text(JsonNode value) {
        if (isAbsent(value)) return "";
        if (!value.isTextual()) throw new IllegalArgumentException("Invalid Trello text field");
        return value.textValue();
    }

    static boolean bool(JsonNode node, String field) {
        JsonNode value = node.path(field);
        if (isAbsent(value)) return false;
        if (!value.isBoolean()) throw new IllegalArgumentException("Invalid Trello boolean");
        return value.booleanValue();
    }

    static JsonNode array(JsonNode node, String field) {
        JsonNode value = node.path(field);
        if (!isAbsent(value) && !value.isArray())
            throw new IllegalArgumentException("Invalid Trello array");
        return value;
    }

    static boolean isAbsent(JsonNode node) {
        return node.isMissingNode() || node.isNull();
    }

    static void requireObject(JsonNode value) {
        if (value == null || !value.isObject())
            throw new IllegalArgumentException("Expected a Trello object");
    }

    static Rfc3339NanoTimestamp time(JsonNode node, String field) {
        String value = text(node, field);
        return value.isEmpty()
                ? null
                : Rfc3339NanoTimestamp.fromInstant(instant(Rfc3339NanoTimestamp.fromWire(value)));
    }

    static Instant instant(Rfc3339NanoTimestamp date) {
        if (date == null) return null;
        String timestamp = date.toWire();
        if (timestamp.endsWith("Z")) return Instant.parse(timestamp);
        int offsetIndex = timestamp.length() - 6;
        String offset = timestamp.substring(offsetIndex);
        int offsetSeconds =
                Integer.parseInt(offset.substring(1, 3)) * 3600
                        + Integer.parseInt(offset.substring(4, 6)) * 60;
        if (offset.charAt(0) == '-') offsetSeconds = -offsetSeconds;
        return Instant.parse(timestamp.substring(0, offsetIndex) + "Z").minusSeconds(offsetSeconds);
    }

    private static final class DecodedLabels {
        final Set<String> seen = new HashSet<>();
        final Set<String> viewed = new HashSet<>();
        final List<String> ids = new ArrayList<>();
        final List<Label> views = new ArrayList<>();

        void add(JsonNode entries) {
            for (JsonNode entry : entries) {
                try {
                    String id = entry.isObject() ? text(entry, "id") : text(entry);
                    if (!validId(id)) continue;
                    String key = id.toLowerCase(Locale.ROOT);
                    if (entry.isObject() && views.size() < MAXIMUM_IDS) {
                        Label view = new Label(id, text(entry, "name"), text(entry, "color"));
                        if (viewed.add(key)) views.add(view);
                    }
                    if (seen.add(key) && ids.size() < MAXIMUM_IDS) ids.add(id);
                } catch (IllegalArgumentException invalid) {
                    // Unreadable label entries do not invalidate the card.
                }
            }
        }
    }
}
