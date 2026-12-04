// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qiniu;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Base64;
import java.util.Collections;
import java.util.List;
import java.util.Locale;
import java.util.Objects;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

final class ListBucketsQuery implements Query<ListBucketsInput, ListBucketsOutput> {
    private static final QueryDefinition DEFINITION =
            QiniuClient.definition("listBuckets", QueryDefinition.class);
    private static final ListBucketsOutput EMPTY = new ListBucketsOutput(Collections.emptyList());
    private final QiniuClient client;
    private final Clock clock;

    ListBucketsQuery(QiniuClient client, Clock clock) {
        this.client = Objects.requireNonNull(client);
        this.clock = Objects.requireNonNull(clock);
    }

    @Override
    public QueryDefinition definition() {
        return DEFINITION;
    }

    @Override
    public QueryAttempt<ListBucketsOutput> invoke(Call call, ListBucketsInput input)
            throws InterruptedException {
        QiniuClient.Credentials credentials = client.resolve(call);
        if (credentials == null
                || !validKey(credentials.accessKey.reveal())
                || !validKey(credentials.secretKey.reveal()))
            return failed(
                    "defect",
                    FailureKind.AUTHENTICATION,
                    "Connection credentials are unavailable or invalid");
        String date = SIGNING_DATE.format(clock.instant());
        String canonical =
                "GET "
                        + client.bucketsUrl.getRawPath()
                        + "\nHost: "
                        + client.bucketsUrl.getRawAuthority()
                        + "\nX-Qiniu-Date: "
                        + date
                        + "\n\n";
        try {
            Mac mac = Mac.getInstance("HmacSHA1");
            mac.init(
                    new SecretKeySpec(
                            credentials.secretKey.reveal().getBytes(StandardCharsets.US_ASCII),
                            "HmacSHA1"));
            String signature =
                    Base64.getUrlEncoder()
                            .encodeToString(
                                    mac.doFinal(canonical.getBytes(StandardCharsets.UTF_8)));
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("GET", client.bucketsUrl.toASCIIString())
                            .header("Accept", "application/json")
                            .header("X-Qiniu-Date", date)
                            .header(
                                    "Authorization",
                                    "Qiniu " + credentials.accessKey.reveal() + ":" + signature)
                            .build();
            try (ProviderHttpResponse response = client.send(request)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500) {
                    Duration delay =
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now());
                    return retry(
                            status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                            delay);
                }
                if (status != 200) {
                    FailureKind kind =
                            status == 401
                                    ? FailureKind.AUTHENTICATION
                                    : status == 403
                                            ? FailureKind.AUTHORIZATION
                                            : FailureKind.PROVIDER_REJECTION;
                    return failed(
                            "providerRejected",
                            kind,
                            "Qiniu rejected the request with HTTP " + status);
                }
                byte[] body = response.readBoundedBody(client.byteLimit());
                return decode(body);
            }
        } catch (BodyTooLargeException oversized) {
            return failed(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Qiniu response exceeded the configured limit");
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        } catch (java.security.GeneralSecurityException unsupported) {
            throw new IllegalStateException("Qiniu requires HMAC-SHA1", unsupported);
        }
    }

    private static final DateTimeFormatter SIGNING_DATE =
            DateTimeFormatter.ofPattern("uuuuMMdd'T'HHmmss'Z'", Locale.ROOT)
                    .withZone(ZoneOffset.UTC);

    private static boolean validKey(String key) {
        return key.matches("[!-9;-~]{1,256}");
    }

    private static QueryAttempt<ListBucketsOutput> decode(byte[] body) {
        try {
            JsonNode names =
                    QiniuClient.JSON
                            .reader()
                            .with(DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
                            .readTree(new String(body, StandardCharsets.UTF_8));
            if (names == null || !names.isArray()) return invalid();
            List<String> buckets = new ArrayList<>(names.size());
            for (JsonNode item : names) {
                if (!item.isTextual()) return invalid();
                String name = item.textValue().replaceAll("[\\x{D800}-\\x{DFFF}]", "\uFFFD");
                if (name.isEmpty() || name.getBytes(StandardCharsets.UTF_8).length > 255)
                    return invalid();
                buckets.add(name);
            }
            return QueryAttempt.branch("listed", new ListBucketsOutput(buckets), Receipt.empty());
        } catch (JsonProcessingException invalidJson) {
            return invalid();
        }
    }

    private static QueryAttempt<ListBucketsOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
    }

    private static QueryAttempt<ListBucketsOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "qiniu", "listBuckets", "Provider temporarily unavailable"),
                delay);
    }

    private static QueryAttempt<ListBucketsOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch, EMPTY, Receipt.empty(), new Failure(kind, "qiniu", "listBuckets", message));
    }
}
