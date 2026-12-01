// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wecom;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.core.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Accepted WeCom application message and the recipients WeCom skipped. */
public final class SentApplicationMessage {
    /** WeCom message ID, or empty when absent. */
    public final String messageId;

    /** Requested users that WeCom could not reach. */
    public final List<String> invalidUserIds;

    /** Requested departments outside the application's visible range. */
    public final List<String> invalidDepartmentIds;

    /** Requested tags outside the application's visible range. */
    public final List<String> invalidTagIds;

    /** Recipients without the required WeCom license. */
    public final List<String> unlicensedUserIds;

    /** Restore an acknowledgement from Dex. */
    @JsonCreator
    public SentApplicationMessage(
            @JsonProperty("messageId") String id,
            @JsonProperty("invalidUserIds") List<String> users,
            @JsonProperty("invalidDepartmentIds") List<String> departments,
            @JsonProperty("invalidTagIds") List<String> tags,
            @JsonProperty("unlicensedUserIds") List<String> unlicensed) {
        messageId = id;
        invalidUserIds = users;
        invalidDepartmentIds = departments;
        invalidTagIds = tags;
        unlicensedUserIds = unlicensed;
    }

    static SentApplicationMessage restored(String id) {
        return new SentApplicationMessage(
                id,
                Collections.emptyList(),
                Collections.emptyList(),
                Collections.emptyList(),
                Collections.emptyList());
    }

    static SentApplicationMessage decode(byte[] bytes, String token, String secret)
            throws IOException {
        Map<String, String> fields = new HashMap<>();
        try (JsonParser parser =
                WeComClient.JSON.createParser(new String(bytes, StandardCharsets.UTF_8))) {
            if (parser.nextToken() != JsonToken.START_OBJECT)
                throw new IOException("Invalid accepted response");
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String key = parser.currentName().toLowerCase(Locale.ROOT);
                JsonToken type = parser.nextToken();
                if (!Arrays.asList(
                                "msgid",
                                "invaliduser",
                                "invalidparty",
                                "invalidtag",
                                "unlicenseduser")
                        .contains(key)) {
                    parser.skipChildren();
                    continue;
                }
                if (type == JsonToken.VALUE_NULL) continue;
                if (type != JsonToken.VALUE_STRING) throw new IOException("Invalid accepted field");
                String value = parser.getText();
                if (value.contains(token) || value.contains(secret))
                    throw new IOException("Invalid accepted field");
                fields.put(key, value);
            }
        }
        return new SentApplicationMessage(
                fields.getOrDefault("msgid", ""),
                ids(fields.get("invaliduser")),
                ids(fields.get("invalidparty")),
                ids(fields.get("invalidtag")),
                ids(fields.get("unlicenseduser")));
    }

    private static List<String> ids(String wire) {
        List<String> values = new ArrayList<>();
        if (wire != null) for (String id : wire.split("\\|")) if (!id.isEmpty()) values.add(id);
        return values;
    }
}
