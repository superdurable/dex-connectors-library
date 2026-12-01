// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.whatsappbusiness;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class ListPhoneNumbersOperation implements Query<ListPhoneNumbersInput, PhoneNumbersPage> {
    private final WhatsAppClient client;
    private final QueryDefinition definition =
            WhatsAppClient.definition("listPhoneNumbers", QueryDefinition.class);

    ListPhoneNumbersOperation(WhatsAppClient client) {
        this.client = client;
        definition.validate();
    }

    public QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<PhoneNumbersPage> invoke(Call call, ListPhoneNumbersInput input)
            throws InterruptedException {
        if (input == null
                || !input.businessAccountId.matches("[0-9]{1,40}")
                || !validCursor(input.after)
                || input.after.indexOf('\r') >= 0
                || input.after.indexOf('\n') >= 0
                || input.after.indexOf(0) >= 0)
            return failed("defect", FailureKind.VALIDATION, "Invalid WhatsApp account or cursor");
        SecretString material;
        try {
            material = client.resolve(call);
        } catch (ObjectNotFoundException
                | ReauthorizationRequiredException
                | ConnectionNotSelectedException
                | CredentialBrokerRejectedException
                | IllegalArgumentException invalid) {
            return failed("defect", FailureKind.AUTHENTICATION, "Meta credentials unavailable");
        } catch (IOException | RuntimeException unavailable) {
            return retry(
                    FailureKind.AVAILABILITY,
                    "Meta credentials temporarily unavailable",
                    Duration.ZERO);
        }
        if (material == null || !ProviderHttp.isHeaderSafeCredential(material.reveal()))
            return failed("defect", FailureKind.AUTHENTICATION, "Invalid Meta credentials");
        try (ProviderHttpResponse response =
                client.send(client.request(input, material.reveal()))) {
            int status = response.getStatusCode();
            Duration delay = WhatsAppClient.retryDelay(response);
            byte[] body = null;
            boolean oversized = false;
            try {
                body = response.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException tooLarge) {
                oversized = true;
            } catch (IOException interrupted) {
                /* Classify HTTP status even when its body was interrupted. */
            }
            if (body != null
                    && new String(body, StandardCharsets.UTF_8).contains(material.reveal()))
                return credentialEcho();
            if (status == 429)
                return retry(FailureKind.RATE_LIMIT, "Meta rate limited the request", delay);
            if (status == 408 || status >= 500)
                return retry(FailureKind.AVAILABILITY, "Meta temporarily unavailable", delay);
            if (status >= 400 && body != null) {
                FailureKind kind = GraphReply.retryKind(body);
                if (kind != null) return retry(kind, "Meta deferred the request", delay);
            }
            if (oversized)
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Meta response exceeded the configured limit");
            if (status == 404)
                return failed(
                        "notFound", FailureKind.NOT_FOUND, "WhatsApp Business Account not found");
            if (status != 200)
                return failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "Meta rejected HTTP " + status);
            if (body == null)
                return retry(FailureKind.TRANSPORT, "Meta response interrupted", Duration.ZERO);
            try {
                PhoneNumbersPage page = GraphReply.page(body);
                if (page.nextCursor.contains(material.reveal())) return credentialEcho();
                for (BusinessPhoneNumber n : page.numbers)
                    if (n.id.contains(material.reveal())
                            || n.verifiedName.contains(material.reveal())
                            || n.displayPhoneNumber.contains(material.reveal()))
                        return credentialEcho();
                return QueryAttempt.branch("listed", page, Receipt.empty());
            } catch (IOException invalid) {
                return failed(
                        "invalidResponse",
                        FailureKind.PROTOCOL,
                        "Meta returned invalid phone-number JSON");
            }
        } catch (IOException | AddressRefusalException unavailable) {
            return retry(FailureKind.TRANSPORT, "Meta request failed", Duration.ZERO);
        }
    }

    static boolean validCursor(String cursor) {
        return cursor.length() <= 4096
                && StandardCharsets.UTF_8.newEncoder().canEncode(cursor)
                && cursor.getBytes(StandardCharsets.UTF_8).length <= 4096;
    }

    private static QueryAttempt<PhoneNumbersPage> credentialEcho() {
        return failed("defect", FailureKind.AUTHENTICATION, "Meta response contains credentials");
    }

    private static QueryAttempt<PhoneNumbersPage> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new PhoneNumbersPage(Collections.emptyList(), ""),
                Receipt.empty(),
                new Failure(kind, "whatsapp-business", "listPhoneNumbers", message));
    }

    private static QueryAttempt<PhoneNumbersPage> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "whatsapp-business", "listPhoneNumbers", message), delay);
    }
}
