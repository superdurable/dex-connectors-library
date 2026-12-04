// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.getui;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;

final class GetDailyPushReportQuery
        implements Query<GetDailyPushReportInput, GetDailyPushReportOutput> {
    private static final String OPERATION = "getDailyPushReport";
    private static final String ROOT = "https://restapi.getui.com/v2/";
    private static final GetDailyPushReportOutput EMPTY =
            new GetDailyPushReportOutput("", 0, 0, 0, 0, 0, 0);
    private final GetuiClient client;
    private final Clock clock;
    private final QueryDefinition definition =
            GetuiClient.definition(OPERATION, QueryDefinition.class);

    GetDailyPushReportQuery(GetuiClient client, Clock clock) {
        this.client = client;
        this.clock = clock;
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<GetDailyPushReportOutput> invoke(Call call, GetDailyPushReportInput input)
            throws InterruptedException {
        if (input == null || !validDate(input.date))
            return branch("defect", FailureKind.VALIDATION, "Expected a prior YYYY-MM-DD date");
        try {
            GetuiClient.Credentials credentials = client.resolveCredentials(call);
            String fingerprint =
                    GetuiClient.hash(
                            credentials.appId
                                    + "\0"
                                    + credentials.appKey.reveal()
                                    + "\0"
                                    + credentials.masterSecret.reveal());
            DailyReportToken token = tokenFor(credentials, fingerprint);
            byte[] body =
                    exchange(
                            ProviderHttpRequest.newBuilder(
                                            "GET",
                                            ROOT
                                                    + credentials.appId
                                                    + "/report/push/date/"
                                                    + input.date)
                                    .header("Accept", "application/json")
                                    .header("Token", token.value)
                                    .build());
            DailyReportReply report = DailyReportReply.read(body);
            if (report.code == 10001) {
                synchronized (client.tokens) {
                    client.tokens.remove(fingerprint, token);
                }
                return retry(
                        FailureKind.AUTHENTICATION, "Getui report token expired", Duration.ZERO);
            }
            if (report.code != 0)
                return branch(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "Getui rejected report");
            return QueryAttempt.branch("found", report.totals(input.date), Receipt.empty());
        } catch (GetuiClient.CredentialFailure unavailable) {
            return branch("defect", FailureKind.AUTHENTICATION, "Getui credentials unavailable");
        } catch (RequestOutcome provider) {
            return provider.outcome;
        } catch (IOException | IllegalArgumentException malformed) {
            return branch("invalidResponse", FailureKind.PROTOCOL, "Invalid Getui response");
        }
    }

    private boolean validDate(String date) {
        if (date == null || !date.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")) return false;
        try {
            return LocalDate.parse(date)
                    .isBefore(LocalDate.now(clock.withZone(ZoneOffset.ofHours(8))));
        } catch (java.time.DateTimeException invalid) {
            return false;
        }
    }

    private DailyReportToken tokenFor(GetuiClient.Credentials credentials, String fingerprint)
            throws IOException, InterruptedException, RequestOutcome {
        synchronized (client.tokens) {
            DailyReportToken cached = client.tokens.get(fingerprint);
            if (cached != null && cached.validAt(clock.instant())) return cached;
            String timestamp = Long.toString(clock.millis());
            byte[] payload =
                    GetuiClient.JSON.writeValueAsBytes(
                            GetuiClient.JSON
                                    .createObjectNode()
                                    .put("appkey", credentials.appKey.reveal())
                                    .put("timestamp", timestamp)
                                    .put(
                                            "sign",
                                            GetuiClient.hash(
                                                    credentials.appKey.reveal()
                                                            + timestamp
                                                            + credentials.masterSecret.reveal())));
            byte[] body =
                    exchange(
                            ProviderHttpRequest.newBuilder(
                                            "POST", ROOT + credentials.appId + "/auth")
                                    .header("Accept", "application/json")
                                    .header("Content-Type", "application/json;charset=utf-8")
                                    .body(payload)
                                    .build());
            DailyReportReply.Auth response = DailyReportReply.auth(body);
            if (response.code != 0)
                throw new RequestOutcome(
                        branch(
                                "providerRejected",
                                FailureKind.AUTHENTICATION,
                                "Getui rejected authentication"));
            DailyReportToken token = response.token(clock.instant());
            client.tokens.put(fingerprint, token);
            return token;
        }
    }

    private byte[] exchange(ProviderHttpRequest request)
            throws RequestOutcome, InterruptedException {
        try (ProviderHttpResponse response = client.send(request)) {
            int status = response.getStatusCode();
            if (status == 429 || status == 408 || status >= 500) {
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now());
                throw new RequestOutcome(
                        retry(
                                status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                                "Getui temporarily unavailable",
                                delay));
            }
            if (status != 200) {
                FailureKind kind =
                        status == 401
                                ? FailureKind.AUTHENTICATION
                                : status == 403
                                        ? FailureKind.AUTHORIZATION
                                        : FailureKind.PROVIDER_REJECTION;
                throw new RequestOutcome(
                        branch("providerRejected", kind, "Getui rejected request"));
            }
            return response.readBoundedBody(client.byteLimit());
        } catch (BodyTooLargeException oversized) {
            throw new RequestOutcome(
                    branch(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "Getui response exceeded configured limit"));
        } catch (IOException | AddressRefusalException unavailable) {
            throw new RequestOutcome(
                    retry(FailureKind.AVAILABILITY, "Getui request interrupted", Duration.ZERO));
        }
    }

    private static QueryAttempt<GetDailyPushReportOutput> branch(
            String name, FailureKind kind, String message) {
        return QueryAttempt.branch(
                name, EMPTY, Receipt.empty(), new Failure(kind, "getui", OPERATION, message));
    }

    private static QueryAttempt<GetDailyPushReportOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "getui", OPERATION, message), delay);
    }

    private static final class RequestOutcome extends Exception {
        final QueryAttempt<GetDailyPushReportOutput> outcome;

        RequestOutcome(QueryAttempt<GetDailyPushReportOutput> outcome) {
            this.outcome = outcome;
        }
    }
}
