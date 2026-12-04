// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.maps;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class GeocodingQuery implements Query<GeocodeAddressInput, GeocodeAddressOutput> {
    private final BaiduMapsClient client;
    private final QueryDefinition definition;

    GeocodingQuery(BaiduMapsClient client) {
        this.client = client;
        definition = BaiduMapsClient.definition("geocodeAddress", QueryDefinition.class);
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
                || input.address.getBytes(StandardCharsets.UTF_8).length > 128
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
                JsonNode wire =
                        BaiduMapsClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                if (wire == null || !wire.isObject()) throw new IllegalArgumentException();
                return decodeResponse(wire, delay);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
            }
        } catch (BaiduMapsClient.CredentialFailure invalid) {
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
                new GeocodeAddressOutput(0, 0, false, 0, 0, ""),
                Receipt.empty(),
                new Failure(kind, "baidu-maps", "geocodeAddress", message));
    }

    private QueryAttempt<GeocodeAddressOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "baidu-maps", "geocodeAddress", "BaiduMaps request failed"),
                delay);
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
        Long status = integer(fields, "status");
        JsonNode result = field(fields, "result");
        JsonNode point = field(result, "location");
        Double longitude = coordinate(point, "lng"), latitude = coordinate(point, "lat");
        Long precise = integer(result, "precise"),
                confidence = integer(result, "confidence"),
                comprehension = integer(result, "comprehension");
        String level = text(result, "level");
        if (status == null) throw new IllegalArgumentException();
        if (status == 1) return retry(FailureKind.AVAILABILITY, delay);
        if (status == 2) return rejected(FailureKind.VALIDATION);
        if (status == 3 || status == 102 || (status >= 200 && status < 300))
            return rejected(FailureKind.AUTHORIZATION);
        if (status == 4 || (status >= 300 && status < 400))
            return rejected(FailureKind.QUOTA_EXHAUSTED);
        if (status == 5 || status == 101) return rejected(FailureKind.AUTHENTICATION);
        if (status != 0) return rejected(FailureKind.PROVIDER_REJECTION);
        if (longitude == null
                || latitude == null
                || precise == null
                || confidence == null
                || comprehension == null
                || Math.abs(longitude) > 180
                || Math.abs(latitude) > 90
                || (precise != 0 && precise != 1)
                || confidence < 0
                || confidence > 100
                || comprehension < 0
                || comprehension > 100) throw new IllegalArgumentException();
        return geocoded(
                new GeocodeAddressOutput(
                        longitude,
                        latitude,
                        precise == 1,
                        confidence.intValue(),
                        comprehension.intValue(),
                        level));
    }

    private static Double coordinate(JsonNode point, String name) {
        JsonNode value = field(point, name);
        if (value == null) return null;
        if (!value.isNumber() || !Double.isFinite(value.doubleValue()))
            throw new IllegalArgumentException();
        return value.doubleValue();
    }

    private static Long integer(JsonNode fields, String name) {
        JsonNode value = field(fields, name);
        if (value == null) return null;
        if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException();
        return value.longValue();
    }
}
