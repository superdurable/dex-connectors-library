// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amap;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class GeocodingQuery implements Query<GeocodeAddressInput, GeocodeAddressOutput> {
    private final AmapClient client;
    private final QueryDefinition definition;

    GeocodingQuery(AmapClient client) {
        this.client = client;
        definition = AmapClient.definition("geocodeAddress", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<GeocodeAddressOutput> invoke(Call call, GeocodeAddressInput input)
            throws InterruptedException {
        if (input == null
                || input.address.codePoints().allMatch(GeocodingQuery::isBlankCharacter)
                || input.address.getBytes(StandardCharsets.UTF_8).length > 512
                || input.city.getBytes(StandardCharsets.UTF_8).length > 128)
            return failed("defect", FailureKind.VALIDATION, "Invalid address or city");
        try (ProviderHttpResponse response = client.send(call, input)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            if (status != 200)
                return failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "Provider rejected geocoding request");
            byte[] body;
            try {
                body = response.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Response exceeded configured limit");
            }
            try {
                JsonNode wire = AmapClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                if (wire == null || !wire.isObject()) throw new IllegalArgumentException();
                return decodeResponse(wire, delay);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
            }
        } catch (AmapClient.CredentialFailure invalid) {
            return failed(
                    "defect", FailureKind.AUTHENTICATION, "Connection credentials unavailable");
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<GeocodeAddressOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new GeocodeAddressOutput(Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, "amap", "geocodeAddress", message));
    }

    private QueryAttempt<GeocodeAddressOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "amap", "geocodeAddress", "Amap request failed"), delay);
    }

    private static boolean isBlankCharacter(int code) {
        return code == 0x85 || Character.isSpaceChar(code) || (code >= 9 && code <= 13);
    }

    private static JsonNode field(JsonNode object, String name) {
        if (object == null) return null;
        if (!object.isObject()) throw new IllegalArgumentException();
        JsonNode value = null;
        Iterator<Map.Entry<String, JsonNode>> fields = object.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> entry = fields.next();
            if (entry.getKey().equalsIgnoreCase(name)) value = entry.getValue();
        }
        return value == null || value.isNull() ? null : value;
    }

    private static String text(JsonNode object, String name) {
        JsonNode value = field(object, name);
        if (value == null) return "";
        if (!value.isTextual()) throw new IllegalArgumentException();
        return value.textValue();
    }

    private QueryAttempt<GeocodeAddressOutput> rejected(FailureKind kind) {
        return failed("providerRejected", kind, "Provider rejected the geocoding request");
    }

    private QueryAttempt<GeocodeAddressOutput> geocoded(GeocodeAddressOutput result) {
        return QueryAttempt.branch("geocoded", result, Receipt.empty(), null);
    }

    private QueryAttempt<GeocodeAddressOutput> decodeResponse(JsonNode fields, Duration delay) {
        String status = text(fields, "status");
        String infocode = text(fields, "infocode");
        String count = text(fields, "count");
        JsonNode candidates = field(fields, "geocodes");
        if (infocode.isEmpty() || (candidates != null && !candidates.isArray()))
            throw new IllegalArgumentException();
        if (status.equals("0")) {
            switch (infocode) {
                case "10000":
                    return geocoded(new GeocodeAddressOutput(null));
                case "10004":
                case "10014":
                    return retry(FailureKind.RATE_LIMIT, delay);
                case "10001":
                case "10013":
                    return rejected(FailureKind.AUTHENTICATION);
                case "10002":
                case "10005":
                case "10007":
                case "10009":
                case "10012":
                    return rejected(FailureKind.AUTHORIZATION);
                case "10003":
                case "10010":
                    return rejected(FailureKind.QUOTA_EXHAUSTED);
                case "20000":
                case "20001":
                    return rejected(FailureKind.VALIDATION);
                default:
                    return rejected(FailureKind.PROVIDER_REJECTION);
            }
        }
        if (!status.equals("1")
                || !infocode.equals("10000")
                || candidates == null
                || candidates.size() > 100
                || !count.matches("[+-]?[0-9]+")
                || Long.parseLong(count) != candidates.size()) throw new IllegalArgumentException();
        List<GeocodedLocation> locations = new ArrayList<>(candidates.size());
        for (JsonNode candidate : candidates) locations.add(decodeCandidate(candidate));
        return geocoded(new GeocodeAddressOutput(locations));
    }

    private static GeocodedLocation decodeCandidate(JsonNode candidate) {
        String[] coordinates = text(candidate, "location").split(",", -1);
        if (coordinates.length != 2) throw new IllegalArgumentException();
        double longitude = coordinate(coordinates[0], 180),
                latitude = coordinate(coordinates[1], 90);
        return new GeocodedLocation(
                text(candidate, "formatted_address"),
                region(candidate, "province"),
                region(candidate, "city"),
                region(candidate, "district"),
                text(candidate, "adcode"),
                longitude,
                latitude,
                text(candidate, "level"));
    }

    private static double coordinate(String raw, int limit) {
        if (raw.isEmpty()
                || !raw.equals(raw.trim())
                || "fFdD".indexOf(raw.charAt(raw.length() - 1)) >= 0)
            throw new IllegalArgumentException();
        double value = Double.parseDouble(raw);
        if (!Double.isFinite(value) || Math.abs(value) > limit)
            throw new IllegalArgumentException();
        return value;
    }

    private static String region(JsonNode candidate, String name) {
        JsonNode value = field(candidate, name);
        return value == null || !value.isTextual() ? "" : value.textValue();
    }
}
