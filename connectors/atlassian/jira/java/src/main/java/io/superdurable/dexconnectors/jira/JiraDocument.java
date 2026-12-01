// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.databind.JsonNode;

final class JiraDocument {
    private static final int MAXIMUM_CHARACTERS = 32767;
    private static final int MAXIMUM_DEPTH = 48;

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
