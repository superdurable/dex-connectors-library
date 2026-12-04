// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.douyin;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;

import java.io.IOException;
import java.time.*;
import java.util.*;

final class BehaviorSummaryQuery
        implements Query<GetBehaviorSummaryInput, GetBehaviorSummaryOutput> {
    private static final ZoneOffset CHINA = ZoneOffset.ofHours(8);
    private final DouyinClient client;
    private final QueryDefinition definition =
            DouyinClient.definition("getBehaviorSummary", QueryDefinition.class);

    BehaviorSummaryQuery(DouyinClient client) {
        this.client = client;
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<GetBehaviorSummaryOutput> invoke(Call call, GetBehaviorSummaryInput input)
            throws InterruptedException {
        try {
            OffsetDateTime now = client.now().atOffset(CHINA);
            LocalDate date;
            try {
                date = LocalDate.parse(input == null || input.date == null ? "" : input.date);
            } catch (DateTimeException invalid) {
                throw invalidDate();
            }
            LocalDate today = now.toLocalDate();
            if (!date.toString().equals(input.date)
                    || date.isBefore(today.minusDays(90))
                    || date.isAfter(today.minusDays(now.getHour() < 10 ? 2 : 1)))
                throw invalidDate();
            DouyinClient.Credentials account = client.account(call);
            String token = client.tokenFor(account);
            JsonNode report = client.report(token, date.atStartOfDay().toEpochSecond(CHINA));
            Long code = integer(report, "err_no");
            JsonNode sum = field(field(report, "data"), "sum");
            String[] names = {
                "active_user_num", "new_user_num", "total_user_num", "open_time", "share_time"
            };
            Long[] counts = new Long[names.length];
            for (int index = 0; index < names.length; index++)
                counts[index] = integer(sum, names[index]);
            if (code == null) throw protocol();
            if (code == -1) throw retry(FailureKind.AVAILABILITY, Duration.ZERO);
            if (code == 28001008) {
                client.forgetToken(account, token);
                throw retry(FailureKind.AUTHENTICATION, Duration.ZERO);
            }
            if (code != 0)
                throw rejected(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "Douyin rejected the report");
            for (Long count : counts) if (count == null || count < 0) throw protocol();
            return QueryAttempt.branch(
                    "found",
                    new GetBehaviorSummaryOutput(
                            counts[0], counts[1], counts[2], counts[3], counts[4]),
                    Receipt.empty(),
                    null);
        } catch (DouyinClient.CredentialFailure unavailable) {
            return rejected("defect", FailureKind.AUTHENTICATION, "Douyin credentials unavailable")
                    .attempt;
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO).attempt;
        } catch (Rejected failure) {
            return failure.attempt;
        }
    }

    static DouyinClient.CachedToken decodeToken(JsonNode response, Clock clock) throws Rejected {
        JsonNode data = field(response, "data");
        Long code = integer(data, "error_code"), lifetime = integer(data, "expires_in");
        JsonNode token = field(data, "access_token");
        if (code == null || (token != null && !token.isTextual())) throw protocol();
        if (code == 10020) throw retry(FailureKind.RATE_LIMIT, Duration.ZERO);
        if (code != 0)
            throw rejected(
                    "providerRejected",
                    FailureKind.AUTHENTICATION,
                    "Douyin rejected the token request");
        if (token == null
                || !token.textValue().matches("[!-~]{1,1024}")
                || lifetime == null
                || lifetime <= 60
                || lifetime > 86400) throw protocol();
        return new DouyinClient.CachedToken(
                token.textValue(), clock.instant().plusSeconds(lifetime));
    }

    private static JsonNode field(JsonNode object, String name) throws Rejected {
        if (object == null || object.isNull()) return null;
        if (!object.isObject()) throw protocol();
        JsonNode result = null;
        for (Iterator<Map.Entry<String, JsonNode>> it = object.fields(); it.hasNext(); ) {
            Map.Entry<String, JsonNode> entry = it.next();
            if (entry.getKey().equalsIgnoreCase(name)) result = entry.getValue();
        }
        return result == null || result.isNull() ? null : result;
    }

    private static Long integer(JsonNode object, String name) throws Rejected {
        JsonNode value = field(object, name);
        if (value == null) return null;
        if (!value.isIntegralNumber() || !value.canConvertToLong()) throw protocol();
        return value.longValue();
    }

    static final class Rejected extends Exception {
        final QueryAttempt<GetBehaviorSummaryOutput> attempt;

        Rejected(QueryAttempt<GetBehaviorSummaryOutput> attempt) {
            this.attempt = attempt;
        }
    }

    private static Rejected rejected(String branch, FailureKind kind, String message) {
        return new Rejected(
                QueryAttempt.branch(
                        branch,
                        new GetBehaviorSummaryOutput(0, 0, 0, 0, 0),
                        Receipt.empty(),
                        new Failure(kind, "douyin", "getBehaviorSummary", message)));
    }

    private static Rejected retry(FailureKind kind, Duration delay) {
        return new Rejected(
                QueryAttempt.retry(
                        new Failure(
                                kind,
                                "douyin",
                                "getBehaviorSummary",
                                "Douyin request requires retry"),
                        delay));
    }

    private static Rejected invalidDate() {
        return rejected("defect", FailureKind.VALIDATION, "Invalid reporting day");
    }

    static Rejected protocol() {
        return rejected("invalidResponse", FailureKind.PROTOCOL, "Invalid Douyin response");
    }

    static Rejected tooLarge() {
        return rejected(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Response exceeded configured limit");
    }

    static Rejected httpStatus(int status, Duration delay) {
        if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
        if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
        FailureKind kind =
                status == 401
                        ? FailureKind.AUTHENTICATION
                        : status == 403
                                ? FailureKind.AUTHORIZATION
                                : FailureKind.PROVIDER_REJECTION;
        return rejected("providerRejected", kind, "Douyin rejected the request");
    }
}
