// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oauth2http;

import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;

import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.Pattern;

final class RequestPlan {
    private static final Set<String> METHODS =
            new HashSet<>(
                    Arrays.asList("GET", "HEAD", "OPTIONS", "POST", "PUT", "PATCH", "DELETE"));
    private static final Set<String> RESERVED_HEADERS =
            new HashSet<>(
                    Arrays.asList(
                            "authorization",
                            "host",
                            "content-length",
                            "transfer-encoding",
                            "connection",
                            "keep-alive",
                            "te",
                            "trailer",
                            "upgrade",
                            "cookie",
                            "expect"));
    private static final Pattern HEADER = Pattern.compile("[!#$%&'*+.^_`|~0-9A-Za-z-]+");

    final String method;
    final String target;
    final Map<String, String> headers;
    final byte[] body;
    final String idempotencyHeader;

    private RequestPlan(
            String method,
            String target,
            Map<String, String> headers,
            byte[] body,
            String idempotencyHeader) {
        this.method = method;
        this.target = target;
        this.headers = headers;
        this.body = body;
        this.idempotencyHeader = idempotencyHeader;
    }

    static RequestPlan create(SendRequestInput input, URI base, int limit) {
        if (input == null) throw new IllegalArgumentException("HTTP request input is required");
        String method = input.method.trim().toUpperCase(Locale.ROOT);
        if (method.isEmpty()) method = "GET";
        if (!METHODS.contains(method))
            throw new IllegalArgumentException("Unsupported HTTP method");
        String target = target(base, input);
        Map<String, String> headers = new TreeMap<>(String.CASE_INSENSITIVE_ORDER);
        input.headers.forEach(
                (name, value) -> {
                    String validated = headerName(name);
                    if (value == null
                            || value.length() > 8192
                            || value.chars().anyMatch(ch -> ch != '\t' && (ch < ' ' || ch > '~')))
                        throw new IllegalArgumentException("Invalid HTTP header value");
                    if (headers.put(validated, value.trim()) != null)
                        throw new IllegalArgumentException("Duplicate HTTP header");
                });
        byte[] body = input.body.getBytes(StandardCharsets.UTF_8);
        if (body.length != 0) {
            if (body.length > limit || "GET".equals(method) || "HEAD".equals(method))
                throw new IllegalArgumentException("HTTP request body is disallowed or too large");
            if (headers.getOrDefault("Content-Type", "").isEmpty())
                headers.put("Content-Type", "application/json");
        }
        String idempotencyHeader =
                input.idempotencyKeyHeader.isEmpty() ? "" : headerName(input.idempotencyKeyHeader);
        return new RequestPlan(method, target, headers, body, idempotencyHeader);
    }

    boolean isWrite() {
        return !"GET".equals(method) && !"HEAD".equals(method) && !"OPTIONS".equals(method);
    }

    private static String target(URI base, SendRequestInput input) {
        if (input.path.isEmpty() == input.url.isEmpty())
            throw new IllegalArgumentException("Provide exactly one HTTP path or URL");
        String target;
        String rawQuery = null;
        if (!input.path.isEmpty()) {
            String path = input.path;
            requirePrintableUrl(path);
            if (!path.startsWith("/") || path.startsWith("//") || path.indexOf('?') >= 0)
                throw new IllegalArgumentException("Invalid HTTP path");
            URI parsedPath = URI.create(path);
            for (String segment : parsedPath.getPath().split("/")) {
                if ("..".equals(segment))
                    throw new IllegalArgumentException("Invalid HTTP path segment");
            }
            target = base.toASCIIString() + path;
        } else {
            int queryAt = input.url.indexOf('?');
            requirePrintableUrl(input.url);
            target = queryAt < 0 ? input.url : input.url.substring(0, queryAt);
            URI candidate = httpUrl(target);
            if (!sameOrigin(base, candidate))
                throw new IllegalArgumentException(
                        "HTTP request must use the connection API origin");
            if (queryAt >= 0) rawQuery = input.url.substring(queryAt + 1);
        }

        if (!input.query.isEmpty()) {
            Map<String, List<String>> parameters = parseQuery(rawQuery);
            input.query.forEach(
                    (name, values) -> {
                        if (name == null || name.isEmpty() || values.contains(null))
                            throw new IllegalArgumentException("Invalid HTTP query parameter");
                        if (!values.isEmpty())
                            parameters
                                    .computeIfAbsent(name, key -> new ArrayList<>())
                                    .addAll(values);
                    });
            rawQuery = ProviderHttp.encodeQueryValues(parameters);
            if (rawQuery.isEmpty()) rawQuery = null;
        }
        URI result = httpUrl(rawQuery == null ? target : target + "?" + rawQuery);
        if (!sameOrigin(base, result))
            throw new IllegalArgumentException("Invalid HTTP API origin");
        return result.toASCIIString();
    }

    private static Map<String, List<String>> parseQuery(String query) {
        Map<String, List<String>> result = new LinkedHashMap<>();
        if (query == null || query.isEmpty()) return result;
        for (String pair : query.split("&")) {
            if (pair.isEmpty() || pair.indexOf(';') >= 0) continue;
            String[] fields = pair.split("=", 2);
            try {
                String key = URLDecoder.decode(fields[0], "UTF-8");
                String value = fields.length == 1 ? "" : URLDecoder.decode(fields[1], "UTF-8");
                result.computeIfAbsent(key, ignored -> new ArrayList<>()).add(value);
            } catch (IllegalArgumentException invalid) {
                // Go ignores malformed pairs when merging query values.
            } catch (java.io.UnsupportedEncodingException impossible) {
                throw new AssertionError(impossible);
            }
        }
        return result;
    }

    static URI httpUrl(String value) {
        requirePrintableUrl(value);
        final URI uri;
        try {
            uri = new URI(value);
        } catch (URISyntaxException invalid) {
            throw new IllegalArgumentException("Expected a valid HTTP URL");
        }
        if (!("http".equals(uri.getScheme()) || "https".equals(uri.getScheme()))
                || uri.getHost() == null
                || uri.getRawUserInfo() != null
                || uri.getPort() > 65535)
            throw new IllegalArgumentException(
                    "Expected an absolute HTTP URL without user information");
        return uri;
    }

    private static void requirePrintableUrl(String value) {
        if (value == null
                || value.chars().anyMatch(ch -> ch <= ' ' || ch > '~' || ch == '#' || ch == '\\'))
            throw new IllegalArgumentException("Invalid HTTP URL characters");
    }

    private static boolean sameOrigin(URI left, URI right) {
        return left.getScheme().equalsIgnoreCase(right.getScheme())
                && left.getHost().equalsIgnoreCase(right.getHost())
                && port(left) == port(right);
    }

    private static int port(URI uri) {
        return uri.getPort() < 0 ? ("https".equals(uri.getScheme()) ? 443 : 80) : uri.getPort();
    }

    private static String headerName(String name) {
        if (name == null || !HEADER.matcher(name).matches())
            throw new IllegalArgumentException("Invalid HTTP header name");
        String lower = name.toLowerCase(Locale.ROOT);
        if (RESERVED_HEADERS.contains(lower) || lower.startsWith("proxy-"))
            throw new IllegalArgumentException("Reserved HTTP header name");
        StringBuilder canonical = new StringBuilder();
        boolean isWordStart = true;
        for (char ch : lower.toCharArray()) {
            canonical.append(isWordStart ? Character.toUpperCase(ch) : ch);
            isWordStart = ch == '-';
        }
        return canonical.toString();
    }
}
