// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.*;

import org.w3c.dom.*;
import org.xml.sax.InputSource;
import org.xml.sax.helpers.DefaultHandler;

import java.io.*;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.*;
import java.time.format.*;
import java.time.temporal.ChronoField;
import java.util.*;

import javax.xml.XMLConstants;
import javax.xml.parsers.*;

final class DocumentText {
    static final JsonNodeFactory NODES = JsonNodeFactory.instance;
    private static final DateTimeFormatter STAMP =
            new DateTimeFormatterBuilder()
                    .appendPattern("uuuu-MM-dd'T'HH:mm:ss")
                    .appendFraction(ChronoField.NANO_OF_SECOND, 0, 9, true)
                    .appendLiteral('Z')
                    .toFormatter(Locale.ROOT)
                    .withZone(ZoneOffset.UTC);
    private static final String[] MAIL_FORMATS = {
        "d MMM uuuu HH:mm:ss xx",
        "d MMM uuuu HH:mm xx",
        "d MMM uu HH:mm:ss xx",
        "d MMM uuuu HH:mm:ss",
        "d MMM uuuu HH:mm",
        "d MMM uuuu",
        "MMM d uuuu HH:mm:ss xx",
        "MMM d HH:mm:ss uuuu",
        "MMM d HH:mm:ss xx uuuu",
        "MMM d uuuu"
    };
    private static final Map<String, String> ZONES = new HashMap<>();

    static {
        String[] names =
                "UT UTC GMT Z EST EDT CST CDT MST MDT PST PDT CET CEST BST IST JST AEST".split(" ");
        String[] offsets =
                "+0000 +0000 +0000 +0000 -0500 -0400 -0600 -0500 -0700 -0600 -0800 -0700 +0100 +0200 +0100 +0530 +0900 +1000"
                        .split(" ");
        for (int i = 0; i < names.length; i++) ZONES.put(names[i], offsets[i]);
    }

    static String instant(Instant time) {
        return STAMP.format(time);
    }

    static String date(String value) {
        String raw = space(value);
        if (raw.isEmpty() || raw.length() > 64) return "";
        String iso =
                raw.replace('t', 'T')
                        .replace('z', 'Z')
                        .replaceFirst("^(\\d{4}-\\d{2}-\\d{2}) ", "$1T")
                        .replaceFirst(" ([+-]\\d{4}) [A-Z]+$", "$1")
                        .replaceFirst(" UTC$", "Z")
                        .replaceFirst("([+-]\\d{2})(\\d{2})$", "$1:$2")
                        .replace(" +", "+")
                        .replace(" -", "-");
        try {
            return accepted(OffsetDateTime.parse(iso).toInstant());
        } catch (DateTimeException ignored) {
            /* Try local ISO and mail spellings. */
        }
        try {
            if (iso.matches("\\d{4}")) iso += "-01-01";
            if (iso.matches("\\d{4}-\\d{2}")) iso += "-01";
            return accepted(
                    iso.length() == 10
                            ? LocalDate.parse(iso).atStartOfDay().toInstant(ZoneOffset.UTC)
                            : LocalDateTime.parse(iso).toInstant(ZoneOffset.UTC));
        } catch (DateTimeException ignored) {
            /* Mail and ctime use named months. */
        }
        String mail =
                raw.replaceFirst(
                                "(?i)^(?:mon(?:day)?|tue(?:sday)?|wed(?:nesday)?|thu(?:rsday)?|fri(?:day)?|sat(?:urday)?|sun(?:day)?),?\\s*(?=\\d|[A-Z][a-z]{2}"
                                    + " )",
                                "")
                        .replaceAll("(?<=\\d)-(?=[A-Za-z])|(?<=[A-Za-z])-(?=\\d)", " ")
                        .replace(",", "")
                        .replaceAll("(?i)\\bSept\\b", "Sep")
                        .replaceFirst("GMT(?=[+-]\\d{4}$)", "")
                        .replaceFirst(" ([+-]\\d{2}):(\\d{2})$", " $1$2");
        for (java.time.Month month : java.time.Month.values())
            mail =
                    mail.replaceAll(
                            "(?i)\\b" + month.getDisplayName(TextStyle.FULL, Locale.US) + "\\b",
                            month.getDisplayName(TextStyle.SHORT, Locale.US));
        int split = mail.lastIndexOf(' ');
        String zone = ZONES.get(mail.substring(split + 1).toUpperCase(Locale.ROOT));
        if (zone != null) mail = mail.substring(0, split + 1) + zone;
        for (String pattern : MAIL_FORMATS) {
            try {
                DateTimeFormatter formatter =
                        new DateTimeFormatterBuilder()
                                .parseCaseInsensitive()
                                .appendPattern(pattern)
                                .parseDefaulting(ChronoField.HOUR_OF_DAY, 0)
                                .parseDefaulting(ChronoField.MINUTE_OF_HOUR, 0)
                                .parseDefaulting(ChronoField.OFFSET_SECONDS, 0)
                                .toFormatter(Locale.US)
                                .withResolverStyle(ResolverStyle.STRICT);
                return accepted(OffsetDateTime.parse(mail, formatter).toInstant());
            } catch (DateTimeException ignored) {
                /* Try the next supported mail spelling. */
            }
        }
        return "";
    }

    private static String accepted(Instant time) {
        return time.isBefore(Instant.ofEpochSecond(86400)) ? "" : instant(time);
    }

    static String space(String value) {
        return value == null ? "" : value.replaceAll("(?U)\\s+", " ").trim();
    }

    static String bound(String value, int limit) {
        return truncate(space(value), limit, false);
    }

    static String truncate(String value, int limit, boolean multiline) {
        if (value.codePointCount(0, value.length()) <= limit) return value;
        String cut = value.substring(0, value.offsetByCodePoints(0, limit - 1));
        int last =
                multiline
                        ? Math.max(cut.lastIndexOf(' '), cut.lastIndexOf('\n'))
                        : cut.lastIndexOf(' ');
        if (last >= 0
                && cut.substring(0, last).getBytes(StandardCharsets.UTF_8).length * 2
                        > cut.getBytes(StandardCharsets.UTF_8).length) cut = cut.substring(0, last);
        return cut.replaceFirst("\\s+$", "") + "…";
    }

    static String first(String... values) {
        for (String value : values)
            if (value != null && !value.trim().isEmpty()) return value.trim();
        return "";
    }

    static String link(URI base, String href) {
        if (href == null || href.trim().isEmpty()) return "";
        try {
            URI uri = base.resolve(href.trim());
            if (uri.getHost() == null
                    || uri.getRawUserInfo() != null
                    || !("http".equalsIgnoreCase(uri.getScheme())
                            || "https".equalsIgnoreCase(uri.getScheme()))) return "";
            String url = uri.toASCIIString();
            return url.length() <= 2048 ? url : "";
        } catch (IllegalArgumentException e) {
            return "";
        }
    }

    static void put(ObjectNode object, String field, String value) {
        if (value != null && !value.isEmpty()) object.put(field, value);
    }

    static String text(JsonNode node, String key) {
        return node.path(key).isTextual() ? node.get(key).textValue() : "";
    }

    static String digest(String... parts) {
        try {
            byte[] bytes =
                    MessageDigest.getInstance("SHA-256")
                            .digest(String.join("\0", parts).getBytes(StandardCharsets.UTF_8));
            StringBuilder s = new StringBuilder("sha256:");
            for (byte b : bytes) s.append(String.format(Locale.ROOT, "%02x", b & 255));
            return s.toString();
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    static void addName(ArrayNode names, String raw) {
        String name = bound(raw, 200);
        if (name.isEmpty() || names.size() >= 20) return;
        for (JsonNode item : names) if (name.equals(item.asText())) return;
        names.add(name);
    }

    static Element xml(PublicDocuments.Document doc) throws PublicDocuments.Failure {
        try {
            DocumentBuilderFactory factory = DocumentBuilderFactory.newInstance();
            factory.setNamespaceAware(true);
            factory.setXIncludeAware(false);
            factory.setExpandEntityReferences(false);
            factory.setFeature(XMLConstants.FEATURE_SECURE_PROCESSING, true);
            factory.setFeature("http://apache.org/xml/features/disallow-doctype-decl", true);
            factory.setAttribute(XMLConstants.ACCESS_EXTERNAL_DTD, "");
            factory.setAttribute(XMLConstants.ACCESS_EXTERNAL_SCHEMA, "");
            factory.setAttribute(
                    "http://www.oracle.com/xml/jaxp/properties/maxElementDepth", "128");
            DocumentBuilder builder = factory.newDocumentBuilder();
            builder.setErrorHandler(new DefaultHandler());
            InputSource source = new InputSource(new ByteArrayInputStream(doc.bytes));
            String prefix =
                    new String(
                            doc.bytes,
                            0,
                            Math.min(256, doc.bytes.length),
                            StandardCharsets.US_ASCII);
            if (doc.charset != null && !prefix.matches("(?s).*?<\\?xml[^?]*encoding\\s*=.*"))
                source.setEncoding(doc.charset);
            return builder.parse(source).getDocumentElement();
        } catch (Exception e) {
            throw PublicDocuments.invalid("The document is not readable XML");
        }
    }

    static List<Element> children(Element parent, String ns, String local) {
        List<Element> result = new ArrayList<>();
        if (parent == null) return result;
        for (Node child = parent.getFirstChild(); child != null; child = child.getNextSibling())
            if (child instanceof Element
                    && local.equals(child.getLocalName())
                    && ("*".equals(ns) || Objects.equals(ns, child.getNamespaceURI())))
                result.add((Element) child);
        return result;
    }

    static Element child(Element parent, String ns, String local) {
        if (parent != null)
            for (Node node = parent.getFirstChild(); node != null; node = node.getNextSibling())
                if (node instanceof Element
                        && local.equals(node.getLocalName())
                        && ("*".equals(ns) || Objects.equals(ns, node.getNamespaceURI())))
                    return (Element) node;
        return null;
    }

    static String field(Element parent, String ns, String name) {
        Element child = child(parent, ns, name);
        return child == null ? "" : child.getTextContent().trim();
    }

    static URI base(URI uri, Element element) {
        if (element == null) return uri;
        String resolved = link(uri, element.getAttributeNS(XMLConstants.XML_NS_URI, "base"));
        return resolved.isEmpty() ? uri : URI.create(resolved);
    }
}
