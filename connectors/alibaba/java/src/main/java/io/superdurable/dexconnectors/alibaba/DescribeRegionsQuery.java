// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alibaba;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.MissingNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.*;
import java.util.*;
import java.util.function.Supplier;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

final class DescribeRegionsQuery implements Query<DescribeRegionsInput, DescribeRegionsOutput> {
    private static final QueryDefinition DEFINITION =
            AlibabaClient.definition("describeRegions", QueryDefinition.class);
    private static final String EMPTY_HASH =
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855";
    private final AlibabaClient client;
    private final Clock clock;
    private static final String SIGNED_HEADERS =
            "host;x-acs-action;x-acs-content-sha256;x-acs-date;x-acs-signature-nonce;x-acs-version";
    private static final SecureRandom RANDOM = new SecureRandom();
    private final Supplier<byte[]> nonceSource;

    DescribeRegionsQuery(AlibabaClient client) {
        this(client, Clock.systemUTC(), DescribeRegionsQuery::newNonce);
    }

    DescribeRegionsQuery(AlibabaClient client, Clock clock, Supplier<byte[]> nonceSource) {
        this.client = client;
        this.clock = clock;
        this.nonceSource = nonceSource;
    }

    private static byte[] newNonce() {
        byte[] nonce = new byte[16];
        RANDOM.nextBytes(nonce);
        return nonce;
    }

    @Override
    public QueryDefinition definition() {
        return DEFINITION;
    }

    @Override
    public QueryAttempt<DescribeRegionsOutput> invoke(Call call, DescribeRegionsInput input)
            throws InterruptedException {
        Credentials credentials;
        try {
            credentials = client.resolveCredentials(call);
        } catch (IOException | RuntimeException unavailable) {
            return credentialFailure();
        }
        if (credentials == null
                || !validKey(credentials.accessKeyId.reveal())
                || !validKey(credentials.accessKeySecret.reveal())) return credentialFailure();
        Map<String, String> headers = new TreeMap<>();
        byte[] bytes;
        try {
            bytes = nonceSource.get();
        } catch (RuntimeException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
        if (bytes == null || bytes.length != 16)
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        String nonce = hex(bytes);
        String date = clock.instant().truncatedTo(java.time.temporal.ChronoUnit.SECONDS).toString();
        headers.put("X-Acs-Date", date);
        headers.put("X-Acs-Signature-Nonce", nonce);
        headers.put("X-Acs-Action", "DescribeRegions");
        headers.put("X-Acs-Version", "2014-05-26");
        headers.put("X-Acs-Content-Sha256", EMPTY_HASH);
        String canonicalHeaders =
                "host:"
                        + client.signingHost()
                        + "\nx-acs-action:DescribeRegions\nx-acs-content-sha256:"
                        + EMPTY_HASH
                        + "\nx-acs-date:"
                        + date
                        + "\nx-acs-signature-nonce:"
                        + nonce
                        + "\nx-acs-version:2014-05-26\n";
        String hash =
                sha256("GET\n/\n\n" + canonicalHeaders + "\n" + SIGNED_HEADERS + "\n" + EMPTY_HASH);
        String signature =
                hex(
                        hmac(
                                credentials
                                        .accessKeySecret
                                        .reveal()
                                        .getBytes(StandardCharsets.UTF_8),
                                "ACS3-HMAC-SHA256\n" + hash));
        headers.put(
                "Authorization",
                "ACS3-HMAC-SHA256 Credential="
                        + credentials.accessKeyId.reveal()
                        + ",SignedHeaders="
                        + SIGNED_HEADERS
                        + ",Signature="
                        + signature);
        String path = "/";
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
                        AlibabaClient.JSON.readTree(new String(body, StandardCharsets.UTF_8)),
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
        if (wire == null || !wire.isObject() && !wire.isNull()) return malformed(status);
        JsonNode code = field(wire, "Code"),
                regions = field(wire, "Regions"),
                entries = field(regions, "Region");
        if (!stringOrAbsent(code)
                || !absent(regions) && !regions.isObject()
                || !absent(entries) && !entries.isArray()) return malformed(status);
        List<ECSRegion> output = new ArrayList<>();
        boolean valid = true;
        for (JsonNode entry : entries) {
            if (!entry.isObject() && !entry.isNull()) return malformed(status);
            JsonNode id = field(entry, "RegionId"),
                    name = field(entry, "LocalName"),
                    endpoint = field(entry, "RegionEndpoint"),
                    state = field(entry, "Status");
            if (!stringOrAbsent(id)
                    || !stringOrAbsent(name)
                    || !stringOrAbsent(endpoint)
                    || !stringOrAbsent(state)) return malformed(status);
            if (id.asText("").isEmpty()
                    || name.asText("").isEmpty()
                    || endpoint.asText("").isEmpty()
                    || !("soldOut".equals(state.textValue())
                            || "available".equals(state.textValue()))) valid = false;
            else
                output.add(
                        new ECSRegion(
                                id.textValue(),
                                name.textValue(),
                                endpoint.textValue(),
                                state.textValue()));
        }
        if (code.asText("").startsWith("Throttling")) return retry(FailureKind.RATE_LIMIT, delay);
        if (status != 200 || !code.asText("").isEmpty())
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "ECS rejected the regions request");
        if (!entries.isArray() || !valid) return malformed(status);
        return QueryAttempt.branch(
                "fetched", new DescribeRegionsOutput(output), Receipt.empty(), null);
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
        return failed(
                "invalidResponse",
                FailureKind.PROTOCOL,
                "ECS returned an invalid regions response");
    }

    private QueryAttempt<DescribeRegionsOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new DescribeRegionsOutput(Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, "alibaba", "describeRegions", message));
    }

    private QueryAttempt<DescribeRegionsOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "alibaba", "describeRegions", "ECS region query must be retried"),
                delay);
    }
}
