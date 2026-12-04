// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webhook;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

final class SendEventOperation implements Mutation<SendEventInput, SendEventOutput> {
    private final WebhookClient client;

    SendEventOperation(WebhookClient client) {
        this.client = client;
    }

    public MutationDefinition definition() {
        return WebhookClient.DEFINITION;
    }

    public String idempotencyKey(CallId id, SendEventInput input) {
        return "msg_" + id.value().replace("-", "");
    }

    public MutationAttempt<SendEventOutput> invoke(Call call, SendEventInput input)
            throws InterruptedException {
        String id = call.getIdempotencyKey();
        boolean prior = call.getContext() != null && call.getContext().getAttempt() > 1;
        if (client.url.isEmpty() || input == null || input.payload == null)
            return defect(
                    prior, id, FailureKind.VALIDATION, "Missing webhook delivery URL or payload");
        byte[] body;
        try {
            body = WebhookClient.JSON.writeValueAsBytes(input.payload);
        } catch (IOException invalid) {
            return defect(prior, id, FailureKind.VALIDATION, "Invalid webhook payload");
        }
        if (body.length > client.maxBodyBytes)
            return defect(
                    prior,
                    id,
                    FailureKind.VALIDATION,
                    "Webhook payload exceeds the configured limit");
        SecretString secret;
        try {
            secret = client.credentials.resolve(call);
        } catch (ObjectNotFoundException
                | ReauthorizationRequiredException
                | ConnectionNotSelectedException
                | CredentialBrokerRejectedException
                | IllegalArgumentException terminal) {
            return defect(
                    prior, id, FailureKind.AUTHENTICATION, "Webhook signing secret unavailable");
        } catch (IOException | RuntimeException unavailable) {
            return retry(
                    FailureKind.AVAILABILITY,
                    "Webhook credentials temporarily unavailable",
                    Duration.ZERO);
        }
        if (secret == null || secret.reveal().isEmpty())
            return defect(
                    prior, id, FailureKind.AUTHENTICATION, "Webhook signing secret unavailable");
        String stamp = Long.toString(client.clock.instant().getEpochSecond());
        String signature;
        try {
            signature = signature(secret.reveal(), id, stamp, body);
        } catch (IllegalArgumentException invalid) {
            return defect(
                    prior, id, FailureKind.VALIDATION, "Invalid Standard Webhooks signing secret");
        }
        ProviderHttpRequest request =
                ProviderHttpRequest.newBuilder("POST", client.url)
                        .header("Content-Type", "application/json")
                        .header("Webhook-Id", id)
                        .header("Webhook-Timestamp", stamp)
                        .header("Webhook-Signature", "v1," + signature)
                        .body(body)
                        .build();
        try (ProviderHttpResponse response = client.http.send(request)) {
            int status = response.getStatusCode();
            Instant observed = client.clock.instant();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), observed);
            SendEventOutput output = new SendEventOutput(id, status);
            Receipt receipt =
                    Receipt.newBuilder()
                            .provider("webhook")
                            .providerObjectId(id)
                            .observedAt(Rfc3339NanoTimestamp.fromInstant(observed))
                            .build();
            if (status >= 200 && status < 300)
                return MutationAttempt.branch("delivered", output, receipt, null);
            FailureKind kind;
            switch (status) {
                case 408:
                case 429:
                    kind = FailureKind.RATE_LIMIT;
                    break;
                case 409:
                    kind = FailureKind.CONFLICT;
                    break;
                case 425:
                    kind = FailureKind.AVAILABILITY;
                    break;
                case 400:
                case 401:
                case 403:
                case 404:
                case 411:
                case 413:
                case 414:
                case 415:
                case 422:
                    if (!prior) {
                        kind =
                                status == 401
                                        ? FailureKind.AUTHENTICATION
                                        : status == 403
                                                ? FailureKind.AUTHORIZATION
                                                : status == 404
                                                        ? FailureKind.NOT_FOUND
                                                        : FailureKind.PROVIDER_REJECTION;
                        return MutationAttempt.branch(
                                "rejected",
                                output,
                                receipt,
                                failure(kind, "Receiver rejected the webhook"));
                    }
                    kind = FailureKind.PROTOCOL;
                    break;
                default:
                    kind = status >= 500 ? FailureKind.AVAILABILITY : FailureKind.PROTOCOL;
            }
            return retry(kind, "Retry webhook delivery with the same webhook ID", delay);
        } catch (IOException | AddressRefusalException error) {
            boolean unsent =
                    error instanceof AddressRefusalException
                            || error instanceof ProviderTransportException
                                    && ((ProviderTransportException) error).isProvablyNotSent();
            return retry(
                    unsent ? FailureKind.AVAILABILITY : FailureKind.TRANSPORT,
                    "Webhook receiver unavailable",
                    Duration.ZERO);
        }
    }

    private static String signature(String secret, String id, String stamp, byte[] body) {
        return Base64.getEncoder()
                .encodeToString(standardSignature(signingKey(secret), id, stamp, body));
    }

    static byte[] signingKey(String secret) {
        if (secret.startsWith("whsec_")) {
            String encoded = secret.substring(6).replace("\r", "").replace("\n", "");
            if (encoded.isEmpty() || encoded.length() % 4 != 0)
                throw new IllegalArgumentException("Invalid webhook signing key");
            return Base64.getDecoder().decode(encoded);
        }
        return secret.getBytes(StandardCharsets.UTF_8);
    }

    static byte[] standardSignature(byte[] key, String id, String stamp, byte[] body) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(key, "HmacSHA256"));
            mac.update((id + "." + stamp + ".").getBytes(StandardCharsets.UTF_8));
            return mac.doFinal(body);
        } catch (java.security.GeneralSecurityException unavailable) {
            throw new IllegalStateException("HMAC-SHA256 unavailable", unavailable);
        }
    }

    private static MutationAttempt<SendEventOutput> defect(
            boolean prior, String id, FailureKind kind, String text) {
        return prior
                ? retry(kind, text, Duration.ZERO)
                : MutationAttempt.branch(
                        "defect",
                        new SendEventOutput(id, null),
                        Receipt.empty(),
                        failure(kind, text));
    }

    private static Failure failure(FailureKind kind, String text) {
        return new Failure(kind, "webhook", "sendEvent", text);
    }

    private static MutationAttempt<SendEventOutput> retry(
            FailureKind kind, String text, Duration delay) {
        return MutationAttempt.retry(failure(kind, text), delay);
    }
}
