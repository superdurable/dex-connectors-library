// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import java.io.UnsupportedEncodingException;
import java.net.URI;
import java.net.URLDecoder;
import java.net.URLEncoder;
import java.time.DateTimeException;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

final class ConfluencePages {
    private static final Pattern ID = Pattern.compile("[1-9][0-9]{0,18}");
    private static final Pattern SPACE_KEY = Pattern.compile("~?[A-Za-z0-9_-]{1,255}");
    private static final Pattern ACCOUNT = Pattern.compile("[A-Za-z0-9:_-]{1,128}");

    static final Page EMPTY_PAGE = new Page("", "", "", "", "", "", null, null, "", "", false, "");

    private ConfluencePages() {}

    static SearchPagesOutput searchResults(JsonNode response, String cql, Rfc3339NanoTimestamp modifiedSince) {
        requireObject(response);
        JsonNode results = response.path("results");
        if (!results.isArray() && !results.isNull() && !results.isMissingNode())
            throw new IllegalArgumentException("Confluence search results must be an array");
        JsonNode links = response.path("_links");
        String base = text(links.path("base"));
        String cursor = nextCursor(text(links.path("next")));
        List<PageSummary> matches = new ArrayList<>();
        for (JsonNode row : results) {
            if (!"page".equals(text(row.path("type")))) continue;
            PageSummary page = summary(row, base);
            if (!isModifiedBefore(page, modifiedSince)) matches.add(page);
        }
        return new SearchPagesOutput(cql, matches, cursor);
    }

    static Page readPage(JsonNode row, String representation, String format, int limit) {
        PageIdentity identity = identity(row, "");
        JsonNode version = row.path("version");
        JsonNode content = row.path("body").path(representation);
        requireObject(content);
        String rendered = ConfluenceDocument.read(text(content.path("value")), representation, "markdown".equals(format));
        boolean isTruncated = PageSearchFilter.length(rendered) > limit;
        if (isTruncated) rendered = rendered.substring(0, rendered.offsetByCodePoints(0, limit));

        PageVersion pageVersion = new PageVersion(identity.version, timestamp(text(version.path("createdAt"))),
                account(text(version.path("authorId"))), version.path("minorEdit").asBoolean(false));
        return new Page(identity.id, identity.title, text(row.path("status")), identity.spaceId,
                identity.parentId, account(text(row.path("authorId"))),
                timestamp(text(row.path("createdAt"))), pageVersion, rendered, format, isTruncated,
                identity.webUrl);
    }

    static PageIdentity identity(JsonNode row, String siteBase) {
        if (row == null) throw new IllegalArgumentException("Confluence response has no page");
        requireObject(row);
        String id = requiredId(row.path("id"));
        String spaceId = requiredId(row.path("spaceId"));
        String title = text(row.path("title"));
        if (title.isEmpty() || PageSearchFilter.length(title) > 1020)
            throw new IllegalArgumentException("Confluence page title is invalid");
        long version = integer(row.path("version").path("number"));
        if (version < 1) throw new IllegalArgumentException("Confluence page version is invalid");
        String parent = text(row.path("parentId"));
        JsonNode links = row.path("_links");
        String base = text(links.path("base"));
        return new PageIdentity(id, title, spaceId, isId(parent) ? parent : "", version,
                webUrl(base.isEmpty() ? siteBase : base, text(links.path("webui"))));
    }

    static final class PageIdentity {
        final String id;
        final String title;
        final String spaceId;
        final String parentId;
        final long version;
        final String webUrl;

        PageIdentity(String id, String title, String spaceId, String parentId, long version, String webUrl) {
            this.id = id;
            this.title = title;
            this.spaceId = spaceId;
            this.parentId = parentId;
            this.version = version;
            this.webUrl = webUrl;
        }
    }

    private static PageSummary summary(JsonNode row, String base) {
        String title = text(row.path("title"));
        if (title.isEmpty()) throw new IllegalArgumentException("Confluence search result title is missing");
        JsonNode space = row.path("space");
        String spaceId = space.path("id").isIntegralNumber() ? space.path("id").asText() : text(space.path("id"));
        String spaceKey = text(space.path("key"));
        JsonNode version = row.path("version");
        return new PageSummary(requiredId(row.path("id")), title, text(row.path("status")),
                isId(spaceId) ? spaceId : "", isSpaceKey(spaceKey) ? spaceKey : "",
                integer(version.path("number")), timestamp(text(version.path("when"))),
                webUrl(base, text(row.path("_links").path("webui"))));
    }

    private static boolean isModifiedBefore(PageSummary page, Rfc3339NanoTimestamp bound) {
        if (bound == null || page.lastModifiedAt.isZero()) return false;
        try {
            return page.lastModifiedAt.toOffsetDateTime().toInstant().isBefore(bound.toOffsetDateTime().toInstant());
        } catch (DateTimeException unsupportedOffset) {
            throw new IllegalArgumentException("Invalid Confluence last-modified time", unsupportedOffset);
        }
    }

    static boolean isId(String value) {
        return ID.matcher(value).matches();
    }

    static boolean isSpaceKey(String value) {
        return SPACE_KEY.matcher(value).matches();
    }

    static boolean isCursor(String value) {
        return value.matches("[!-~]{1,4096}");
    }

    static String encodeQuery(String value) {
        try {
            return URLEncoder.encode(value, "UTF-8");
        } catch (UnsupportedEncodingException impossible) {
            throw new AssertionError(impossible);
        }
    }

    static String text(JsonNode value) {
        if (value.isNull() || value.isMissingNode()) return "";
        if (!value.isTextual()) throw new IllegalArgumentException("Invalid text in Confluence response or settings");
        return value.textValue();
    }

    static Rfc3339NanoTimestamp timestamp(String value) {
        try {
            return Rfc3339NanoTimestamp.fromWire(value);
        } catch (IllegalArgumentException invalid) {
            return Rfc3339NanoTimestamp.ZERO;
        }
    }

    static long integer(JsonNode value) {
        if (value.isNull() || value.isMissingNode()) return 0;
        if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid integer in Confluence response");
        return value.longValue();
    }

    private static void requireObject(JsonNode value) {
        if (!value.isObject()) throw new IllegalArgumentException("Confluence response must be an object");
    }

    private static String requiredId(JsonNode value) {
        String id = text(value);
        if (!isId(id)) throw new IllegalArgumentException("Invalid numeric ID in Confluence response");
        return id;
    }

    private static String account(String value) {
        return ACCOUNT.matcher(value).matches() ? value : "";
    }

    private static String nextCursor(String next) {
        if (next.isEmpty()) return "";
        String query = URI.create(next).getRawQuery();
        if (query != null) {
            for (String parameter : query.split("&")) {
                String[] pair = parameter.split("=", 2);
                if ("cursor".equals(decode(pair[0])) && pair.length == 2) {
                    String cursor = decode(pair[1]);
                    if (isCursor(cursor)) return cursor;
                    break;
                }
            }
        }
        throw new IllegalArgumentException("Confluence returned an invalid cursor");
    }

    private static String decode(String value) {
        try {
            return URLDecoder.decode(value, "UTF-8");
        } catch (UnsupportedEncodingException impossible) {
            throw new AssertionError(impossible);
        }
    }

    static String webUrl(String base, String path) {
        if (!base.startsWith("https://") || !path.matches("/[!-~]*")) return "";
        try {
            URI site = URI.create(base);
            if (site.getHost() == null || site.getUserInfo() != null
                    || site.getQuery() != null || site.getFragment() != null) return "";
            String url = base.replaceFirst("/+$", "") + path;
            return url.length() <= 2048 && URI.create(url).getHost() != null ? url : "";
        } catch (IllegalArgumentException invalid) {
            return "";
        }
    }
}
