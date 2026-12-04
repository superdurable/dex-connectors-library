// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.openweathermap;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.function.*;

final class WeatherQuery<O> implements Query<WeatherInput, O> {
    private final OpenWeatherMapClient client;
    private final String operation;
    private final String path;
    private final Supplier<O> empty;
    private final Function<JsonNode, O> decode;
    private final QueryDefinition definition;

    WeatherQuery(
            OpenWeatherMapClient client,
            String operation,
            String path,
            Supplier<O> empty,
            Function<JsonNode, O> decode) {
        this.client = client;
        this.operation = operation;
        this.path = path;
        this.empty = empty;
        this.decode = decode;
        this.definition = OpenWeatherMapClient.definition(operation, QueryDefinition.class);
        definition.validate();
    }

    public QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<O> invoke(Call call, WeatherInput input) throws InterruptedException {
        String coordinates = queryParameters(input);
        if (coordinates == null)
            return failed("defect", FailureKind.VALIDATION, "Invalid OpenWeatherMap query input");
        try (ProviderHttpResponse response =
                client.send(client.resolveKey(call), path, coordinates)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            if (status == 404)
                return failed("notFound", FailureKind.NOT_FOUND, "OpenWeatherMap record not found");
            if (status != 200)
                return failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "OpenWeatherMap rejected the request");
            byte[] bytes = response.readBoundedBody(client.byteLimit());
            try {
                JsonNode wire =
                        OpenWeatherMapClient.JSON.readTree(
                                new String(bytes, StandardCharsets.UTF_8));
                O output = decode.apply(wire);
                return QueryAttempt.branch("found", output, Receipt.empty(), null);
            } catch (IOException | IllegalArgumentException invalid) {
                return failed(
                        "invalidResponse",
                        FailureKind.PROTOCOL,
                        "OpenWeatherMap response is invalid");
            }
        } catch (OpenWeatherMapClient.CredentialFailure invalid) {
            return failed(
                    "defect",
                    FailureKind.AUTHENTICATION,
                    "OpenWeatherMap credentials are unavailable");
        } catch (BodyTooLargeException oversized) {
            return failed(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "OpenWeatherMap response exceeded the configured limit");
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private static String queryParameters(WeatherInput input) {
        if (input == null
                || !Double.isFinite(input.latitude)
                || Math.abs(input.latitude) > 90
                || !Double.isFinite(input.longitude)
                || Math.abs(input.longitude) > 180) return null;
        String units = input.units.isEmpty() ? "standard" : input.units;
        if (!units.equals("standard") && !units.equals("metric") && !units.equals("imperial"))
            return null;
        return "&lat="
                + degrees(input.latitude)
                + "&lon="
                + degrees(input.longitude)
                + "&units="
                + units;
    }

    // Go uses the shortest round-tripping decimal in fixed notation, including for subnormal
    // coordinates.
    private static String degrees(double degrees) {
        if (degrees == 0) return Double.doubleToRawLongBits(degrees) < 0 ? "-0" : "0";
        java.math.BigDecimal exact = new java.math.BigDecimal(degrees);
        for (int digits = 1; digits <= 17; digits++) {
            java.math.BigDecimal candidate =
                    exact.round(
                            new java.math.MathContext(digits, java.math.RoundingMode.HALF_EVEN));
            if (candidate.doubleValue() == degrees)
                return candidate.stripTrailingZeros().toPlainString();
        }
        throw new AssertionError("Unrepresentable finite coordinate");
    }

    private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                empty.get(),
                Receipt.empty(),
                new Failure(kind, "openweathermap", operation, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "openweathermap", operation, "OpenWeatherMap request failed"),
                delay);
    }
}
