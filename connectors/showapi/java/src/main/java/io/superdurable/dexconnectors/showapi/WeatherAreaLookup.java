// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.showapi;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.io.InputStream;
import java.net.URI;
import java.time.Duration;
import java.time.Instant;
import java.util.Iterator;
import java.util.Map;
import java.util.Objects;
import java.util.function.Function;

/** The ShowAPI area lookup and its operation-specific Dex Step configuration. */
public final class WeatherAreaLookup {
    private static final String CONNECTOR = "showapi";
    private static final String DEFAULT_ORIGIN = "https://route.showapi.com";
    private static final String OPERATION = "lookupAreaCodes";
    private static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(MapperFeature.ACCEPT_CASE_INSENSITIVE_PROPERTIES)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
                    .disable(MapperFeature.ALLOW_COERCION_OF_SCALARS)
                    .disable(
                            DeserializationFeature.ACCEPT_FLOAT_AS_INT,
                            DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES);

    static {
        com.fasterxml.jackson.databind.cfg.MutableCoercionConfig strings =
                JSON.coercionConfigFor(com.fasterxml.jackson.databind.type.LogicalType.Textual);
        for (com.fasterxml.jackson.databind.cfg.CoercionInputShape shape :
                new com.fasterxml.jackson.databind.cfg.CoercionInputShape[] {
                    com.fasterxml.jackson.databind.cfg.CoercionInputShape.Integer,
                    com.fasterxml.jackson.databind.cfg.CoercionInputShape.Float,
                    com.fasterxml.jackson.databind.cfg.CoercionInputShape.Boolean
                }) {
            strings.setCoercion(shape, com.fasterxml.jackson.databind.cfg.CoercionAction.Fail);
        }
    }

    private static final QueryDefinition DEFINITION = loadDefinition();

    private WeatherAreaLookup() {}

    /** A place name to look up in the weather area directory. */
    public static final class LookupAreaCodesInput {
        /** Place name of up to 100 Unicode characters after trimming whitespace. */
        public final String area;

        /** Select a city or district. */
        @JsonCreator
        public LookupAreaCodesInput(@JsonProperty("area") String area) {
            this.area = area == null ? "" : area;
        }
    }

    /** Concrete Dex Step input for a area lookup result. */
    public static final class LookupAreaCodesResult extends QueryResult<AreaCodeMatches> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public LookupAreaCodesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AreaCodeMatches value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the area lookup to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, LookupAreaCodesInput, AreaCodeMatches, LookupAreaCodesResult>
                    newLookupAreaCodesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<LookupAreaCodesInput, AreaCodeMatches> operation,
                            ConnectionRef connection,
                            Function<I, LookupAreaCodesInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("ShowAPI connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                LookupAreaCodesResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static LookupAreaCodesOperation fromProject(
            LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "showapi".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("ShowAPI connection is missing"));
        if (!"showapi".equals(selected.getProvider()))
            throw new IllegalArgumentException("ShowAPI connection provider differs");
        String base = DEFAULT_ORIGIN;
        long timeout = 15000000000L;
        int limit = 1 << 20;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid ShowAPI API URL setting");
                    if (!value.textValue().isEmpty()) base = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid ShowAPI timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid ShowAPI response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown ShowAPI configuration field");
            }
        }
        AddressPolicy policy =
                "http".equalsIgnoreCase(URI.create(base).getScheme())
                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                        : AddressPolicy.PUBLIC_HTTPS;
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("showapi", connectionName),
                        material -> {
                            JsonNode key = material.get("app_key");
                            if (material.size() != 1 || key == null || !key.isTextual())
                                throw new IllegalArgumentException("Invalid ShowAPI credentials");
                            return new SecretString(key.textValue());
                        },
                        null);
        return new LookupAreaCodesOperation(
                provider, base, new ProviderHttpClient(Duration.ofNanos(timeout), policy), limit);
    }

    /** Looks up weather area codes using bounded responses and a redirect-safe transport. */
    public static final class LookupAreaCodesOperation
            implements Query<LookupAreaCodesInput, AreaCodeMatches> {
        private final CredentialProvider<SecretString> credentials;
        private final ProviderHttpTransport transport;
        private final String endpoint;
        private final int maxResponseBytes;

        /**
         * Look up weather areas through the ShowAPI public API using the manifest timeout and
         * response limit.
         */
        public LookupAreaCodesOperation(CredentialProvider<SecretString> credentials) {
            this(credentials, DEFAULT_ORIGIN);
        }

        /** Use the deployment origin and the timeout and byte limit from the manifest. */
        public LookupAreaCodesOperation(
                CredentialProvider<SecretString> credentials, String baseUrl) {
            this(
                    credentials,
                    baseUrl,
                    new ProviderHttpClient(
                            Duration.ofSeconds(15),
                            java.net.URI.create(baseUrl).getScheme().equalsIgnoreCase("http")
                                    ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                    : AddressPolicy.PUBLIC_HTTPS),
                    1048576);
        }

        /** Use a configured provider base URL, transport and positive response size limit. */
        public LookupAreaCodesOperation(
                CredentialProvider<SecretString> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this.endpoint = ProviderHttp.validateBaseUrl(baseUrl);
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException("ShowAPI response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<AreaCodeMatches> invoke(Call call, LookupAreaCodesInput input)
                throws InterruptedException {
            String area = input == null ? "" : trimPlaceName(input.area);
            if (area.isEmpty()
                    || area.codePointCount(0, area.length()) > 100
                    || area.contains("\n")
                    || area.contains("\r"))
                return failed("defect", FailureKind.VALIDATION, "Invalid ShowAPI place name");
            SecretString key;
            try {
                key = credentials.resolve(call);
            } catch (IOException | RuntimeException unavailable) {
                key = null;
            }
            if (key == null || !validKey(key.reveal()))
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "ShowAPI AppKey is unavailable or invalid");
            String url = endpoint + "/9-3?appKey=" + ProviderHttp.encodeFormComponent(key.reveal());
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("POST", url)
                            .header("Accept", "application/json")
                            .header("Content-Type", "application/x-www-form-urlencoded")
                            .body(
                                    ("area=" + ProviderHttp.encodeFormComponent(area))
                                            .getBytes(java.nio.charset.StandardCharsets.US_ASCII))
                            .build();
            return readMatches(request);
        }

        private QueryAttempt<AreaCodeMatches> readMatches(ProviderHttpRequest request)
                throws InterruptedException {
            try (ProviderHttpResponse response = transport.send(request)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500)
                    return classifyStatus(response);
                byte[] body = response.readBoundedBody(maxResponseBytes);
                if (status != 200) {
                    FailureKind kind =
                            status == 401
                                    ? FailureKind.AUTHENTICATION
                                    : status == 403
                                            ? FailureKind.AUTHORIZATION
                                            : status == 400 || status == 404
                                                    ? FailureKind.VALIDATION
                                                    : FailureKind.PROVIDER_REJECTION;
                    return failed("providerRejected", kind, "ShowAPI rejected the request");
                }
                try {
                    return decodeMatches(body);
                } catch (IOException malformed) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "ShowAPI response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.AVAILABILITY, "ShowAPI request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/showapi/operation-definitions.json";
        try (InputStream input = WeatherAreaLookup.class.getResourceAsStream(resource)) {
            QueryDefinition definition =
                    JSON.treeToValue(
                            JSON.readTree(Objects.requireNonNull(input)).get(OPERATION),
                            QueryDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException error) {
            throw new ExceptionInInitializerError(error);
        }
    }

    private static QueryAttempt<AreaCodeMatches> classifyStatus(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(FailureKind.RATE_LIMIT, "ShowAPI rate limited the area lookup", delay);
        return retry(FailureKind.AVAILABILITY, "ShowAPI is temporarily unavailable", delay);
    }

    private static boolean validKey(String key) {
        return !key.isEmpty()
                && key.length() <= 512
                && key.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static final java.util.regex.Pattern EDGE_SPACE =
            java.util.regex.Pattern.compile("^\\p{IsWhite_Space}+|\\p{IsWhite_Space}+$");

    private static String trimPlaceName(String area) {
        return EDGE_SPACE.matcher(area).replaceAll("");
    }

    private static final class Envelope {
        public Long showapi_res_code;
        public WeatherRegions showapi_res_body;
    }

    private static final class WeatherRegions {
        public Long ret_code;
        public WireMatch[] list;
    }

    private static final class WireMatch {
        public String prov;
        public String area;
        public String areaCode;
    }

    private static QueryAttempt<AreaCodeMatches> decodeMatches(byte[] body) throws IOException {
        Envelope wire =
                JSON.readValue(
                        new String(body, java.nio.charset.StandardCharsets.UTF_8), Envelope.class);
        if (wire == null || wire.showapi_res_code == null) return invalid();
        if (wire.showapi_res_code != 0)
            return failed(
                    "providerRejected",
                    wire.showapi_res_code == -1004
                            ? FailureKind.AUTHENTICATION
                            : FailureKind.PROVIDER_REJECTION,
                    "ShowAPI rejected the lookup");
        WeatherRegions regions = wire.showapi_res_body;
        if (regions == null || regions.ret_code == null) return invalid();
        if (regions.ret_code != 0)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "ShowAPI rejected the place name");
        if (regions.list == null || regions.list.length > 100) return invalid();
        java.util.List<AreaCodeMatches.AreaCodeMatch> matches =
                new java.util.ArrayList<>(regions.list.length);
        for (WireMatch row : regions.list) {
            if (row == null
                    || row.area == null
                    || row.area.isEmpty()
                    || row.areaCode == null
                    || row.areaCode.isEmpty()) return invalid();
            matches.add(
                    new AreaCodeMatches.AreaCodeMatch(
                            row.prov == null ? "" : row.prov, row.area, row.areaCode));
        }
        return QueryAttempt.branch("found", new AreaCodeMatches(matches), Receipt.empty());
    }

    private static QueryAttempt<AreaCodeMatches> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid ShowAPI response");
    }

    private static QueryAttempt<AreaCodeMatches> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new AreaCodeMatches(java.util.Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<AreaCodeMatches> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
