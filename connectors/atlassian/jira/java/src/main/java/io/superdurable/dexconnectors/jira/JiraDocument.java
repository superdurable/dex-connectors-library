// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.nio.charset.StandardCharsets;
import java.util.regex.Pattern;

final class JiraDocument {
    private static final int MAXIMUM_CHARACTERS = 32767;
    private static final int MAXIMUM_DEPTH = 48;
    private static final Pattern PARAGRAPH_SEPARATOR = Pattern.compile("\n[ \t]*\n+");

    final String text;
    final boolean isTruncated;

    private JiraDocument(String text, boolean isTruncated) {
        this.text = text;
        this.isTruncated = isTruncated;
    }

    static JiraDocument empty() {
        return new JiraDocument("", false);
    }

    static JiraDocument read(JsonNode document) {
        if (JiraIssueWire.absent(document)) return empty();
        Writer writer = new Writer();
        if (document.isTextual()) {
            writer.write(document.textValue());
        } else {
            validateNode(document);
            writer.blocks(document.path("content"), "\n\n", 0);
            while (writer.text.length() > 0 && writer.text.charAt(writer.text.length() - 1) == '\n')
                writer.text.setLength(writer.text.length() - 1);
        }
        return new JiraDocument(writer.text.toString(), writer.isTruncated);
    }

    static ObjectNode fromPlainText(String text, String field, boolean required) {
        if (!StandardCharsets.UTF_8.newEncoder().canEncode(text))
            throw new IllegalArgumentException(field + " must be valid UTF-8");
        if (required && JiraIssueWire.trim(text).isEmpty())
            throw new IllegalArgumentException(field + " is required");
        if (text.codePointCount(0, text.length()) > MAXIMUM_CHARACTERS)
            throw new IllegalArgumentException(field + " cannot exceed 32767 characters");
        if (text.chars().anyMatch(character -> character < ' ' && character != '\r' && character != '\n' && character != '\t'))
            throw new IllegalArgumentException(field + " cannot contain control characters");
        ObjectNode document = JiraClient.JSON.createObjectNode().put("type", "doc").put("version", 1);
        ArrayNode paragraphs = document.putArray("content");
        String normalized = text.replace("\r\n", "\n").replace('\r', '\n').replaceAll("^\n+|\n+\\z", "");
        for (String paragraph : PARAGRAPH_SEPARATOR.split(normalized, -1)) {
            if (paragraph.isEmpty()) continue;
            ArrayNode nodes = paragraphs.addObject().put("type", "paragraph").putArray("content");
            String[] lines = paragraph.split("\n", -1);
            for (int offset = 0; offset < lines.length; offset++) {
                if (offset > 0) nodes.addObject().put("type", "hardBreak");
                if (!lines[offset].isEmpty()) nodes.addObject().put("type", "text").put("text", lines[offset]);
            }
        }
        if (paragraphs.isEmpty()) document.remove("content");
        return document;
    }

    private static void validateNode(JsonNode node) {
        JiraIssueWire.object(node);
        JiraIssueWire.text(node.path("type"));
        JiraIssueWire.text(node.path("text"));
        JiraIssueWire.object(node.path("attrs"));
        JsonNode version = node.path("version");
        if (!JiraIssueWire.absent(version) && (!version.isIntegralNumber() || !version.canConvertToLong()))
            throw new IllegalArgumentException("Invalid Jira document version");
        for (JsonNode child : JiraIssueWire.array(node.path("content"))) validateNode(child);
    }

    private static final class Writer {
        private final StringBuilder text = new StringBuilder();
        private int characters;
        private boolean isTruncated;

        void blocks(JsonNode nodes, String separator, int depth) {
            int index = 0;
            for (JsonNode node : nodes) {
                if (isTruncated) break;
                if (index++ > 0) write(separator);
                node(node, depth + 1);
            }
        }

        void node(JsonNode node, int depth) {
            if (depth > MAXIMUM_DEPTH || isTruncated) return;
            JsonNode children = node.path("content");
            switch (JiraIssueWire.text(node.path("type"))) {
                case "text": write(JiraIssueWire.text(node.path("text"))); break;
                case "hardBreak": write("\n"); break;
                case "mention": case "emoji": case "status":
                    write(node.path("attrs").path("text").textValue()); break;
                case "inlineCard": case "blockCard": case "embedCard":
                    write(node.path("attrs").path("url").textValue()); break;
                case "rule": write("---"); break;
                case "paragraph": case "heading": case "codeBlock":
                    blocks(children, "", depth); break;
                case "bulletList": case "orderedList":
                    int index = 0;
                    for (JsonNode item : children) {
                        if (isTruncated) break;
                        if (index++ > 0) write("\n");
                        write("- ");
                        blocks(item.path("content"), "\n", depth);
                    }
                    break;
                case "tableRow": blocks(children, " | ", depth); break;
                case "media": case "mediaSingle": case "mediaGroup": case "mediaInline": break;
                default: blocks(children, "\n", depth);
            }
        }

        void write(String value) {
            if (value == null) return;
            for (int offset = 0; offset < value.length();) {
                if (characters == MAXIMUM_CHARACTERS) {
                    isTruncated = true;
                    return;
                }
                int character = value.codePointAt(offset);
                text.appendCodePoint(character);
                offset += Character.charCount(character);
                characters++;
            }
        }
    }
}
