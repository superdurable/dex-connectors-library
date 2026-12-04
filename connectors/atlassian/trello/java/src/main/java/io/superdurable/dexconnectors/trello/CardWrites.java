// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import static io.superdurable.dexconnectors.trello.CardRecords.*;
import static io.superdurable.dexconnectors.trello.TrelloClient.JSON;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

import java.time.DateTimeException;
import java.time.format.DateTimeFormatter;
import java.time.format.DateTimeFormatterBuilder;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;

final class CardWrites {
    private static final DateTimeFormatter MILLISECONDS =
            new DateTimeFormatterBuilder().appendInstant(3).toFormatter();

    private CardWrites() {}

    static final class Create extends LimitedCardWrite<CreateCardInput, CreateCardOutput> {
        Create(TrelloClient client) {
            super(client, "createCard", "created", "providerRejected");
        }

        @Override
        CreateCardOutput echo(CreateCardInput input) {
            return new CreateCardOutput(
                    "",
                    input == null ? "" : trimSpace(input.name),
                    input == null ? "" : trimSpace(input.listId),
                    "",
                    "",
                    "",
                    "");
        }

        @Override
        String resourceId(CreateCardOutput echo) {
            return "";
        }

        @Override
        String path(CreateCardOutput echo) {
            return "/cards";
        }

        @Override
        JsonNode payload(CreateCardInput input, CreateCardOutput echo) {
            requiredId(echo.listId);
            validateText(echo.name, true, false);
            validateText(input.description, false, true);
            ObjectNode fields =
                    JSON.createObjectNode().put("idList", echo.listId).put("name", echo.name);
            if (!trimSpace(input.description).isEmpty()) fields.put("desc", input.description);
            if (input.due != null) fields.put("due", formatTime(input.due));
            if (!input.labelIds.isEmpty())
                fields.put("idLabels", String.join(",", validatedIds(input.labelIds)));
            if (!input.memberIds.isEmpty())
                fields.put("idMembers", String.join(",", validatedIds(input.memberIds)));
            setPosition(fields, input.position);
            return fields;
        }

        @Override
        CreateCardOutput decode(JsonNode body, CreateCardOutput echo, String createdId) {
            String board = text(body, "idBoard");
            String link = text(body, "shortLink");
            return new CreateCardOutput(
                    createdId,
                    echo.name,
                    echo.listId,
                    validId(board) ? board : "",
                    SHORT_LINK.matcher(link).matches() ? link : "",
                    text(body, "url"),
                    text(body, "shortUrl"));
        }
    }

    static final class Comment extends LimitedCardWrite<AddCommentInput, AddCommentOutput> {
        Comment(TrelloClient client) {
            super(client, "addComment", "added", "notFound");
        }

        @Override
        AddCommentOutput echo(AddCommentInput input) {
            return new AddCommentOutput(input == null ? "" : trimSpace(input.cardId), "", "", null);
        }

        @Override
        String resourceId(AddCommentOutput echo) {
            return echo.cardId;
        }

        @Override
        String path(AddCommentOutput echo) {
            return "/cards/" + echo.cardId + "/actions/comments";
        }

        @Override
        JsonNode payload(AddCommentInput input, AddCommentOutput echo) {
            requiredId(echo.cardId);
            validateText(input.text, true, true);
            return JSON.createObjectNode().put("text", input.text);
        }

        @Override
        AddCommentOutput decode(JsonNode body, AddCommentOutput echo, String createdId) {
            String member = text(body, "idMemberCreator");
            String date = text(body, "date");
            Rfc3339NanoTimestamp createdAt = null;
            if (!date.isEmpty()) {
                try {
                    createdAt =
                            Rfc3339NanoTimestamp.fromInstant(
                                    instant(Rfc3339NanoTimestamp.fromWire(date)));
                } catch (DateTimeException | IllegalArgumentException invalid) {
                    // The accepted comment remains valid without its timestamp.
                }
            }
            return new AddCommentOutput(
                    echo.cardId, createdId, validId(member) ? member : "", createdAt);
        }
    }

    static String formatTime(Rfc3339NanoTimestamp date) {
        return MILLISECONDS.format(instant(date));
    }

    static void setPosition(ObjectNode fields, String input) {
        String value = trimSpace(input);
        if (value.isEmpty()) return;
        if ("top".equals(value) || "bottom".equals(value)) {
            fields.put("pos", value);
            return;
        }
        double position = parsePosition(value);
        if (!Double.isFinite(position) || position <= 0)
            throw new IllegalArgumentException("Invalid card position");
        if (position == Math.rint(position) && position <= (1L << 53))
            fields.put("pos", (long) position);
        else fields.put("pos", position);
    }

    private static double parsePosition(String value) {
        int numberStart = value.startsWith("+") || value.startsWith("-") ? 1 : 0;
        boolean isHex = value.regionMatches(true, numberStart, "0x", 0, 2);
        int radix = isHex ? 16 : 10;
        for (int index = numberStart; index < value.length(); index++) {
            char character = value.charAt(index);
            if (isHex && (character == 'p' || character == 'P')) radix = 10;
            if (character == '_') {
                boolean afterHexPrefix = isHex && index == numberStart + 2;
                if (index == numberStart
                        || index + 1 >= value.length()
                        || (!afterHexPrefix && Character.digit(value.charAt(index - 1), radix) < 0)
                        || Character.digit(value.charAt(index + 1), radix) < 0) {
                    throw new IllegalArgumentException("Invalid card position");
                }
            } else if (character <= ' ') {
                throw new IllegalArgumentException("Invalid card position");
            }
        }
        char last = value.charAt(value.length() - 1);
        if (last == 'd' || last == 'D' || last == 'f' || last == 'F')
            throw new IllegalArgumentException("Invalid card position");
        return Double.parseDouble(value.replace("_", ""));
    }

    static List<String> validatedIds(List<String> values) {
        if (values.size() > MAXIMUM_IDS)
            throw new IllegalArgumentException("Trello accepts up to 50 IDs");
        List<String> ids = new ArrayList<>();
        Set<String> seen = new HashSet<>();
        for (String value : values) {
            if (value == null) throw new IllegalArgumentException("Trello IDs must be strings");
            String id = requiredId(trimSpace(value));
            if (!seen.add(id.toLowerCase(Locale.ROOT)))
                throw new IllegalArgumentException("Trello IDs must be distinct");
            ids.add(id);
        }
        return ids;
    }

    static String trimSpace(String text) {
        int start = 0;
        int end = text.length();
        while (start < end && isSpace(text.codePointAt(start)))
            start += Character.charCount(text.codePointAt(start));
        while (end > start && isSpace(text.codePointBefore(end)))
            end -= Character.charCount(text.codePointBefore(end));
        return text.substring(start, end);
    }

    private static boolean isSpace(int codepoint) {
        return Character.isSpaceChar(codepoint)
                || (codepoint >= '\t' && codepoint <= '\r')
                || codepoint == 0x85;
    }

    private static void validateText(String value, boolean isRequired, boolean allowsMultiline) {
        if ((isRequired && trimSpace(value).isEmpty())
                || value.codePointCount(0, value.length()) > MAXIMUM_TEXT
                || value.codePoints()
                        .anyMatch(codepoint -> invalidTextCodepoint(codepoint, allowsMultiline))) {
            throw new IllegalArgumentException("Invalid Trello plain text");
        }
    }

    private static boolean invalidTextCodepoint(int codepoint, boolean allowsMultiline) {
        if (codepoint >= 0xd800 && codepoint <= 0xdfff || codepoint == 0x7f) return true;
        return codepoint < ' '
                && !(allowsMultiline
                        && (codepoint == '\t' || codepoint == '\r' || codepoint == '\n'));
    }
}
