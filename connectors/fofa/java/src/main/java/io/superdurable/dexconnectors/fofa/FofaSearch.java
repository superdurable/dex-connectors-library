// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fofa;

import com.fasterxml.jackson.core.JacksonException;
import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.io.UnsupportedEncodingException;
import java.net.InetAddress;
import java.net.URLEncoder;
import java.net.UnknownHostException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Base64;
import java.util.List;
import java.util.regex.Pattern;

final class FofaSearch implements Query<SearchDomainAssetsInput, SearchDomainAssetsOutput> {
    private static final String OPERATION = "searchDomainAssets";
    private static final QueryDefinition DEFINITION = FofaClient.definition();
    private static final Pattern LABEL = Pattern.compile("[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?");
    private final FofaClient client;

    FofaSearch(FofaClient client) {
        this.client = client;
    }

    @Override public QueryDefinition definition() { return DEFINITION; }

    @Override public QueryAttempt<SearchDomainAssetsOutput> invoke(Call call, SearchDomainAssetsInput input)
            throws InterruptedException {
        if (input == null || !isDomain(input.domain))
            return branch("defect", FailureKind.VALIDATION, "FOFA domain must be a valid DNS name");

        String key;
        try {
            SecretString credential = client.credentials.resolve(call);
            key = credential == null ? "" : credential.reveal();
        } catch (IOException | RuntimeException unavailable) {
            key = "";
        }
        if (key.isEmpty() || key.length() > 1024 || !key.chars().allMatch(character -> character > 32 && character < 127))
            return branch("defect", FailureKind.AUTHENTICATION, "FOFA API Key is unavailable or invalid");

        String domain = "domain=\"" + input.domain + "\"";
        String query = Base64.getEncoder().encodeToString(domain.getBytes(StandardCharsets.UTF_8));
        String url = FofaClient.ENDPOINT + "?fields=host%2Cip%2Cport&key=" + encode(key)
                + "&page=1&qbase64=" + encode(query) + "&r_type=json&size=5";
        ProviderHttpRequest request = ProviderHttpRequest.newBuilder("GET", url).header("Accept", "application/json").build();
        try (ProviderHttpResponse response = client.transport.send(request)) {
            int status = response.getStatusCode();
            Duration delay = ProviderHttp.parseRetryAfter(response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429) return retry(FailureKind.RATE_LIMIT, "FOFA rate limited search", delay);
            if (status == 408 || status >= 500)
                return retry(FailureKind.AVAILABILITY, "FOFA search service is temporarily unavailable", delay);
            if (status != 200)
                return branch("providerRejected", status == 401 ? FailureKind.AUTHENTICATION
                        : status == 403 ? FailureKind.AUTHORIZATION : FailureKind.PROVIDER_REJECTION,
                        "FOFA rejected search with HTTP " + status);
            return decode(response.readBoundedBody(client.bodyLimit), key);
        } catch (BodyTooLargeException oversized) {
            return branch("invalidResponse", FailureKind.RESPONSE_TOO_LARGE, "FOFA response exceeded the configured limit");
        } catch (JacksonException malformed) {
            return invalidResponse();
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, "FOFA search request failed", Duration.ZERO);
        }
    }

    private static QueryAttempt<SearchDomainAssetsOutput> decode(byte[] payload, String secret) throws IOException {
        JsonNode response = FofaClient.JSON.readTree(payload);
        if (response == null || !response.path("error").isBoolean()
                || response.hasNonNull("errmsg") && !response.path("errmsg").isTextual()
                || response.hasNonNull("size")
                    && (!response.path("size").isIntegralNumber() || !response.path("size").canConvertToLong())
                || response.hasNonNull("results") && !isResultRows(response.path("results"))) {
            return invalidResponse();
        }
        if (response.path("error").asBoolean())
            return branch("providerRejected", FailureKind.PROVIDER_REJECTION, "FOFA rejected the search");
        JsonNode size = response.path("size");
        JsonNode results = response.path("results");
        if (!size.isIntegralNumber() || size.longValue() < 0 || !results.isArray() || results.size() > 5)
            return invalidResponse();

        List<DomainAsset> assets = new ArrayList<>();
        for (JsonNode row : results) {
            if (!row.isArray() || row.size() != 3 || !row.get(0).isTextual()
                    || !row.get(1).isTextual() || !row.get(2).isTextual()) return invalidResponse();
            String host = row.get(0).textValue();
            String ip = row.get(1).textValue();
            String number = row.get(2).textValue();
            if (host.isEmpty() || host.getBytes(StandardCharsets.UTF_8).length > 2048 || host.contains(secret)
                    || ip.contains(secret) || !isIp(ip) || !number.matches("[+-]?[0-9]+")) return invalidResponse();
            try {
                int port = Integer.parseInt(number);
                if (port < 1 || port > 65535) return invalidResponse();
                assets.add(new DomainAsset(host, ip, port));
            } catch (NumberFormatException invalid) {
                return invalidResponse();
            }
        }
        return QueryAttempt.branch("found", new SearchDomainAssetsOutput(size.longValue(), assets), Receipt.empty(), null);
    }

    private static boolean isResultRows(JsonNode results) {
        if (!results.isArray()) return false;
        for (JsonNode row : results) {
            if (row.isNull()) continue;
            if (!row.isArray()) return false;
            for (JsonNode column : row) if (!column.isNull() && !column.isTextual()) return false;
        }
        return true;
    }

    private static boolean isDomain(String domain) {
        if (domain.length() > 253 || domain.indexOf('.') < 0) return false;
        for (String label : domain.split("\\.", -1)) {
            if (!LABEL.matcher(label).matches()) return false;
        }
        return true;
    }

    private static boolean isIp(String value) {
        if (!value.contains(":")) return isIpv4(value);
        if (!value.matches("[0-9a-fA-F:.]+")) return false;
        if (value.contains(".") && !isIpv4(value.substring(value.lastIndexOf(':') + 1))) return false;
        try {
            // A colon and literal-only alphabet keep InetAddress on its numeric parser.
            InetAddress.getByName(value);
            return true;
        } catch (UnknownHostException invalid) {
            return false;
        }
    }

    private static boolean isIpv4(String value) {
        String[] octets = value.split("\\.", -1);
        if (octets.length != 4) return false;
        for (String octet : octets) {
            if (!octet.matches("0|[1-9][0-9]{0,2}") || Integer.parseInt(octet) > 255) return false;
        }
        return true;
    }

    private static String encode(String value) {
        try {
            return URLEncoder.encode(value, "UTF-8");
        } catch (UnsupportedEncodingException unavailable) {
            throw new IllegalStateException("UTF-8 is unavailable", unavailable);
        }
    }

    private static QueryAttempt<SearchDomainAssetsOutput> invalidResponse() {
        return branch("invalidResponse", FailureKind.PROTOCOL, "FOFA returned invalid search data");
    }

    private static QueryAttempt<SearchDomainAssetsOutput> branch(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(branch, new SearchDomainAssetsOutput(0, null), Receipt.empty(),
                new Failure(kind, "fofa", OPERATION, message));
    }

    private static QueryAttempt<SearchDomainAssetsOutput> retry(FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "fofa", OPERATION, message), delay);
    }
}
