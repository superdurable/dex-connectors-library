// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.onebound;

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

/** The Onebound product query and its operation-specific Dex Step configuration. */
public final class ProductDirectory {
    private static final String CONNECTOR = "onebound";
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
        private final SecretString apiKey;
        private final SecretString apiSecret;

        /**
         * Bind the application key and signing secret without exposing their values in Flow inputs.
         */
        public Credentials(SecretString apiKey, SecretString apiSecret) {
            this.apiKey = Objects.requireNonNull(apiKey);
            this.apiSecret = Objects.requireNonNull(apiSecret);
        }
    }

    /** Select products by keyword. */
    public static final class SearchProductsInput {
        /** keyword is a nonempty public product search term, at most 100 runes. */
        public final String keyword;

        /** pageNumber is one-based; zero selects the first page. */
        public final long pageNumber;

        /** Restore SearchProductsInput from Dex wire fields. */
        @JsonCreator
        public SearchProductsInput(
                @JsonProperty("keyword") String keyword,
                @JsonProperty("pageNumber") long pageNumber) {
            this.keyword = keyword == null ? "" : keyword;
            this.pageNumber = pageNumber;
        }
    }

    /** Concrete Dex Step input for a product result. */
    public static final class SearchProductsResult extends QueryResult<ProductSearchPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SearchProductsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ProductSearchPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the product query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, SearchProductsInput, ProductSearchPage, SearchProductsResult>
                    newSearchProductsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<SearchProductsInput, ProductSearchPage> operation,
                            ConnectionRef connection,
                            Function<I, SearchProductsInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Onebound connection provider is invalid");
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
                                "onebound".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Onebound connection is missing"));
        if (!"onebound".equals(selected.getProvider()))
            throw new IllegalArgumentException("Onebound connection provider differs");
        String base = "https://api-gw.onebound.cn";
        long timeout = 15000000000L;
        int limit = 1 << 20;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Onebound API URL setting");
                    if (!value.textValue().isEmpty()) base = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Onebound timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Onebound response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Onebound configuration field");
            }
        }
        AddressPolicy policy =
                "http".equalsIgnoreCase(URI.create(base).getScheme())
                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                        : AddressPolicy.PUBLIC_HTTPS;
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("onebound", connectionName),
                        material -> {
                            JsonNode key = material.get("api_key"),
                                    secret = material.get("api_secret");
                            if (material.size() != 2
                                    || key == null
                                    || !key.isTextual()
                                    || secret == null
                                    || !secret.isTextual())
                                throw new IllegalArgumentException("Invalid Onebound credentials");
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
                Clock.systemUTC());
    }

    /** Reads one product list using bounded responses and a redirect-safe transport. */
    public static final class SearchProductsOperation
            implements Query<SearchProductsInput, ProductSearchPage> {
        private final CredentialProvider<Credentials> credentials;
        private final ProviderHttpTransport transport;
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
            this(credentials, baseUrl, transport, maxResponseBytes, Clock.systemUTC());
        }

        /** Bind a clock for signing requests and replaying provider timestamps. */
        public SearchProductsOperation(
                CredentialProvider<Credentials> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes,
                Clock clock) {
            this.clock = Objects.requireNonNull(clock);
            String origin = ProviderHttp.validateBaseUrl(baseUrl);
            this.endpoint = origin;
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException("Onebound response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        private ProviderHttpRequest buildRequest(String keyword, long page, Credentials keys) {
            TreeMap<String, String> parameters = new TreeMap<>();
            parameters.put("api_name", "item_search");
            parameters.put("key", keys.apiKey.reveal());
            parameters.put("q", keyword);
            parameters.put("page", Long.toString(page));
            parameters.put("page_size", "40");
            parameters.put(
                    "dateline",
                    java.time.format.DateTimeFormatter.ofPattern(
                                    "uuuu-MM-dd HH:mm:ss", java.util.Locale.ROOT)
                            .withZone(java.time.ZoneOffset.ofHours(8))
                            .format(clock.instant()));
            String secret = keys.apiSecret.reveal();
            StringBuilder signed = new StringBuilder();
            for (Map.Entry<String, String> entry : parameters.entrySet()) {
                if (!entry.getValue().isEmpty() && !entry.getValue().startsWith("@")) {
                    if (signed.length() > 0) signed.append('&');
                    signed.append(entry.getKey()).append('=').append(entry.getValue());
                }
            }
            parameters.remove("api_name");
            parameters.put(
                    "sign",
                    md5(signed.append(secret.length() == 32 ? secret : md5(secret)).toString()));
            Map<String, List<String>> query = new TreeMap<>();
            parameters.forEach((name, value) -> query.put(name, Collections.singletonList(value)));
            return ProviderHttpRequest.newBuilder(
                            "GET",
                            endpoint
                                    + "/1688/item_search/?"
                                    + ProviderHttp.encodeQueryValues(query))
                    .header("Accept", "application/json")
                    .build();
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<ProductSearchPage> invoke(Call call, SearchProductsInput input)
                throws InterruptedException {
            if (!validText(input.keyword)
                    || input.keyword.codePointCount(0, input.keyword.length()) > 100
                    || input.keyword.chars().anyMatch(ch -> "&=?#".indexOf(ch) >= 0)
                    || input.pageNumber < 0
                    || input.pageNumber > 100000)
                return failed("defect", FailureKind.VALIDATION, "Invalid Onebound search input");
            Credentials keys;
            try {
                keys = credentials.resolve(call);
            } catch (IOException | IllegalArgumentException unavailable) {
                keys = null;
            }
            if (keys == null
                    || !validKey(keys.apiKey.reveal())
                    || !validKey(keys.apiSecret.reveal()))
                return failed("defect", FailureKind.AUTHENTICATION, "Invalid Onebound credentials");
            long page = input.pageNumber == 0 ? 1 : input.pageNumber;
            ProviderHttpRequest request = buildRequest(input.keyword, page, keys);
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
                            "Onebound rejected the request");
                try {
                    return decodePage(body, page, keys);
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Onebound response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.AVAILABILITY, "Onebound request failed", Duration.ZERO);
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
        String resource = "/META-INF/dex-connectors/onebound/operation-definitions.json";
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

    private static QueryAttempt<ProductSearchPage> classifyStatus(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(FailureKind.RATE_LIMIT, "Onebound rate limited the request", delay);
        return retry(FailureKind.AVAILABILITY, "Onebound is temporarily unavailable", delay);
    }

    private static boolean validKey(String key) {
        return key.length() > 0
                && key.length() <= 2048
                && key.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static final class Envelope {
        @JsonProperty("error_code")
        public String code;

        public Items items;
    }

    private static final class Items {
        public String page;

        @JsonProperty("total_results")
        public Long total;

        public Row[] item;
    }

    private static final class Row {
        @JsonProperty("num_iid")
        public String id;

        public String title;
        public String price;

        @JsonProperty("detail_url")
        public String detailURL;
    }

    private static QueryAttempt<ProductSearchPage> decodePage(
            byte[] body, long requestedPage, Credentials keys) throws IOException {
        Envelope envelope = JSON.readValue(body, Envelope.class);
        if (envelope == null || envelope.code == null || envelope.code.isEmpty()) return invalid();
        switch (envelope.code) {
            case "0000":
                break;
            case "2000":
                return QueryAttempt.branch(
                        "listed",
                        new ProductSearchPage(requestedPage, 0, Collections.emptyList()),
                        Receipt.empty());
            case "4000":
            case "4001":
            case "4002":
            case "4009":
            case "4017":
            case "5000":
                return retry(
                        FailureKind.AVAILABILITY,
                        "Onebound is temporarily unavailable",
                        Duration.ZERO);
            case "4008":
                return retry(
                        FailureKind.RATE_LIMIT,
                        "Onebound concurrency limit reached",
                        Duration.ZERO);
            case "4004":
            case "4005":
                return failed(
                        "providerRejected",
                        FailureKind.AUTHENTICATION,
                        "Onebound rejected the credentials");
            case "4006":
            case "4007":
            case "4012":
            case "4013":
            case "4016":
                return failed(
                        "providerRejected",
                        FailureKind.AUTHORIZATION,
                        "Onebound rejected the plan or quota");
            default:
                return failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "Onebound rejected the search");
        }
        Items items = envelope.items;
        if (items == null
                || items.total == null
                || items.total < 0
                || items.item == null
                || items.item.length > 40
                || items.page == null
                || !items.page.matches("[+]?[0-9]+")) return invalid();
        long page;
        try {
            page = Long.parseLong(items.page);
        } catch (NumberFormatException overflow) {
            return invalid();
        }
        if (page < 1) return invalid();
        List<ProductSearchPage.ProductSearchItem> products =
                new java.util.ArrayList<>(items.item.length);
        for (Row row : items.item) {
            if (row == null
                    || empty(row.id)
                    || empty(row.title)
                    || empty(row.price)
                    || empty(row.detailURL)) return invalid();
            products.add(
                    new ProductSearchPage.ProductSearchItem(
                            row.id, row.title, row.price, row.detailURL));
        }
        for (ProductSearchPage.ProductSearchItem product : products) {
            for (String field :
                    new String[] {
                        product.productID, product.title, product.price, product.detailURL
                    }) {
                if (field.contains(keys.apiKey.reveal()) || field.contains(keys.apiSecret.reveal()))
                    return failed(
                            "defect",
                            FailureKind.AUTHENTICATION,
                            "Onebound product contained a credential");
            }
        }
        return QueryAttempt.branch(
                "listed", new ProductSearchPage(page, items.total, products), Receipt.empty());
    }

    private static boolean empty(String value) {
        return value == null || value.isEmpty();
    }

    private static QueryAttempt<ProductSearchPage> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid product response");
    }

    private static QueryAttempt<ProductSearchPage> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ProductSearchPage(0, 0, Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<ProductSearchPage> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
