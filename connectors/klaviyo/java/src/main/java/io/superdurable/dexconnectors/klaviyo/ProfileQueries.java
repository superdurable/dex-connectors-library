// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.klaviyo;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.*;

abstract class ProfileQueries<I, O> implements Query<I, O> {
    final KlaviyoClient client;
    final String operation;
    final String success;
    final O empty;
    private final QueryDefinition definition;

    ProfileQueries(KlaviyoClient client, String operation, String success, O empty) {
        this.client = client;
        this.operation = operation;
        this.success = success;
        this.empty = empty;
        definition = KlaviyoClient.definition(operation, QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    abstract String path(I input);

    abstract O decode(JsonNode root);

    @Override
    public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
        String path = path(input);
        if (path == null) return failed("defect", FailureKind.VALIDATION, "Invalid profile query");
        try (ProviderHttpResponse response = client.send(call, "GET", path, null)) {
            int status = response.getStatusCode();
            if (KlaviyoClient.retries(status))
                return retry(
                        FailureKind.AVAILABILITY,
                        "Klaviyo temporarily unavailable",
                        KlaviyoClient.retryDelay(response));
            if (status == 404 && operation.equals("getProfile"))
                return failed("notFound", FailureKind.NOT_FOUND, "Klaviyo profile not found");
            if (status != 200)
                return failed(
                        "providerRejected",
                        KlaviyoClient.rejection(status),
                        "Klaviyo rejected HTTP " + status);
            byte[] body;
            try {
                body = response.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException error) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Profile response too large");
            } catch (IOException error) {
                return retry(
                        operation.equals("getProfile")
                                ? FailureKind.AVAILABILITY
                                : FailureKind.TRANSPORT,
                        "Profile response interrupted",
                        Duration.ZERO);
            }
            try {
                return QueryAttempt.branch(
                        success, decode(KlaviyoClient.JSON.readTree(body)), Receipt.empty());
            } catch (IOException | IllegalArgumentException error) {
                return failed(
                        "invalidResponse",
                        FailureKind.PROTOCOL,
                        "Invalid Klaviyo profile response");
            }
        } catch (KlaviyoClient.CredentialFailure error) {
            if (error.kind == FailureKind.AVAILABILITY && operation.equals("getProfile"))
                return retry(error.kind, "Credential lookup unavailable", Duration.ZERO);
            return failed("defect", error.kind, "Klaviyo credential lookup failed");
        } catch (IOException error) {
            return retry(FailureKind.TRANSPORT, "Profile request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch, empty, Receipt.empty(), new Failure(kind, "klaviyo", operation, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "klaviyo", operation, message), delay);
    }

    static final class Lookup extends ProfileQueries<GetProfileInput, Profile> {
        Lookup(KlaviyoClient client) {
            super(client, "getProfile", "found", new Profile("", ""));
        }

        String path(GetProfileInput input) {
            if (input == null
                    || blank(input.id)
                    || input.id.chars().anyMatch(c -> "/?&#".indexOf(c) >= 0)) return null;
            StringBuilder result = new StringBuilder("/profiles/");
            for (byte raw : input.id.getBytes(StandardCharsets.UTF_8)) {
                int c = raw & 255;
                if (c < 128 && (Character.isLetterOrDigit(c) || "-._~$&+=:@".indexOf(c) >= 0))
                    result.append((char) c);
                else
                    result.append('%')
                            .append("0123456789ABCDEF".charAt(c >> 4))
                            .append("0123456789ABCDEF".charAt(c & 15));
            }
            return result.toString();
        }

        Profile decode(JsonNode root) {
            return profile(field(root, "data"));
        }
    }

    static final class Directory extends ProfileQueries<ListProfilesInput, ProfilesPage> {
        Directory(KlaviyoClient client) {
            super(client, "listProfiles", "listed", new ProfilesPage(Collections.emptyList(), ""));
        }

        String path(ListProfilesInput input) {
            if (input == null
                    || input.pageSize < 0
                    || input.pageSize > 100
                    || bytes(input.cursor) > 2048
                    || input.cursor.chars().anyMatch(c -> c == 0 || c == 13 || c == 10)
                    || (!input.email.isEmpty()
                            && (bytes(input.email) > 320 || !validEmail(input.email)))) return null;
            StringBuilder path = new StringBuilder("/profiles?fields%5Bprofile%5D=email");
            if (!input.email.isEmpty())
                path.append("&filter=")
                        .append(encode("equals(email,\"" + quotedEmail(input.email) + "\")"));
            if (!input.cursor.isEmpty())
                path.append("&page%5Bcursor%5D=").append(encode(input.cursor));
            return path.append("&page%5Bsize%5D=")
                    .append(input.pageSize == 0 ? 20 : input.pageSize)
                    .toString();
        }

        ProfilesPage decode(JsonNode root) {
            JsonNode data = field(root, "data");
            if (data == null || !data.isArray())
                throw new IllegalArgumentException("Profile list missing");
            List<Profile> rows = new ArrayList<>();
            for (JsonNode row : data) rows.add(profile(row));
            JsonNode links = field(root, "links");
            String next = links == null ? "" : text(field(links, "next"));
            return new ProfilesPage(rows, next.isEmpty() ? "" : cursor(next));
        }
    }

    private static JsonNode field(JsonNode object, String name) {
        if (object == null || !object.isObject())
            throw new IllegalArgumentException("Expected object");
        JsonNode result = null;
        for (Iterator<Map.Entry<String, JsonNode>> it = object.fields(); it.hasNext(); ) {
            Map.Entry<String, JsonNode> item = it.next();
            if (name.equalsIgnoreCase(item.getKey())) result = item.getValue();
        }
        return result == null || result.isNull() ? null : result;
    }

    private static String text(JsonNode value) {
        if (value == null) return "";
        if (!value.isTextual()) throw new IllegalArgumentException("Expected string");
        return value.textValue();
    }

    private static Profile profile(JsonNode row) {
        String id = text(field(row, "id"));
        if (!"profile".equals(text(field(row, "type"))) || id.isEmpty())
            throw new IllegalArgumentException("Missing profile identity");
        JsonNode attrs = field(row, "attributes");
        return new Profile(id, attrs == null ? "" : text(field(attrs, "email")));
    }

    private static String cursor(String next) {
        if (next.chars().anyMatch(c -> c < 32 || c == 127))
            throw new IllegalArgumentException("Invalid pagination link");
        int fragment = next.indexOf('#');
        String link = fragment < 0 ? next : next.substring(0, fragment);
        int query = link.indexOf('?');
        if (query < 0) throw new IllegalArgumentException("Missing pagination cursor");
        URI uri = URI.create(link.substring(0, query));
        if (uri.getRawAuthority() == null
                || !("https".equalsIgnoreCase(uri.getScheme())
                        || "http".equalsIgnoreCase(uri.getScheme())))
            throw new IllegalArgumentException("Invalid pagination link");
        String authority = uri.getRawAuthority();
        String hostPort = authority.substring(authority.lastIndexOf('@') + 1);
        String portPart = hostPort.substring(hostPort.lastIndexOf(']') + 1);
        int colon = portPart.indexOf(':');
        if (colon >= 0 && !portPart.substring(colon + 1).matches("[0-9]*"))
            throw new IllegalArgumentException("Invalid pagination port");
        for (String pair : link.substring(query + 1).split("&")) {
            if (pair.contains(";")) continue;
            String[] parts = pair.split("=", 2);
            String key, value;
            try {
                key = URLDecoder.decode(parts[0], "UTF-8");
                value = parts.length == 2 ? URLDecoder.decode(parts[1], "UTF-8") : "";
            } catch (IllegalArgumentException malformedEscape) {
                continue;
            } catch (UnsupportedEncodingException impossible) {
                throw new AssertionError(impossible);
            }
            if ("page[cursor]".equals(key)) {
                if (value.isEmpty() || bytes(value) > 2048) break;
                return value;
            }
        }
        throw new IllegalArgumentException("Missing pagination cursor");
    }

    static boolean blank(String value) {
        return value == null
                || value.codePoints()
                        .allMatch(c ->
                                Character.isWhitespace(c) || Character.isSpaceChar(c) || c == 0x85);
    }

    static boolean validEmail(String value) {
        if (value == null) return false;
        int at = value.indexOf('@');
        if (at <= 0 || !dotAtom(value.substring(0, at))) return false;
        String domain = value.substring(at + 1);
        if (dotAtom(domain)) return true;
        if (!domain.startsWith("[") || !domain.endsWith("]")) return false;
        String literal = domain.substring(1, domain.length() - 1);
        if (literal.contains(":") && literal.matches("[0-9a-fA-F:.]+")) {
            try {
                InetAddress.getByName(literal);
                return true;
            } catch (UnknownHostException invalid) {
                return false;
            }
        }
        String[] octets = literal.split("\\.", -1);
        if (octets.length != 4) return false;
        for (String octet : octets)
            if (!octet.matches("0|[1-9][0-9]{0,2}") || Integer.parseInt(octet) > 255) return false;
        return true;
    }

    private static boolean dotAtom(String part) {
        if (part.isEmpty() || part.startsWith(".") || part.endsWith(".") || part.contains(".."))
            return false;
        return part.codePoints()
                .allMatch(c ->
                        c >= 128
                                || Character.isLetterOrDigit(c)
                                || ".!#$%&'*+/=?^_`{|}~-".indexOf(c) >= 0);
    }

    private static String quotedEmail(String email) {
        StringBuilder result = new StringBuilder();
        email.codePoints()
                .forEach(c -> {
                    switch (Character.getType(c)) {
                        case Character.CONTROL:
                        case Character.FORMAT:
                        case Character.UNASSIGNED:
                        case Character.PRIVATE_USE:
                        case Character.SPACE_SEPARATOR:
                        case Character.LINE_SEPARATOR:
                        case Character.PARAGRAPH_SEPARATOR:
                            result.append(
                                    String.format(
                                            Locale.ROOT, c <= 0xffff ? "\\u%04x" : "\\U%08x", c));
                            break;
                        default:
                            result.appendCodePoint(c);
                    }
                });
        return result.toString();
    }

    private static int bytes(String value) {
        return value.getBytes(StandardCharsets.UTF_8).length;
    }

    private static String encode(String value) {
        try {
            return URLEncoder.encode(value, "UTF-8").replace("*", "%2A").replace("%7E", "~");
        } catch (UnsupportedEncodingException impossible) {
            throw new AssertionError(impossible);
        }
    }
}
