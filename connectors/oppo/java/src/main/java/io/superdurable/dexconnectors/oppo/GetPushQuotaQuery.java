// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oppo;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.*;
import java.util.Objects;

final class GetPushQuotaQuery implements Query<GetPushQuotaInput, GetPushQuotaOutput> {
    private static final QueryDefinition DEFINITION =
            OppoClient.definition("getPushQuota", QueryDefinition.class);
    private static final GetPushQuotaOutput EMPTY = new GetPushQuotaOutput(0, 0, 0);
    private final OppoClient client;
    private final Clock clock;

    GetPushQuotaQuery(OppoClient client, Clock clock) {
        this.client = Objects.requireNonNull(client);
        this.clock = Objects.requireNonNull(clock);
    }

    @Override
    public QueryDefinition definition() {
        return DEFINITION;
    }

    @Override
    public QueryAttempt<GetPushQuotaOutput> invoke(Call call, GetPushQuotaInput input)
            throws InterruptedException {
        OppoClient.Credentials credentials = client.resolve(call);
        if (credentials == null
                || !OppoClient.validCredential(credentials.appKey)
                || !OppoClient.validCredential(credentials.masterSecret))
            return failed("defect", FailureKind.AUTHENTICATION, "Invalid connection credentials");
        long timestamp = clock.millis();
        try {
            String appKey = credentials.appKey.reveal();
            byte[] digest =
                    MessageDigest.getInstance("SHA-256")
                            .digest(
                                    (appKey + timestamp + credentials.masterSecret.reveal())
                                            .getBytes(StandardCharsets.UTF_8));
            String form =
                    "app_key="
                            + URLEncoder.encode(appKey, "UTF-8")
                                    .replace("*", "%2A")
                                    .replace("%7E", "~")
                            + "&sign="
                            + hex(digest)
                            + "&timestamp="
                            + timestamp;
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder(
                                    "POST", "https://api.push.oppomobile.com/server/v1/auth")
                            .header("Accept", "application/json")
                            .header("Content-Type", "application/x-www-form-urlencoded")
                            .body(form.getBytes(StandardCharsets.US_ASCII))
                            .build();
            String token;
            try (ProviderHttpResponse response = client.send(request)) {
                QueryAttempt<GetPushQuotaOutput> failure = httpFailure(response);
                if (failure != null) return failure;
                AuthEnvelope envelope = read(response, AuthEnvelope.class);
                if (envelope == null || envelope.code == null) return invalid();
                if (envelope.code != 0) return providerCode(envelope.code, response);
                if (envelope.data == null
                        || envelope.data.auth_token == null
                        || !OppoClient.validCredential(new SecretString(envelope.data.auth_token)))
                    return invalid();
                token = envelope.data.auth_token;
            }
            ProviderHttpRequest quota =
                    ProviderHttpRequest.newBuilder(
                                    "GET",
                                    "https://feedback.push.oppomobile.com/server/v1/feedback/fetch_push_permit")
                            .header("Accept", "application/json")
                            .header("Auth_token", token)
                            .build();
            try (ProviderHttpResponse response = client.send(quota)) {
                QueryAttempt<GetPushQuotaOutput> failure = httpFailure(response);
                if (failure != null) return failure;
                QuotaEnvelope envelope = read(response, QuotaEnvelope.class);
                if (envelope == null || envelope.code == null) return invalid();
                if (envelope.code != 0) return providerCode(envelope.code, response);
                QuotaCounters c = envelope.data;
                if (c == null
                        || c.total_count == null
                        || c.remain_count == null
                        || c.push_count == null
                        || c.total_count < 0
                        || c.remain_count < 0
                        || c.push_count < 0
                        || c.push_count > c.total_count - c.remain_count) return invalid();
                return QueryAttempt.branch(
                        "found",
                        new GetPushQuotaOutput(c.total_count, c.push_count, c.remain_count),
                        Receipt.empty());
            }
        } catch (BodyTooLargeException oversized) {
            return failed(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Response exceeded configured limit");
        } catch (com.fasterxml.jackson.core.JsonProcessingException malformed) {
            return invalid();
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        } catch (java.security.GeneralSecurityException unsupported) {
            return failed("defect", FailureKind.LOCAL_DEFECT, "Signing algorithm unavailable");
        }
    }

    private <T> T read(ProviderHttpResponse response, Class<T> type) throws IOException {
        byte[] body = response.readBoundedBody(client.byteLimit());
        return OppoClient.JSON.readValue(new String(body, StandardCharsets.UTF_8), type);
    }

    private QueryAttempt<GetPushQuotaOutput> httpFailure(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        if (status == 429 || status == 408 || status >= 500)
            return retry(
                    status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                    delay(response));
        return status == 200
                ? null
                : failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "Provider rejected HTTP request");
    }

    private Duration delay(ProviderHttpResponse response) {
        return ProviderHttp.parseRetryAfter(
                response.getHeaders().first("Retry-After"), Instant.now());
    }

    private static String hex(byte[] bytes) {
        StringBuilder result = new StringBuilder(bytes.length * 2);
        for (byte value : bytes) {
            result.append(Character.forDigit((value & 255) >>> 4, 16));
            result.append(Character.forDigit(value & 15, 16));
        }
        return result.toString();
    }

    private static QueryAttempt<GetPushQuotaOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
    }

    private static QueryAttempt<GetPushQuotaOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "oppo", "getPushQuota", "Provider temporarily unavailable"),
                delay);
    }

    private static QueryAttempt<GetPushQuotaOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch, EMPTY, Receipt.empty(), new Failure(kind, "oppo", "getPushQuota", message));
    }

    private QueryAttempt<GetPushQuotaOutput> providerCode(
            long code, ProviderHttpResponse response) {
        if (code == -1 || code == -2 || code == 13)
            return retry(
                    code == -1 ? FailureKind.AVAILABILITY : FailureKind.RATE_LIMIT,
                    delay(response));
        return failed(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                "Provider rejected quota query");
    }

    private static final class AuthEnvelope {
        public Long code;
        public AuthToken data;
    }

    private static final class AuthToken {
        public String auth_token;
    }

    private static final class QuotaEnvelope {
        public Long code;
        public QuotaCounters data;
    }

    private static final class QuotaCounters {
        public Long total_count, push_count, remain_count;
    }
}
