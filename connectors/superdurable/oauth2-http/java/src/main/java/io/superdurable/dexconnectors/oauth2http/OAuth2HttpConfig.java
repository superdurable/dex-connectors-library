// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oauth2http;

import com.fasterxml.jackson.databind.JsonNode;

import java.net.URI;
import java.time.Duration;
import java.util.*;

/** Validated, non-secret connection settings used by the API and OAuth transports. */
public final class OAuth2HttpConfig {
    final URI apiBase;
    final int maxBodyBytes;
    final Duration requestTimeout;
    final Map<String, Object> grantSettings;

    /**
     * Configure the named OAuth endpoints, scopes, API base, and transport bounds. A null timeout,
     * zero body limit, or blank auth method selects the manifest default.
     */
    public OAuth2HttpConfig(
            String authorizationEndpoint,
            String tokenEndpoint,
            List<String> scopes,
            String tokenEndpointAuthMethod,
            String apiBaseUrl,
            long maxBodyBytes,
            Duration requestTimeout) {
        RequestPlan.httpUrl(authorizationEndpoint);
        RequestPlan.httpUrl(tokenEndpoint);
        if (scopes == null
                || scopes.isEmpty()
                || scopes.stream()
                        .anyMatch(
                                scope ->
                                        scope == null
                                                || scope.isEmpty()
                                                || scope.chars().anyMatch(Character::isWhitespace)))
            throw new IllegalArgumentException(
                    "The OAuth connection requires nonblank scope entries");
        String authMethod =
                tokenEndpointAuthMethod == null || tokenEndpointAuthMethod.isEmpty()
                        ? "client_secret_post"
                        : tokenEndpointAuthMethod;
        if (!"client_secret_post".equals(authMethod) && !"client_secret_basic".equals(authMethod))
            throw new IllegalArgumentException(
                    "Invalid OAuth token endpoint authentication method");
        URI candidate = RequestPlan.httpUrl(apiBaseUrl);
        if (candidate.getRawQuery() != null)
            throw new IllegalArgumentException("The API base URL cannot contain a query");
        this.apiBase = RequestPlan.httpUrl(candidate.toASCIIString().replaceFirst("/+$", ""));
        long limit = maxBodyBytes == 0 ? 1L << 20 : maxBodyBytes;
        if (limit < 1 || limit >= Integer.MAX_VALUE)
            throw new IllegalArgumentException("HTTP body limit must fit in a Java byte array");
        this.maxBodyBytes = (int) limit;
        this.requestTimeout =
                requestTimeout == null || requestTimeout.isZero()
                        ? Duration.ofSeconds(12)
                        : requestTimeout;
        if (this.requestTimeout.compareTo(Duration.ofSeconds(1)) < 0
                || this.requestTimeout.compareTo(Duration.ofHours(1)) > 0)
            throw new IllegalArgumentException(
                    "The request timeout must be between one second and one hour");
        Map<String, Object> settings = new HashMap<>();
        settings.put("authorizationEndpoint", authorizationEndpoint);
        settings.put("tokenEndpoint", tokenEndpoint);
        settings.put("scopes", String.join(" ", scopes));
        settings.put("tokenEndpointAuthMethod", authMethod);
        settings.put("requestTimeout", this.requestTimeout.toNanos());
        this.grantSettings = Collections.unmodifiableMap(settings);
    }

    static OAuth2HttpConfig fromProjectSettings(JsonNode object) {
        Set<String> names =
                new HashSet<>(
                        Arrays.asList(
                                "authorizationEndpoint",
                                "tokenEndpoint",
                                "scopes",
                                "tokenEndpointAuthMethod",
                                "apiBaseUrl",
                                "maxBodyBytes",
                                "requestTimeout"));
        object.fieldNames()
                .forEachRemaining(
                        name -> {
                            if (!names.contains(name))
                                throw new IllegalArgumentException(
                                        "Unknown OAuth connection setting");
                        });
        JsonNode scopeEntries = object.path("scopes");
        if (!scopeEntries.isArray()) throw new IllegalArgumentException("Invalid OAuth scopes");
        List<String> scopes = new ArrayList<>();
        for (JsonNode value : scopeEntries) {
            if (!value.isTextual()) throw new IllegalArgumentException("Invalid OAuth scope");
            scopes.add(value.textValue());
        }
        return new OAuth2HttpConfig(
                text(object, "authorizationEndpoint"),
                text(object, "tokenEndpoint"),
                scopes,
                text(object, "tokenEndpointAuthMethod"),
                text(object, "apiBaseUrl"),
                positiveSetting(object.path("maxBodyBytes"), 0),
                Duration.ofNanos(timeoutNanos(object.path("requestTimeout"), 0)));
    }

    private static String text(JsonNode object, String field) {
        JsonNode value = object.path(field);
        if (value.isMissingNode() || value.isNull()) return "";
        if (!value.isTextual())
            throw new IllegalArgumentException("Invalid OAuth connection setting");
        return value.textValue();
    }

    private static final java.util.regex.Pattern DURATION_PART =
            java.util.regex.Pattern.compile(
                    "([0-9]+(?:\\.[0-9]*)?|\\.[0-9]+)(ns|us|µs|μs|ms|s|m|h)");

    private static long timeoutNanos(JsonNode value, long fallback) {
        if (!value.isTextual()) return positiveSetting(value, fallback);
        String source = value.textValue();
        if (source.isEmpty() || source.equals("0") || source.equals("+0")) return fallback;
        java.util.regex.Matcher parts = DURATION_PART.matcher(source);
        long nanos = 0;
        int offset = source.startsWith("+") ? 1 : 0;
        if (offset == source.length())
            throw new IllegalArgumentException("Invalid OAuth 2.0 HTTP timeout");
        try {
            while (offset < source.length()) {
                parts.region(offset, source.length());
                if (!parts.lookingAt())
                    throw new IllegalArgumentException("Invalid OAuth 2.0 HTTP timeout");
                long scale;
                switch (parts.group(2)) {
                    case "h":
                        scale = 3600000000000L;
                        break;
                    case "m":
                        scale = 60000000000L;
                        break;
                    case "s":
                        scale = 1000000000L;
                        break;
                    case "ms":
                        scale = 1000000;
                        break;
                    case "ns":
                        scale = 1;
                        break;
                    default:
                        scale = 1000;
                }
                long component =
                        new java.math.BigDecimal(parts.group(1))
                                .multiply(java.math.BigDecimal.valueOf(scale))
                                .toBigInteger()
                                .longValueExact();
                nanos = Math.addExact(nanos, component);
                offset = parts.end();
            }
        } catch (ArithmeticException overflow) {
            throw new IllegalArgumentException("Invalid OAuth 2.0 HTTP timeout", overflow);
        }
        return nanos == 0 ? fallback : nanos;
    }

    private static long positiveSetting(JsonNode value, long fallback) {
        if (value.isMissingNode()
                || value.isNull()
                || (value.isTextual() && value.textValue().isEmpty())) return fallback;
        if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid OAuth 2.0 HTTP numeric setting");
        return value.longValue() == 0 ? fallback : value.longValue();
    }
}
