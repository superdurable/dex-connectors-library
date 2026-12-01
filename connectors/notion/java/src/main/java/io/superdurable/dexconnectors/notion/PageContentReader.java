// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.notion.NotionClient.RequestFailure;
import io.superdurable.dexconnectors.notion.NotionClient.Response;
import io.superdurable.dexconnectors.notion.NotionClient.Session;
import io.superdurable.dexconnectors.sdk.Receipt;
import java.io.IOException;
import java.util.Collections;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.StringJoiner;
import static io.superdurable.dexconnectors.notion.NotionRecords.*;

final class PageContentReader {
    private PageContentReader() {}

    static PageContent read(Session session, String pageId, Receipt receipt, int maxBlocks, int maxCharacters)
            throws RequestFailure {
        String path = "/blocks/" + pageId + "/children";
        Set<String> seen = new HashSet<>();
        Renderer renderer = new Renderer(maxCharacters);
        String start = "";
        try {
            while (true) {
                int size = Math.min(100, maxBlocks - renderer.blocks);
                Map<String, List<String>> query = new LinkedHashMap<>();
                query.put("page_size", Collections.singletonList(Integer.toString(size)));
                if (!start.isEmpty()) query.put("start_cursor", Collections.singletonList(start));
                Response response = session.read("GET", path, query, null, pageId);
                if (response.body.length == 0) throw RequestFailure.malformed(receipt);
                JsonNode page = object(NotionClient.JSON.readTree(response.body));
                JsonNode results = array(page.path("results"));
                if (results.size() > size) throw RequestFailure.malformed(receipt);
                for (JsonNode block : results) renderer.block(object(block));
                String next = text(page, "next_cursor");
                if (!bool(page, "has_more") || next.isEmpty()) return renderer.finish(false);
                if (renderer.blocks >= maxBlocks) return renderer.finish(true);
                start = cursor(next);
                if (!seen.add(start)) throw RequestFailure.malformed(receipt);
            }
        } catch (RequestFailure failure) {
            throw failure.withReceipt(receipt);
        } catch (IOException | IllegalArgumentException invalid) {
            throw RequestFailure.malformed(receipt);
        }
    }

    private static final class Renderer {
        private final StringBuilder text = new StringBuilder();
        private int remaining;
        private int listNumber;
        private int blocks;
        private int nested;
        private int skipped;
        private boolean hasLine;
        private boolean truncated;

        Renderer(int maxCharacters) {
            remaining = maxCharacters;
        }

        void block(JsonNode block) {
            blocks++;
            if (bool(block, "has_children")) nested++;
            String kind = text(block, "type");
            text(block, "object");
            text(block, "id");
            if (!"numbered_list_item".equals(kind)) listNumber = 0;
            String line = null;
            if (!kind.isEmpty() && block.has(kind)) {
                try {
                    line = line(kind, object(block.path(kind)));
                } catch (IllegalArgumentException malformedContent) {
                    // Malformed block-specific content does not invalidate the enclosing page.
                    line = null;
                }
            }
            if (line == null) skipped++;
            else append(line);
        }

        private String line(String kind, JsonNode block) {
            String richText = plainText(block.path("rich_text"));
            String title = text(block, "title");
            String expression = text(block, "expression");
            String url = text(block, "url");
            String caption = plainText(block.path("caption"));
            boolean checked = bool(block, "checked");
            JsonNode cells = array(block.path("cells"));
            StringJoiner row = new StringJoiner(" | ");
            for (JsonNode cell : cells) row.add(plainText(cell));
            switch (kind) {
                case "paragraph": case "heading_1": case "heading_2": case "heading_3": case "heading_4":
                case "quote": case "callout": case "toggle": case "code": case "template":
                    return richText;
                case "bulleted_list_item": return "- " + richText;
                case "numbered_list_item": return ++listNumber + ". " + richText;
                case "to_do": return (checked ? "[x] " : "[ ] ") + richText;
                case "child_page": case "child_database": return nonempty(title);
                case "equation": return nonempty(expression);
                case "bookmark": case "embed": case "link_preview": return nonempty(url);
                case "table_row": return cells.isEmpty() ? null : row.toString();
                case "image": case "video": case "file": case "pdf": case "audio": return nonempty(caption);
                default: return null;
            }
        }

        private void append(String line) {
            if (truncated) return;
            int separator = hasLine ? 1 : 0;
            int length = line.codePointCount(0, line.length());
            int available = remaining - separator;
            if (length > available) {
                truncated = true;
                if (available <= 0) return;
                length = available;
            }
            if (hasLine) text.append('\n');
            text.append(line, 0, line.offsetByCodePoints(0, length));
            remaining -= separator + length;
            hasLine = true;
        }

        PageContent finish(boolean more) {
            return new PageContent(text.toString(), blocks, more, truncated, nested, skipped);
        }

        private static String nonempty(String value) {
            return value.isEmpty() ? null : value;
        }
    }
}
