// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import static io.superdurable.dexconnectors.webfeed.DocumentText.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;

import org.jsoup.parser.Parser;
import org.w3c.dom.Element;

import java.io.*;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class FeedDocuments {
    private static final String DC = "http://purl.org/dc/elements/1.1/",
            CONTENT = "http://purl.org/rss/1.0/modules/content/",
            ATOM = "http://www.w3.org/2005/Atom",
            RDF = "http://www.w3.org/1999/02/22-rdf-syntax-ns#";

    static void parse(PublicDocuments.Document doc, JsonNode input, ObjectNode output)
            throws IOException {
        int limit = input.path("limit").asInt(),
                summary = input.path("maxSummaryCharacters").asInt();
        if (limit == 0) limit = 50;
        if (summary == 0) summary = 500;
        int pos =
                doc.bytes.length >= 3
                                && doc.bytes[0] == (byte) 0xef
                                && doc.bytes[1] == (byte) 0xbb
                                && doc.bytes[2] == (byte) 0xbf
                        ? 3
                        : 0;
        while (pos < doc.bytes.length && Character.isWhitespace((char) doc.bytes[pos])) pos++;
        if (pos >= doc.bytes.length) throw PublicDocuments.invalid("The feed document is empty");
        if (doc.bytes[pos] == '{' || doc.bytes[pos] == '[') {
            json(doc, limit, summary, output);
            return;
        }
        Element root = xml(doc);
        String local = root.getLocalName();
        if ("feed".equals(local)) {
            atom(doc, root, limit, summary, output);
            return;
        }
        if (!"rss".equals(local) && !"RDF".equals(local))
            throw PublicDocuments.invalid("The XML document is not RSS, RDF or Atom");
        boolean rdf = "RDF".equals(local);
        String namespace = root.getNamespaceURI();
        if (rdf)
            namespace =
                    child(root, "http://purl.org/rss/1.0/", "channel") != null
                            ? "http://purl.org/rss/1.0/"
                            : "http://my.netscape.com/rdf/simple/0.9/";
        Element channel = child(root, namespace, "channel");
        URI base = base(base(doc.url, root), channel);
        output.put("format", rdf ? "rdf" : "rss");
        put(output, "title", rssTitle(field(channel, namespace, "title")));
        put(output, "siteUrl", link(base, field(channel, namespace, "link")));
        put(
                output,
                "description",
                bound(HtmlDocuments.fragment(field(channel, namespace, "description")), 1000));
        put(
                output,
                "updatedAt",
                date(
                        first(
                                field(channel, namespace, "lastBuildDate"),
                                field(channel, namespace, "pubDate"),
                                field(channel, DC, "date"))));
        List<Element> nodes = children(channel, namespace, "item");
        if (nodes.isEmpty()) nodes = children(root, namespace, "item");
        ArrayNode items = output.putArray("items");
        for (int i = 0; i < Math.min(limit, nodes.size()); i++) {
            Element node = nodes.get(i);
            URI itemBase = base(base, node);
            ObjectNode item = items.addObject();
            Element guid = child(node, namespace, "guid");
            String identifier =
                    rdf ? node.getAttributeNS(RDF, "about") : field(node, namespace, "guid");
            String url = link(itemBase, field(node, namespace, "link"));
            if (url.isEmpty()
                    && guid != null
                    && !"false".equalsIgnoreCase(guid.getAttribute("isPermaLink")))
                url = link(itemBase, identifier);
            put(item, "link", url);
            put(item, "title", rssTitle(field(node, namespace, "title")));
            put(
                    item,
                    "publishedAt",
                    date(first(field(node, namespace, "pubDate"), field(node, DC, "date"))));
            put(item, "updatedAt", date(field(node, ATOM, "updated")));
            put(
                    item,
                    "summary",
                    bound(
                            HtmlDocuments.fragment(
                                    first(
                                            field(node, namespace, "description"),
                                            field(node, CONTENT, "encoded"))),
                            summary));
            ArrayNode authors = NODES.arrayNode(), categories = NODES.arrayNode();
            for (Element author : children(node, namespace, "author")) {
                String name = author.getTextContent().trim();
                if (name.matches(".*\\([^()]+\\)"))
                    name = name.substring(name.lastIndexOf('(') + 1, name.length() - 1);
                else if (name.contains("<")) name = name.substring(0, name.indexOf('<')).trim();
                addName(authors, name);
            }
            for (Element author : children(node, DC, "creator"))
                addName(authors, author.getTextContent());
            for (Element category : children(node, namespace, "category"))
                addName(categories, category.getTextContent());
            for (Element category : children(node, DC, "subject"))
                addName(categories, category.getTextContent());
            finish(item, identifier, authors, categories);
        }
        counts(output, nodes.size(), limit);
    }

    private static String rssTitle(String text) {
        return bound(Parser.unescapeEntities(text, false), 500);
    }

    private static void counts(ObjectNode output, int count, int limit) {
        output.put("itemCount", count);
        output.put("hasMore", count > limit);
    }

    private static void finish(
            ObjectNode item, String identifier, ArrayNode authors, ArrayNode categories) {
        identifier = first(identifier, text(item, "link"));
        if (identifier.isEmpty())
            identifier =
                    digest(
                            text(item, "title"),
                            text(item, "publishedAt"),
                            text(item, "updatedAt"),
                            text(item, "summary"));
        if (identifier.getBytes(StandardCharsets.UTF_8).length > 2048)
            identifier = digest(identifier);
        item.put("id", identifier);
        put(item, "title", bound(text(item, "title"), 500));
        if (authors.size() > 0) item.set("authors", authors);
        if (categories.size() > 0) item.set("categories", categories);
    }

    private static ArrayNode jsonAuthors(JsonNode node) {
        ArrayNode authors = NODES.arrayNode();
        JsonNode values = node.path("authors");
        if (values.size() > 0)
            for (JsonNode author : values)
                addName(authors, first(text(author, "name"), text(author, "url")));
        else
            addName(
                    authors,
                    first(text(node.path("author"), "name"), text(node.path("author"), "url")));
        return authors;
    }

    private static void json(
            PublicDocuments.Document doc, int limit, int summary, ObjectNode output)
            throws IOException {
        JsonNode root;
        try {
            root = WebFeedClient.JSON.readTree(doc.bytes);
        } catch (IOException error) {
            throw PublicDocuments.invalid("The JSON document is malformed");
        }
        if (!text(root, "version").startsWith("https://jsonfeed.org/version/1"))
            throw PublicDocuments.invalid("The document does not declare a JSON Feed 1.x version");
        output.put("format", "json");
        put(output, "title", bound(text(root, "title"), 500));
        put(output, "siteUrl", link(doc.url, text(root, "home_page_url")));
        put(output, "description", bound(text(root, "description"), 1000));
        JsonNode nodes = root.path("items");
        if (!nodes.isArray() && !nodes.isMissingNode() && !nodes.isNull())
            throw PublicDocuments.invalid("The feed items field must be an array");
        ArrayNode authors = jsonAuthors(root);
        ArrayNode items = output.putArray("items");
        for (int i = 0; i < Math.min(limit, nodes.size()); i++) {
            JsonNode source = nodes.get(i);
            ObjectNode item = items.addObject();
            JsonNode id = source.path("id");
            put(item, "title", text(source, "title"));
            put(
                    item,
                    "link",
                    first(
                            link(doc.url, text(source, "url")),
                            link(doc.url, text(source, "external_url"))));
            put(item, "publishedAt", date(text(source, "date_published")));
            put(item, "updatedAt", date(text(source, "date_modified")));
            put(
                    item,
                    "summary",
                    bound(
                            first(
                                    text(source, "summary"),
                                    text(source, "content_text"),
                                    HtmlDocuments.fragment(text(source, "content_html"))),
                            summary));
            ArrayNode names = jsonAuthors(source), tags = NODES.arrayNode();
            for (JsonNode tag : source.path("tags"))
                if (tag.isTextual()) addName(tags, tag.textValue());
            finish(
                    item,
                    id.isTextual() || id.isNumber() ? id.asText() : "",
                    names.size() > 0 ? names : authors,
                    tags);
        }
        counts(output, nodes.size(), limit);
    }

    private static String atomText(Element node) {
        if (node == null) return "";
        String type = node.getAttribute("type");
        if ("html".equals(type)
                || "text/html".equals(type)
                || "escaped".equals(type)
                || "escaped".equals(node.getAttribute("mode")))
            return HtmlDocuments.fragment(node.getTextContent());
        return space(node.getTextContent());
    }

    private static ArrayNode atomAuthors(Element node, String ns) {
        ArrayNode authors = NODES.arrayNode();
        for (Element author : children(node, ns, "author"))
            addName(authors, first(field(author, ns, "name"), field(author, ns, "email")));
        return authors;
    }

    private static String alternate(Element parent, String ns, URI base) {
        String fallback = "";
        for (Element node : children(parent, ns, "link")) {
            String rel = node.getAttribute("rel");
            if (!rel.isEmpty() && !rel.equals("alternate")) continue;
            String url = link(base(base, node), node.getAttribute("href")),
                    type = node.getAttribute("type");
            if (!url.isEmpty()
                    && (type.isEmpty()
                            || type.equals("text/html")
                            || type.equals("application/xhtml+xml"))) return url;
            fallback = first(fallback, url);
        }
        return fallback;
    }

    private static void atom(
            PublicDocuments.Document doc, Element root, int limit, int summary, ObjectNode output)
            throws IOException {
        String ns = root.getNamespaceURI();
        if (!ATOM.equals(ns) && !"http://purl.org/atom/ns#".equals(ns))
            throw PublicDocuments.invalid("The feed element is outside the Atom namespace");
        URI base = base(doc.url, root);
        output.put("format", "atom");
        put(output, "title", bound(atomText(child(root, ns, "title")), 500));
        put(output, "siteUrl", alternate(root, ns, base));
        put(
                output,
                "updatedAt",
                date(first(field(root, ns, "updated"), field(root, ns, "modified"))));
        put(
                output,
                "description",
                bound(
                        first(
                                atomText(child(root, ns, "subtitle")),
                                atomText(child(root, ns, "tagline"))),
                        1000));
        ArrayNode feedAuthors = atomAuthors(root, ns), items = output.putArray("items");
        List<Element> entries = children(root, ns, "entry");
        for (int i = 0; i < Math.min(limit, entries.size()); i++) {
            Element entry = entries.get(i);
            ObjectNode item = items.addObject();
            put(item, "title", atomText(child(entry, ns, "title")));
            put(item, "link", alternate(entry, ns, base(base, entry)));
            put(
                    item,
                    "publishedAt",
                    date(
                            first(
                                    field(entry, ns, "published"),
                                    field(entry, ns, "issued"),
                                    field(entry, ns, "created"))));
            put(
                    item,
                    "updatedAt",
                    date(first(field(entry, ns, "updated"), field(entry, ns, "modified"))));
            put(
                    item,
                    "summary",
                    bound(
                            first(
                                    atomText(child(entry, ns, "summary")),
                                    atomText(child(entry, ns, "content"))),
                            summary));
            ArrayNode authors = atomAuthors(entry, ns), categories = NODES.arrayNode();
            for (Element tag : children(entry, ns, "category"))
                addName(categories, first(tag.getAttribute("term"), tag.getAttribute("label")));
            finish(
                    item,
                    field(entry, ns, "id"),
                    authors.size() == 0 ? feedAuthors : authors,
                    categories);
        }
        counts(output, entries.size(), limit);
    }
}
