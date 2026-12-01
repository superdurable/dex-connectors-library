// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.databind.JsonNode;
import java.io.IOException;
import java.time.Instant;
import java.time.ZoneOffset;
import org.jsoup.nodes.Element;
import org.jsoup.nodes.TextNode;

final class AtlasDocument {
    private AtlasDocument() {}

    static Element read(String content) {
        Element document = new Element("div");
        if (content.trim().isEmpty()) return document;
        try {
            JsonNode root = ConfluenceClient.JSON.readTree(content);
            if (root == null || !"doc".equals(root.path("type").asText()))
                throw new IllegalArgumentException("Confluence ADF root must be a document");
            appendChildren(document, root, 0);
            return document;
        } catch (IOException invalid) {
            throw new IllegalArgumentException("Confluence returned invalid ADF", invalid);
        }
    }

    private static void appendChildren(Element target, JsonNode node, int depth) {
        if (depth > ConfluenceDocument.MAX_DEPTH) return;
        JsonNode children = node.path("content");
        if (!children.isArray() && !children.isNull() && !children.isMissingNode())
            throw new IllegalArgumentException("Confluence ADF content must be an array");
        for (JsonNode child : children) append(target, child, depth + 1);
    }

    private static void append(Element target, JsonNode node, int depth) {
        if (!node.isObject()) throw new IllegalArgumentException("Invalid Confluence ADF node");
        JsonNode attrs = node.path("attrs");
        String kind = node.path("type").asText();
        switch (kind) {
            case "paragraph": appendChildren(target.appendElement("p"), node, depth); return;
            case "heading":
                int level = Math.max(1, Math.min(6, attrs.path("level").asInt(1)));
                appendChildren(target.appendElement("h" + level), node, depth); return;
            case "bulletList": case "decisionList":
                appendChildren(target.appendElement("ul"), node, depth); return;
            case "orderedList":
                appendChildren(target.appendElement("ol").attr("start", attrs.path("order").asText("1")), node, depth); return;
            case "listItem": case "decisionItem":
                appendChildren(target.appendElement("li"), node, depth); return;
            case "taskList": appendChildren(target.appendElement("ac:task-list"), node, depth); return;
            case "taskItem":
                Element task = target.appendElement("ac:task");
                task.appendElement("ac:task-status").text("DONE".equals(attrs.path("state").asText()) ? "complete" : "incomplete");
                appendChildren(task.appendElement("ac:task-body"), node, depth); return;
            case "blockquote": case "panel":
                appendChildren(target.appendElement("blockquote"), node, depth); return;
            case "rule": target.appendElement("hr"); return;
            case "table": appendChildren(target.appendElement("table"), node, depth); return;
            case "tableRow": appendChildren(target.appendElement("tr"), node, depth); return;
            case "tableHeader": appendChildren(target.appendElement("th"), node, depth); return;
            case "tableCell": appendChildren(target.appendElement("td"), node, depth); return;
            case "expand": case "nestedExpand":
                target.appendElement("p").appendElement("strong").text(attrs.path("title").asText());
                appendChildren(target, node, depth); return;
            case "codeBlock":
                Element code = target.appendElement("pre").attr("data-code-language", attrs.path("language").asText());
                for (JsonNode child : node.path("content")) code.appendChild(new TextNode(text(child, "text")));
                return;
            case "hardBreak": target.appendElement("br"); return;
            case "text": markedText(target, node, text(node, "text")); return;
            case "mention": case "status": markedText(target, node, text(attrs, "text")); return;
            case "emoji":
                String emoji = text(attrs, "text");
                markedText(target, node, emoji.isEmpty() ? text(attrs, "shortName") : emoji); return;
            case "date": markedText(target, node, date(text(attrs, "timestamp"))); return;
            case "inlineCard": case "blockCard": case "embedCard":
                String href = ConfluenceDocument.safeHref(text(attrs, "url"));
                if (href.isEmpty()) return;
                Element parent = "inlineCard".equals(kind) ? target : target.appendElement("p");
                parent.appendElement("a").attr("href", href).appendChild(new TextNode(href)); return;
            case "mediaSingle": case "mediaGroup": case "media": case "extension":
            case "inlineExtension": case "mediaInline": case "placeholder": return;
            default: appendChildren(target, node, depth);
        }
    }

    private static void markedText(Element parent, JsonNode node, String value) {
        if (value.isEmpty()) return;
        for (JsonNode mark : node.path("marks")) {
            switch (mark.path("type").asText()) {
                case "strong": parent = parent.appendElement("strong"); break;
                case "em": parent = parent.appendElement("em"); break;
                case "code": parent = parent.appendElement("code"); break;
                case "strike": parent = parent.appendElement("s"); break;
                case "link": parent = parent.appendElement("a").attr("href",
                        ConfluenceDocument.safeHref(text(mark.path("attrs"), "href"))); break;
                default: break;
            }
        }
        parent.appendChild(new TextNode(value));
    }

    private static String date(String milliseconds) {
        try {
            return Instant.ofEpochMilli(Long.parseLong(milliseconds)).atOffset(ZoneOffset.UTC).toLocalDate().toString();
        } catch (NumberFormatException invalid) {
            return "";
        }
    }

    private static String text(JsonNode node, String key) {
        return ConfluencePages.text(node.path(key));
    }
}
