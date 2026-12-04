// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import static io.superdurable.dexconnectors.webfeed.DocumentText.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.*;

import org.jsoup.Jsoup;
import org.jsoup.nodes.*;
import org.jsoup.nodes.TextNode;
import org.jsoup.select.*;

import java.io.*;
import java.net.URI;
import java.nio.charset.*;
import java.util.*;

final class HtmlDocuments {
    private static final Set<String> BLOCK =
            words(
                    "address article aside blockquote dd details div dl dt figcaption figure footer"
                        + " h1 h2 h3 h4 h5 h6 header hr img li main nav ol p pre section summary"
                        + " table td th tr ul");
    private static final Set<String> SKIP =
            words(
                    "script style noscript template svg math iframe title nav header footer aside"
                            + " button select textarea");
    private static final Set<String> ARTICLE =
            words(
                    "Article BlogPosting NewsArticle TechArticle ScholarlyArticle Report"
                            + " LiveBlogPosting SocialMediaPosting DiscussionForumPosting"
                            + " AnalysisNewsArticle OpinionNewsArticle ReportageNewsArticle"
                            + " ReviewNewsArticle BackgroundNewsArticle Posting");

    private static Set<String> words(String words) {
        return new HashSet<>(Arrays.asList(words.split(" ")));
    }

    static String fragment(String markup) {
        if (markup.indexOf('<') < 0 && markup.indexOf('&') < 0) return space(markup);
        Document fragment = Jsoup.parseBodyFragment(markup);
        fragment.select("script,style,noscript,template,svg").remove();
        return space(fragment.body().text());
    }

    private static final class Readable implements NodeVisitor {
        final List<String> body = new ArrayList<>();
        final List<List<String>> articles = new ArrayList<>(), mains = new ArrayList<>();
        final StringBuilder line = new StringBuilder();
        final List<String> lines = new ArrayList<>();
        int skipped, articleDepth, mainDepth;

        @Override
        public void head(Node node, int depth) {
            if (node instanceof TextNode) {
                if (skipped == 0) line.append(((TextNode) node).getWholeText());
                return;
            }
            if (!(node instanceof Element)) return;
            String tag = ((Element) node).normalName();
            if (SKIP.contains(tag)) {
                if (skipped++ == 0) paragraph();
                return;
            }
            if (skipped > 0) return;
            if (tag.equals("br")) newline();
            if (BLOCK.contains(tag)) paragraph();
            if (tag.equals("article") && articleDepth++ == 0) articles.add(new ArrayList<>());
            if (tag.equals("main") && mainDepth++ == 0) mains.add(new ArrayList<>());
        }

        @Override
        public void tail(Node node, int depth) {
            if (!(node instanceof Element)) return;
            String tag = ((Element) node).normalName();
            if (SKIP.contains(tag)) {
                skipped--;
                return;
            }
            if (skipped > 0) return;
            if (BLOCK.contains(tag)) paragraph();
            if (tag.equals("article")) articleDepth--;
            if (tag.equals("main")) mainDepth--;
        }

        void newline() {
            String text = space(line.toString());
            line.setLength(0);
            if (!text.isEmpty()) lines.add(text);
        }

        void paragraph() {
            newline();
            if (lines.isEmpty()) return;
            String value = String.join("\n", lines);
            lines.clear();
            body.add(value);
            if (articleDepth > 0) articles.get(articles.size() - 1).add(value);
            if (mainDepth > 0) mains.get(mains.size() - 1).add(value);
        }

        String collect(Element root) {
            NodeTraversor.traverse(this, root);
            paragraph();
            for (List<List<String>> regions : Arrays.asList(articles, mains)) {
                String longest = "";
                int length = 0;
                for (List<String> region : regions) {
                    String value = String.join("\n\n", region);
                    int size = value.getBytes(StandardCharsets.UTF_8).length;
                    if (size > length) {
                        longest = value;
                        length = size;
                    }
                }
                if (length > 0) return longest;
            }
            return String.join("\n\n", body);
        }
    }

    private final String title;
    private final List<Element> links = new ArrayList<>();
    private final Map<String, String> meta = new HashMap<>();
    private final List<String> scripts = new ArrayList<>();
    private final URI base;

    private HtmlDocuments(Document document, URI url) {
        String firstTitle = "", baseHref = "";
        for (Element node : document.getAllElements()) {
            switch (node.normalName()) {
                case "title":
                    if (firstTitle.isEmpty() && node.closest("svg,math") == null)
                        firstTitle = bound(node.text(), 500);
                    break;
                case "base":
                    if (baseHref.isEmpty()) baseHref = node.attr("href");
                    break;
                case "link":
                    if (links.size() < 200) links.add(node);
                    break;
                case "meta":
                    if (meta.size() < 400 && !node.attr("content").trim().isEmpty())
                        for (String key : Arrays.asList("name", "property")) {
                            String name = node.attr(key).trim().toLowerCase(Locale.ROOT);
                            if (!name.isEmpty())
                                meta.putIfAbsent(name, node.attr("content").trim());
                        }
                    break;
                case "script":
                    if (scripts.size() < 20
                            && node.attr("type").trim().equalsIgnoreCase("application/ld+json")) {
                        String script = node.data();
                        if (script.getBytes(StandardCharsets.UTF_8).length <= 262144)
                            scripts.add(script);
                    }
                    break;
                default:
                    break;
            }
        }
        title = firstTitle;
        String resolved = link(url, baseHref);
        base = resolved.isEmpty() ? url : URI.create(resolved);
    }

    static void parse(
            String operation, PublicDocuments.Document doc, JsonNode input, ObjectNode output)
            throws IOException {
        boolean readPage = operation.equals("readPage");
        int limit = input.path("maxTextCharacters").asInt();
        if (limit == 0) limit = 20000;
        if (readPage && doc.media.equals("text/plain")) {
            Charset charset = StandardCharsets.UTF_8;
            try {
                if (doc.charset != null) charset = Charset.forName(doc.charset);
            } catch (IllegalArgumentException ignored) {
                /* Fall back to UTF-8. */
            }
            String text = new String(doc.bytes, charset).replaceFirst("^\uFEFF", "").trim();
            output.put("contentType", doc.media);
            pageText(output, text, limit);
            return;
        }
        String encoding = doc.charset;
        if (encoding != null) {
            try {
                Charset.forName(encoding);
            } catch (IllegalArgumentException e) {
                encoding = null;
            }
        }
        Document document =
                Jsoup.parse(new ByteArrayInputStream(doc.bytes), encoding, doc.url.toString());
        HtmlDocuments head = new HtmlDocuments(document, doc.url);
        if (operation.equals("discoverFeeds")) {
            head.discover(output);
            output.put("isTruncated", doc.truncated);
            return;
        }
        ObjectNode metadata = head.metadata();
        if (!readPage) {
            output.setAll(metadata);
            output.put("isTruncated", doc.truncated);
            return;
        }
        output.put("contentType", doc.media.isEmpty() ? "text/html" : doc.media);
        JsonNode graph = metadata.path("openGraph");
        put(output, "title", first(text(metadata, "title"), text(graph, "title")));
        put(
                output,
                "description",
                first(text(metadata, "description"), text(graph, "description")));
        put(output, "siteName", text(graph, "siteName"));
        put(output, "canonicalUrl", text(metadata, "canonicalUrl"));
        put(output, "publishedAt", text(metadata, "publishedAt"));
        pageText(output, new Readable().collect(document), limit);
    }

    private static void pageText(ObjectNode out, String text, int limit) {
        out.put("text", truncate(text, limit, true));
        out.put("isTextTruncated", text.codePointCount(0, text.length()) > limit);
    }

    private void discover(ObjectNode out) {
        put(out, "pageTitle", title);
        ArrayNode feeds = out.putArray("feeds");
        Set<String> seen = new HashSet<>();
        for (Element item : links) {
            List<String> rel =
                    Arrays.asList(item.attr("rel").toLowerCase(Locale.ROOT).split("\\s+"));
            String media = item.attr("type").split(";", 2)[0].trim().toLowerCase(Locale.ROOT);
            if (!rel.contains("alternate")
                    || rel.contains("stylesheet")
                    || !Arrays.asList(
                                    "application/feed+json",
                                    "application/rss+xml",
                                    "application/atom+xml")
                            .contains(media)) continue;
            String url = link(base, item.attr("href")).split("#", 2)[0];
            if (url.isEmpty() || !seen.add(url)) continue;
            ObjectNode feed = feeds.addObject();
            feed.put("url", url);
            feed.put("mediaType", media);
            put(feed, "title", bound(item.attr("title"), 500));
            if (feeds.size() == 20) break;
        }
    }

    private ObjectNode metadata() {
        ObjectNode out = NODES.objectNode(), graph = out.putObject("openGraph");
        put(out, "title", title);
        put(out, "description", bound(meta.get("description"), 1000));
        for (Element item : links)
            if (Arrays.asList(item.attr("rel").toLowerCase(Locale.ROOT).split("\\s+"))
                    .contains("canonical")) {
                String url = link(base, item.attr("href"));
                if (!url.isEmpty()) {
                    out.put("canonicalUrl", url);
                    break;
                }
            }
        put(graph, "title", bound(meta.get("og:title"), 500));
        put(graph, "description", bound(meta.get("og:description"), 1000));
        put(graph, "siteName", bound(meta.get("og:site_name"), 200));
        put(graph, "type", bound(meta.get("og:type"), 200));
        put(
                graph,
                "imageUrl",
                link(
                        base,
                        first(
                                meta.get("og:image"),
                                meta.get("og:image:secure_url"),
                                meta.get("og:image:url"))));
        String published = date(meta.get("article:published_time")),
                modified = date(meta.get("article:modified_time"));
        put(out, "articlePublishedAt", published);
        put(out, "articleModifiedAt", modified);
        ObjectNode structure = new StructuredData().read(scripts);
        out.set("structuredData", structure);
        put(out, "publishedAt", first(published, text(structure, "datePublished")));
        put(
                out,
                "modifiedAt",
                first(
                        modified,
                        text(structure, "dateModified"),
                        date(meta.get("og:updated_time"))));
        return out;
    }

    private static final class StructuredData {
        ObjectNode fallback;
        int visited;

        ObjectNode read(List<String> scripts) {
            for (String script : scripts)
                try {
                    ObjectNode article = search(WebFeedClient.JSON.readTree(script), 0);
                    if (article != null) return article;
                } catch (IOException ignored) {
                    /* Invalid JSON-LD does not invalidate the page. */
                }
            return fallback == null ? NODES.objectNode() : fallback;
        }

        ObjectNode search(JsonNode node, int depth) {
            if (node == null || depth > 8 || visited++ >= 500) return null;
            if (node.isArray()) {
                for (JsonNode child : node) {
                    if (visited >= 500) break;
                    ObjectNode found = search(child, depth + 1);
                    if (found != null) return found;
                }
                return null;
            }
            if (!node.isObject()) return null;
            ObjectNode value = NODES.objectNode();
            JsonNode type = node.path("@type");
            put(value, "type", string(type));
            put(
                    value,
                    "headline",
                    bound(first(string(node.path("headline")), string(node.path("name"))), 500));
            put(value, "datePublished", date(string(node.path("datePublished"))));
            put(value, "dateModified", date(string(node.path("dateModified"))));
            if (articleType(type)) return value;
            if (fallback == null
                    && (value.has("datePublished") || !string(node.path("headline")).isEmpty()))
                fallback = value;
            for (String key : Arrays.asList("@graph", "mainEntity", "mainEntityOfPage")) {
                ObjectNode found = search(node.get(key), depth + 1);
                if (found != null) return found;
            }
            return null;
        }

        static boolean articleType(JsonNode node) {
            if (node.isArray()) {
                for (JsonNode item : node) if (articleType(item)) return true;
                return false;
            }
            return ARTICLE.contains(node.asText("").replaceFirst("^https?://schema\\.org/", ""));
        }

        static String string(JsonNode node) {
            if (node.isArray()) {
                for (JsonNode item : node) {
                    String text = string(item);
                    if (!text.isEmpty()) return text;
                }
            }
            if (node.isObject()) return string(node.path("@value"));
            return node.isTextual() ? node.asText().trim() : "";
        }
    }
}
