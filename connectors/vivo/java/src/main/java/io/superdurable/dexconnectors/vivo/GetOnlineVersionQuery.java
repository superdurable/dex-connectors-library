// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.vivo;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.Objects;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

final class GetOnlineVersionQuery implements Query<GetOnlineVersionInput, GetOnlineVersionOutput> {
    private static final QueryDefinition DEFINITION =
            VivoClient.definition("getOnlineVersion", QueryDefinition.class);
    private static final GetOnlineVersionOutput EMPTY = new GetOnlineVersionOutput("", "", 0);
    private final VivoClient client;
    private final Clock clock;

    GetOnlineVersionQuery(VivoClient client, Clock clock) {
        this.client = Objects.requireNonNull(client);
        this.clock = Objects.requireNonNull(clock);
    }

    @Override
    public QueryDefinition definition() {
        return DEFINITION;
    }

    @Override
    public QueryAttempt<GetOnlineVersionOutput> invoke(Call call, GetOnlineVersionInput input)
            throws InterruptedException {
        if (input == null
                || input.packageName == null
                || input.packageName.length() > 255
                || !input.packageName.matches("[A-Za-z][A-Za-z0-9_]*(\\.[A-Za-z][A-Za-z0-9_]*)+"))
            return failed("defect", FailureKind.VALIDATION, "Invalid Android package name");
        VivoClient.Credentials credentials = client.resolve(call);
        if (credentials == null
                || !VivoClient.validCredential(credentials.account)
                || !VivoClient.validCredential(credentials.secret))
            return failed("defect", FailureKind.AUTHENTICATION, "Invalid connection credentials");
        long timestamp = clock.millis();
        try {
            String account = credentials.account.reveal();
            String message =
                    "account="
                            + account
                            + "&bizParam={\"packageName\":\""
                            + input.packageName
                            + "\"}&timestamp="
                            + timestamp;
            Mac hmac = Mac.getInstance("HmacSHA256");
            hmac.init(
                    new SecretKeySpec(
                            credentials.secret.reveal().getBytes(StandardCharsets.UTF_8),
                            "HmacSHA256"));
            com.fasterxml.jackson.databind.node.ObjectNode payload =
                    VivoClient.JSON
                            .createObjectNode()
                            .put("account", account)
                            .put("timestamp", timestamp)
                            .put(
                                    "sign",
                                    hex(hmac.doFinal(message.getBytes(StandardCharsets.UTF_8))));
            payload.putObject("bizParam").put("packageName", input.packageName);
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder(
                                    "POST",
                                    "https://developer-api.vivo.com.cn/gateway/developer/app/publish/v1/get-online-version")
                            .header("Content-Type", "application/json")
                            .header("Accept", "application/json")
                            .body(VivoClient.JSON.writeValueAsBytes(payload))
                            .build();
            try (ProviderHttpResponse response = client.send(request)) {
                QueryAttempt<GetOnlineVersionOutput> failure = httpFailure(response);
                if (failure != null) return failure;
                VersionEnvelope envelope = read(response, VersionEnvelope.class);
                if (envelope == null || envelope.code == null) return invalid();
                if (envelope.code >= 11001 && envelope.code <= 11004)
                    return QueryAttempt.branch(
                            "noData",
                            new GetOnlineVersionOutput(input.packageName, "", 0),
                            Receipt.empty());
                if (envelope.code == 10003 || envelope.code == 10006 || envelope.code == 500)
                    return retry(FailureKind.AVAILABILITY, Duration.ZERO);
                if (envelope.code != 0)
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "Provider rejected version request");
                VersionData data = envelope.data;
                if (data == null
                        || !input.packageName.equals(data.packageName)
                        || data.versionName == null
                        || data.versionName.isEmpty()
                        || data.versionCode == null) return invalid();
                String text = data.versionCode.asText();
                if (!text.matches("[+-]?[0-9]+")) return invalid();
                long code;
                try {
                    code = Long.parseLong(text);
                } catch (NumberFormatException overflow) {
                    return invalid();
                }
                if (code <= 0) return invalid();
                return QueryAttempt.branch(
                        "found",
                        new GetOnlineVersionOutput(input.packageName, data.versionName, code),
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
        return VivoClient.JSON.readValue(new String(body, StandardCharsets.UTF_8), type);
    }

    private QueryAttempt<GetOnlineVersionOutput> httpFailure(ProviderHttpResponse response) {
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

    private static QueryAttempt<GetOnlineVersionOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
    }

    private static QueryAttempt<GetOnlineVersionOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "vivo", "getOnlineVersion", "Provider temporarily unavailable"),
                delay);
    }

    private static QueryAttempt<GetOnlineVersionOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                EMPTY,
                Receipt.empty(),
                new Failure(kind, "vivo", "getOnlineVersion", message));
    }

    private static final class VersionEnvelope {
        public Long code;
        public VersionData data;
    }

    private static final class VersionData {
        public String packageName;
        public String versionName;
        public JsonNode versionCode;
    }
}
