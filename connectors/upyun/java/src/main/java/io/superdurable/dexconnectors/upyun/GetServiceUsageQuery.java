// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.upyun;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.*;
import java.time.format.DateTimeFormatter;
import java.util.Base64;
import java.util.Locale;
import java.util.Objects;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

final class GetServiceUsageQuery implements Query<GetServiceUsageInput, GetServiceUsageOutput> {
    private static final QueryDefinition DEFINITION =
            UpyunClient.definition("getServiceUsage", QueryDefinition.class);
    private static final GetServiceUsageOutput EMPTY = new GetServiceUsageOutput(0);
    private final UpyunClient client;
    private final Clock clock;

    GetServiceUsageQuery(UpyunClient client, Clock clock) {
        this.client = Objects.requireNonNull(client);
        this.clock = Objects.requireNonNull(clock);
    }

    @Override
    public QueryDefinition definition() {
        return DEFINITION;
    }

    @Override
    public QueryAttempt<GetServiceUsageOutput> invoke(Call call, GetServiceUsageInput input)
            throws InterruptedException {
        UpyunClient.Credentials credentials = client.resolve(call);
        if (credentials == null
                || !credentials.operator.matches("[!-9;-~]{1,128}")
                || credentials.password.reveal().isEmpty())
            return failed("defect", FailureKind.AUTHENTICATION, "Invalid operator credentials");
        try {
            String date = HTTP_DATE.format(clock.instant());
            String target = client.usageUrl.getRawPath() + "?usage";
            byte[] digest =
                    MessageDigest.getInstance("MD5")
                            .digest(credentials.password.reveal().getBytes(StandardCharsets.UTF_8));
            Mac mac = Mac.getInstance("HmacSHA1");
            mac.init(
                    new SecretKeySpec(hex(digest).getBytes(StandardCharsets.US_ASCII), "HmacSHA1"));
            String signature =
                    Base64.getEncoder()
                            .encodeToString(
                                    mac.doFinal(
                                            ("GET&" + target + "&" + date)
                                                    .getBytes(StandardCharsets.US_ASCII)));
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("GET", client.usageUrl.toASCIIString())
                            .header("Date", date)
                            .header(
                                    "Authorization",
                                    "UPYUN " + credentials.operator + ":" + signature)
                            .build();
            try (ProviderHttpResponse response = client.send(request)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500)
                    return retry(
                            status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                            delay(response));
                String text =
                        new String(
                                response.readBoundedBody(client.byteLimit()),
                                StandardCharsets.UTF_8);
                if (status != 200)
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "UPYUN rejected the usage query");
                text = text.replaceAll("(?U)^\\s+|\\s+$", "");
                if (!text.matches("[+-]?[0-9]+")) return invalid();
                long bytes = Long.parseLong(text);
                return bytes < 0
                        ? invalid()
                        : QueryAttempt.branch(
                                "read", new GetServiceUsageOutput(bytes), Receipt.empty());
            }
        } catch (BodyTooLargeException oversized) {
            return failed(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Response exceeded configured limit");
        } catch (NumberFormatException malformed) {
            return invalid();
        } catch (IOException unavailable) {
            return retry(FailureKind.TRANSPORT, Duration.ZERO);
        } catch (java.security.GeneralSecurityException unsupported) {
            return failed("defect", FailureKind.LOCAL_DEFECT, "Signing algorithm unavailable");
        }
    }

    private static final DateTimeFormatter HTTP_DATE =
            DateTimeFormatter.ofPattern("EEE, dd MMM uuuu HH:mm:ss 'GMT'", Locale.US)
                    .withZone(ZoneOffset.UTC);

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

    private static QueryAttempt<GetServiceUsageOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
    }

    private static QueryAttempt<GetServiceUsageOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "upyun", "getServiceUsage", "Provider temporarily unavailable"),
                delay);
    }

    private static QueryAttempt<GetServiceUsageOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                EMPTY,
                Receipt.empty(),
                new Failure(kind, "upyun", "getServiceUsage", message));
    }
}
