// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.volcengine;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.MissingNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.*;
import java.time.format.DateTimeFormatter;
import java.util.*;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

final class DescribeRegionsQuery implements Query<DescribeRegionsInput, DescribeRegionsOutput> {
    private static final QueryDefinition DEFINITION =
            VolcengineClient.definition("describeRegions", QueryDefinition.class);
    private static final String EMPTY_HASH =
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855";
    private final VolcengineClient client;
    private final Clock clock;
    private static final DateTimeFormatter DATE =
            DateTimeFormatter.ofPattern("yyyyMMdd'T'HHmmss'Z'", Locale.ROOT)
                    .withZone(ZoneOffset.UTC);

    DescribeRegionsQuery(VolcengineClient client) {
        this(client, Clock.systemUTC());
    }

    DescribeRegionsQuery(VolcengineClient client, Clock clock) {
        this.client = client;
        this.clock = clock;
    }

    @Override
    public QueryDefinition definition() {
        return DEFINITION;
    }

    @Override
    public QueryAttempt<DescribeRegionsOutput> invoke(Call call, DescribeRegionsInput input)
            throws InterruptedException {
        if (input == null
                || input.maxResults < 0
                || input.maxResults > 20
                || input.nextToken.getBytes(StandardCharsets.UTF_8).length > 2048
                || !input.nextToken.isEmpty()
                        && (space(input.nextToken.codePointAt(0))
                                || space(
                                        input.nextToken.codePointBefore(input.nextToken.length()))))
            return failed("defect", FailureKind.VALIDATION, "Invalid region page size or cursor");
        Credentials credentials;
        try {
            credentials = client.resolveCredentials(call);
        } catch (IOException | RuntimeException unavailable) {
            return credentialFailure();
        }
        if (credentials == null
                || !validKey(credentials.accessKeyId.reveal())
                || !validKey(credentials.secretAccessKey.reveal())) return credentialFailure();
        Map<String, String> headers = new TreeMap<>();
        Map<String, List<String>> parameters = new TreeMap<>();
        parameters.put("Action", Collections.singletonList("DescribeRegions"));
        parameters.put("Version", Collections.singletonList("2020-04-01"));
        parameters.put(
                "MaxResults",
                Collections.singletonList(
                        Long.toString(input.maxResults == 0 ? 10 : input.maxResults)));
        if (!input.nextToken.isEmpty())
            parameters.put("NextToken", Collections.singletonList(input.nextToken));
        String query = ProviderHttp.encodeQueryValues(parameters).replace("+", "%20");
        String date = DATE.format(clock.instant());
        String day = date.substring(0, 8);
        String scope = day + "/" + client.region + "/" + client.service + "/request";
        String hash =
                sha256(
                        "GET\n/\n"
                                + query
                                + "\nhost:"
                                + client.signingHost()
                                + "\nx-date:"
                                + date
                                + "\n\nhost;x-date\n"
                                + EMPTY_HASH);
        byte[] signingKey =
                hmac(credentials.secretAccessKey.reveal().getBytes(StandardCharsets.UTF_8), day);
        for (String part : Arrays.asList(client.region, client.service, "request"))
            signingKey = hmac(signingKey, part);
        String signature =
                hex(hmac(signingKey, "HMAC-SHA256\n" + date + "\n" + scope + "\n" + hash));
        headers.put("X-Date", date);
        headers.put("Region", client.region);
        headers.put("Service", client.service);
        headers.put(
                "Authorization",
                "HMAC-SHA256 Credential="
                        + credentials.accessKeyId.reveal()
                        + "/"
                        + scope
                        + ", SignedHeaders=host;x-date, Signature="
                        + signature);
        String path = "/?" + query;
        try (ProviderHttpResponse response = client.getRegions(path, headers)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            byte[] body;
            try {
                body = response.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException large) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "ECS response exceeded the configured limit");
            }
            try {
                return decode(
                        VolcengineClient.JSON.readTree(new String(body, StandardCharsets.UTF_8)),
                        status,
                        delay);
            } catch (IOException invalid) {
                return malformed(status);
            }
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<DescribeRegionsOutput> decode(JsonNode wire, int status, Duration delay) {
        if (wire == null || !wire.isObject()) return malformed(status);
        JsonNode metadata = field(wire, "ResponseMetadata"), result = field(wire, "Result");
        JsonNode error = field(metadata, "Error"),
                code = field(error, "Code"),
                token = field(result, "NextToken"),
                entries = field(result, "Regions");
        if (!metadata.isObject()
                || !absent(error) && !error.isObject()
                || !stringOrAbsent(code)
                || !absent(result) && !result.isObject()
                || !stringOrAbsent(token)
                || !absent(entries) && !entries.isArray()) return malformed(status);
        List<String> ids = new ArrayList<>();
        for (JsonNode entry : entries) {
            if (!entry.isNull() && !entry.isObject()) return malformed(status);
            JsonNode id = field(entry, "RegionId");
            if (!stringOrAbsent(id)) return malformed(status);
            ids.add(id.asText(""));
        }
        String reason = code.asText("");
        if (error.isObject() && reason.isEmpty()) return malformed(status);
        if (!error.isObject() && (!entries.isArray() || ids.size() > 20 || ids.contains("")))
            return malformed(status);
        if (reason.equals("FlowLimitExceeded")) return retry(FailureKind.RATE_LIMIT, delay);
        if (reason.equals("InternalError")) return retry(FailureKind.AVAILABILITY, delay);
        if (status != 200 || !reason.isEmpty()) {
            FailureKind kind = FailureKind.PROVIDER_REJECTION;
            if (status == 401 || reason.contains("Auth") || reason.contains("Signature"))
                kind = FailureKind.AUTHENTICATION;
            else if (status == 403 || reason.contains("Permission"))
                kind = FailureKind.AUTHORIZATION;
            else if (status == 400) kind = FailureKind.VALIDATION;
            return failed("providerRejected", kind, "ECS rejected DescribeRegions");
        }
        return QueryAttempt.branch(
                "listed", new DescribeRegionsOutput(ids, token.asText("")), Receipt.empty(), null);
    }

    private static JsonNode field(JsonNode node, String name) {
        JsonNode selected = MissingNode.getInstance();
        Iterator<Map.Entry<String, JsonNode>> fields = node.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            if (name.equalsIgnoreCase(field.getKey())) selected = field.getValue();
        }
        return selected;
    }

    private static boolean absent(JsonNode node) {
        return node.isMissingNode() || node.isNull();
    }

    private static boolean stringOrAbsent(JsonNode node) {
        return absent(node) || node.isTextual();
    }

    private static boolean validKey(String key) {
        return !key.isEmpty()
                && key.length() <= 512
                && key.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static boolean space(int c) {
        return c >= 9 && c <= 13 || c == 0x85 || Character.isSpaceChar(c);
    }

    private static String sha256(String text) {
        try {
            return hex(
                    MessageDigest.getInstance("SHA-256")
                            .digest(text.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException unavailable) {
            throw new IllegalStateException(unavailable);
        }
    }

    private static byte[] hmac(byte[] key, String message) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(key, "HmacSHA256"));
            return mac.doFinal(message.getBytes(StandardCharsets.UTF_8));
        } catch (GeneralSecurityException unavailable) {
            throw new IllegalStateException(unavailable);
        }
    }

    private static String hex(byte[] bytes) {
        StringBuilder output = new StringBuilder(bytes.length * 2);
        for (byte b : bytes) {
            output.append(Character.forDigit((b >>> 4) & 15, 16))
                    .append(Character.forDigit(b & 15, 16));
        }
        return output.toString();
    }

    private QueryAttempt<DescribeRegionsOutput> credentialFailure() {
        return failed("defect", FailureKind.AUTHENTICATION, "ECS credentials unavailable");
    }

    private QueryAttempt<DescribeRegionsOutput> malformed(int status) {
        if (status != 200)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "ECS rejected the request with HTTP " + status);
        return failed(
                "invalidResponse",
                FailureKind.PROTOCOL,
                "ECS returned an invalid regions response");
    }

    private QueryAttempt<DescribeRegionsOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new DescribeRegionsOutput(Collections.emptyList(), ""),
                Receipt.empty(),
                new Failure(kind, "volcengine", "describeRegions", message));
    }

    private QueryAttempt<DescribeRegionsOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(
                        kind, "volcengine", "describeRegions", "ECS region query must be retried"),
                delay);
    }
}
