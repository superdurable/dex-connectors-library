// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.okki;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.Collections;

final class CustomerFieldQuery implements Query<ListCustomerFieldsInput, CustomerFields> {
    private final OkkiClient client;
    private final QueryDefinition definition;

    CustomerFieldQuery(OkkiClient client) {
        this.client = client;
        definition = client.definition();
    }

    public QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<CustomerFields> invoke(Call call, ListCustomerFieldsInput input)
            throws InterruptedException {
        try {
            OkkiCredentials credentials = client.accessCredentials(call);
            if (credentials == null
                    || !credentials.hasClientCredentials()
                    || !validToken(credentials.accessToken.reveal())) return invalidCredentials();
            return read(call, credentials.accessToken.reveal(), true);
        } catch (ReauthorizationRequiredException rejected) {
            return invalidCredentials();
        } catch (IOException
                | io.superdurable.dexconnectors.sdk.projectconfig
                                .RejectedCredentialNotRefreshedException
                        unavailable) {
            return retry(FailureKind.TRANSPORT, "OKKI request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<CustomerFields> read(Call call, String token, boolean canRefresh)
            throws IOException, InterruptedException {
        QueryAttempt<CustomerFields> first;
        try (ProviderHttpResponse response = client.requestFields(token)) {
            first = classify(response);
            if (response.getStatusCode() != 401 || !canRefresh || !client.canRefreshRejectedToken())
                return first;
        }
        try {
            OkkiCredentials replacement = client.renewRejectedToken(call);
            return replacement != null && validToken(replacement.accessToken.reveal())
                    ? read(call, replacement.accessToken.reveal(), false)
                    : first;
        } catch (ReauthorizationRequiredException terminal) {
            return first;
        }
    }

    private QueryAttempt<CustomerFields> classify(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        if (status == 429 || status == 408 || status >= 500)
            return retry(
                    status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                    "OKKI temporarily unavailable",
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now()));
        byte[] bytes;
        try {
            bytes = response.readBoundedBody(client.byteLimit());
        } catch (BodyTooLargeException oversized) {
            return failed(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "OKKI response exceeded configured limit");
        } catch (IOException interrupted) {
            return retry(FailureKind.TRANSPORT, "OKKI response was interrupted", Duration.ZERO);
        }
        if (status != 200)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "OKKI rejected the request");
        try {
            FieldDictionary responseFields = FieldDictionary.parse(bytes);
            if (responseFields.code >= 500)
                return retry(
                        FailureKind.AVAILABILITY, "OKKI reported a transient error", Duration.ZERO);
            if (responseFields.code != 200)
                return failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "OKKI rejected the query");
            return QueryAttempt.branch("listed", responseFields.result(), Receipt.empty(), null);
        } catch (IOException | IllegalArgumentException invalid) {
            return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid OKKI field dictionary");
        }
    }

    private static boolean validToken(String token) {
        return token != null
                && !token.isEmpty()
                && token.length() <= 8192
                && token.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static QueryAttempt<CustomerFields> invalidCredentials() {
        return failed(
                "defect",
                FailureKind.AUTHENTICATION,
                "OKKI credentials are unavailable or invalid");
    }

    private static QueryAttempt<CustomerFields> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new CustomerFields(Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, "okki", "listCustomerFields", message));
    }

    private static QueryAttempt<CustomerFields> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "okki", "listCustomerFields", message), delay);
    }
}
