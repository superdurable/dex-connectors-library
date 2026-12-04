// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.smzdm;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.io.InputStream;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.Collections;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.TreeMap;
import java.util.function.Function;

/** The SMZDM product query and its operation-specific Dex Step configuration. */
public final class ProductDirectory {
    private static final String CONNECTOR = "smzdm";
    private static final String OPERATION = "searchProducts";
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

    private ProductDirectory() {}

    /** Provider key pair resolved for each signed request. */
    public static final class Credentials {
        private final SecretString appKey;
        private final SecretString appSecret;

        /**
         * Bind the application key and signing secret without exposing their values in Flow inputs.
         */
        public Credentials(SecretString appKey, SecretString appSecret) {
            this.appKey = Objects.requireNonNull(appKey);
            this.appSecret = Objects.requireNonNull(appSecret);
        }
    }

    /** Select products by keyword. */
    public static final class SearchProductsInput {
        /** keyword is the product search term, limited to 100 Unicode characters. */
        public final String keyword;

        /** Restore SearchProductsInput from Dex wire fields. */
        @JsonCreator
        public SearchProductsInput(@JsonProperty("keyword") String keyword) {
            this.keyword = keyword == null ? "" : keyword;
        }
    }

    /** Concrete Dex Step input for a product result. */
    public static final class SearchProductsResult extends QueryResult<ProductPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SearchProductsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ProductPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the product query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, SearchProductsInput, ProductPage, SearchProductsResult>
                    newSearchProductsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<SearchProductsInput, ProductPage> operation,
                            ConnectionRef connection,
                            Function<I, SearchProductsInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("SMZDM connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SearchProductsResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static SearchProductsOperation fromProject(
            LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "smzdm".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("SMZDM connection is missing"));
        if (!"smzdm".equals(selected.getProvider()))
            throw new IllegalArgumentException("SMZDM connection provider differs");
        String base = "https://openapi.smzdm.com";
        String requestFrom = "dex";
        long timeout = 15000000000L;
        int limit = 1 << 20;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "requestFrom":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid SMZDM requestFrom");
                    if (!value.textValue().isEmpty()) requestFrom = value.textValue();
                    break;
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid SMZDM API URL setting");
                    if (!value.textValue().isEmpty()) base = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid SMZDM timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid SMZDM response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown SMZDM configuration field");
            }
        }
        AddressPolicy policy =
                "http".equalsIgnoreCase(URI.create(base).getScheme())
                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                        : AddressPolicy.PUBLIC_HTTPS;
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("smzdm", connectionName),
                        material -> {
                            JsonNode key = material.get("app_key"),
                                    secret = material.get("app_secret");
                            if (material.size() != 2
                                    || key == null
                                    || !key.isTextual()
                                    || secret == null
                                    || !secret.isTextual())
                                throw new IllegalArgumentException("Invalid SMZDM credentials");
                            return new Credentials(
                                    new SecretString(key.textValue()),
                                    new SecretString(secret.textValue()));
                        },
                        null);
        return new SearchProductsOperation(
                provider,
                base,
                new ProviderHttpClient(Duration.ofNanos(timeout), policy),
                limit,
                requestFrom,
                Clock.systemUTC());
    }

    /** Reads one product list using bounded responses and a redirect-safe transport. */
    public static final class SearchProductsOperation
            implements Query<SearchProductsInput, ProductPage> {
        private final CredentialProvider<Credentials> credentials;
        private final ProviderHttpTransport transport;
        private final String requestFrom;
        private final Clock clock;
        private final String endpoint;
        private final int maxResponseBytes;

        /** Use the deployment origin and the timeout and byte limit from the manifest. */
        public SearchProductsOperation(
                CredentialProvider<Credentials> credentials, String baseUrl) {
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
        public SearchProductsOperation(
                CredentialProvider<Credentials> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this(credentials, baseUrl, transport, maxResponseBytes, "dex", Clock.systemUTC());
        }

        /** Bind a clock for signing requests and replaying provider timestamps. */
        public SearchProductsOperation(
                CredentialProvider<Credentials> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes,
                String requestFrom,
                Clock clock) {
            this.clock = Objects.requireNonNull(clock);
            this.requestFrom = requestFrom.isEmpty() ? "dex" : requestFrom;
            if (!validText(this.requestFrom)
                    || this.requestFrom.getBytes(StandardCharsets.UTF_8).length > 128)
                throw new IllegalArgumentException("Invalid SMZDM requestFrom");
            String origin = ProviderHttp.validateBaseUrl(baseUrl);
            this.endpoint = origin;
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException("SMZDM response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        private ProviderHttpRequest buildRequest(String keyword, Credentials keys) {
            TreeMap<String, String> parameters = new TreeMap<>();
            parameters.put("app_key", keys.appKey.reveal());
            parameters.put("c", "new_wiki");
            parameters.put("offset", "0");
            parameters.put("request_from", requestFrom);
            parameters.put("s", keyword);
            parameters.put("size", "20");
            parameters.put("timestamp", Long.toString(clock.instant().getEpochSecond()));
            String secret = keys.appSecret.reveal();
            StringBuilder signed = new StringBuilder(secret);
            parameters.forEach((name, value) -> signed.append(name).append(value));
            parameters.put(
                    "sign",
                    md5(signed.append(secret).toString()).toUpperCase(java.util.Locale.ROOT));
            Map<String, List<String>> query = new TreeMap<>();
            parameters.forEach((name, value) -> query.put(name, Collections.singletonList(value)));
            return ProviderHttpRequest.newBuilder(
                            "GET",
                            endpoint
                                    + "/v1/searchapi/search/list?"
                                    + ProviderHttp.encodeQueryValues(query))
                    .header("Accept", "application/json")
                    .build();
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<ProductPage> invoke(Call call, SearchProductsInput input)
                throws InterruptedException {
            if (!validText(input.keyword)
                    || input.keyword.codePointCount(0, input.keyword.length()) > 100)
                return failed("defect", FailureKind.VALIDATION, "Invalid SMZDM search input");
            Credentials keys;
            try {
                keys = credentials.resolve(call);
            } catch (IOException | IllegalArgumentException unavailable) {
                keys = null;
            }
            if (keys == null
                    || !validKey(keys.appKey.reveal())
                    || !validKey(keys.appSecret.reveal()))
                return failed("defect", FailureKind.AUTHENTICATION, "Invalid SMZDM credentials");
            ProviderHttpRequest request = buildRequest(input.keyword, keys);
            try (ProviderHttpResponse response = transport.send(request)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500)
                    return classifyStatus(response);
                byte[] body = response.readBoundedBody(maxResponseBytes);
                if (status != 200)
                    return failed(
                            "providerRejected",
                            status == 401
                                    ? FailureKind.AUTHENTICATION
                                    : status == 403
                                            ? FailureKind.AUTHORIZATION
                                            : (status == 400 || status == 404
                                                    ? FailureKind.VALIDATION
                                                    : FailureKind.PROVIDER_REJECTION),
                            "SMZDM rejected the request");
                try {
                    return decodePage(body, keys);
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "SMZDM response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.AVAILABILITY, "SMZDM request failed", Duration.ZERO);
            }
        }
    }

    private static boolean validText(String text) {
        if (text == null
                || text.isEmpty()
                || text.codePoints()
                        .anyMatch(
                                ch -> Character.isISOControl(ch) || (ch >= 0xd800 && ch <= 0xdfff)))
            return false;
        return !isProviderSpace(text.codePointAt(0))
                && !isProviderSpace(text.codePointBefore(text.length()));
    }

    private static boolean isProviderSpace(int codePoint) {
        return Character.isSpaceChar(codePoint)
                || Character.isWhitespace(codePoint)
                || codePoint == 0x85;
    }

    private static String md5(String value) {
        try {
            byte[] digest =
                    MessageDigest.getInstance("MD5").digest(value.getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder(32);
            for (byte octet : digest) {
                hex.append(Character.forDigit((octet & 255) >>> 4, 16));
                hex.append(Character.forDigit(octet & 15, 16));
            }
            return hex.toString();
        } catch (NoSuchAlgorithmException unavailable) {
            throw new IllegalStateException("MD5 is required by the provider", unavailable);
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/smzdm/operation-definitions.json";
        try (InputStream input = ProductDirectory.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<ProductPage> classifyStatus(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(FailureKind.RATE_LIMIT, "SMZDM rate limited the request", delay);
        return retry(FailureKind.AVAILABILITY, "SMZDM is temporarily unavailable", delay);
    }

    private static boolean validKey(String key) {
        return key.length() > 0
                && key.length() <= 2048
                && key.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static final class Envelope {
        public Boolean status;
        public Items data;
    }

    private static final class Items {
        @JsonProperty("total_num")
        public Long total;

        public Row[] rows;
    }

    private static final class Row {
        public String title;

        @JsonProperty("pro_price")
        public Double price;
    }

    private static QueryAttempt<ProductPage> decodePage(byte[] body, Credentials keys)
            throws IOException {
        Envelope envelope = JSON.readValue(body, Envelope.class);
        if (envelope == null || envelope.status == null) return invalid();
        if (envelope.data != null && envelope.data.rows != null) {
            for (Row row : envelope.data.rows) {
                if (row != null && row.price != null && !Double.isFinite(row.price))
                    return invalid();
            }
        }
        if (!envelope.status)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "SMZDM rejected the search");
        Items items = envelope.data;
        if (items == null
                || items.total == null
                || items.total < 0
                || items.rows == null
                || items.rows.length > 20) return invalid();
        List<ProductPage.Product> products = new java.util.ArrayList<>(items.rows.length);
        for (Row row : items.rows) {
            if (row == null
                    || row.title == null
                    || row.title.isEmpty()
                    || row.price == null
                    || row.price < 0) return invalid();
            products.add(new ProductPage.Product(row.title, row.price));
        }
        for (ProductPage.Product product : products) {
            if (product.title.contains(keys.appKey.reveal())
                    || product.title.contains(keys.appSecret.reveal()))
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "SMZDM product contained a credential");
        }
        return QueryAttempt.branch(
                "listed", new ProductPage(items.total, products), Receipt.empty());
    }

    private static QueryAttempt<ProductPage> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid product response");
    }

    private static QueryAttempt<ProductPage> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ProductPage(0, Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<ProductPage> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
