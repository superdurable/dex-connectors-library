// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import static io.superdurable.dexconnectors.webfeed.DocumentText.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.*;

import org.w3c.dom.Element;

import java.net.URI;
import java.time.Instant;
import java.util.*;

final class SitemapDocuments {
    static void parse(PublicDocuments.Document doc, JsonNode input, ObjectNode out)
            throws PublicDocuments.Failure {
        Element root = xml(doc);
        boolean index = "sitemapindex".equals(root.getLocalName());
        if (!index && !"urlset".equals(root.getLocalName()))
            throw PublicDocuments.invalid("The XML root is neither urlset nor sitemapindex");
        out.put("kind", index ? "sitemapIndex" : "urlset");
        List<ObjectNode> records = new ArrayList<>();
        int total = 0, count = 0, limit = input.path("limit").asInt();
        if (limit == 0) limit = 200;
        String after = text(input, "lastModifiedAfter"), prefix = text(input, "pathPrefix");
        for (Element child : children(root, "*", index ? "sitemap" : "url")) {
            if (++count > 100000)
                throw PublicDocuments.invalid("The sitemap lists more than 100000 entries");
            String url = link(doc.url, field(child, "*", "loc"));
            if (url.isEmpty()) continue;
            total++;
            ObjectNode row = NODES.objectNode();
            row.put("url", url);
            put(row, "lastModifiedAt", date(field(child, "*", "lastmod")));
            if (!index) {
                Element news =
                        child(child, "http://www.google.com/schemas/sitemap-news/0.9", "news");
                put(row, "newsTitle", bound(field(news, "*", "title"), 500));
                put(row, "newsPublishedAt", date(field(news, "*", "publication_date")));
                if (!URI.create(url).getPath().startsWith(prefix)) continue;
                if (!after.isEmpty() && !effective(row).isAfter(Instant.parse(after))) continue;
            }
            records.add(row);
        }
        records.sort(Comparator.comparing(SitemapDocuments::effective).reversed());
        out.put("totalEntryCount", total);
        out.put("matchedEntryCount", records.size());
        out.put("hasMore", records.size() > limit);
        ArrayNode values = out.putArray(index ? "sitemaps" : "entries");
        for (int i = 0; i < Math.min(records.size(), limit); i++) values.add(records.get(i));
    }

    private static Instant effective(ObjectNode record) {
        String date = first(text(record, "lastModifiedAt"), text(record, "newsPublishedAt"));
        return date.isEmpty() ? Instant.MIN : Instant.parse(date);
    }
}
