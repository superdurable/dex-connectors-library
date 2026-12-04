// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.caoliao;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.*;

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

/** The Caoliao QR code query and its operation-specific Dex Step configuration. */
public final class QRCodeDirectory {
    private static final String CONNECTOR = "caoliao";
    private static final String OPERATION = "listQRCodes";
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

    private QRCodeDirectory() {}

    /** Select one QR code page. */
    public static final class ListQRCodesInput {
        /** pageSize is 1 to 100; zero uses the provider's default of 20. */
        @com.fasterxml.jackson.annotation.JsonInclude(
                com.fasterxml.jackson.annotation.JsonInclude.Include.NON_DEFAULT)
        public final long pageSize;

        /** pageToken is the opaque token returned as NextPageToken; blank starts the first page. */
        @com.fasterxml.jackson.annotation.JsonInclude(
                com.fasterxml.jackson.annotation.JsonInclude.Include.NON_DEFAULT)
        public final String pageToken;

        /** Restore ListQRCodesInput from Dex wire fields. */
        @JsonCreator
        public ListQRCodesInput(
                @JsonProperty("pageSize") long pageSize,
                @JsonProperty("pageToken") String pageToken) {
            this.pageSize = pageSize;
            this.pageToken = pageToken == null ? "" : pageToken;
        }
    }

    /** Concrete Dex Step input for a QR code result. */
    public static final class ListQRCodesResult extends QueryResult<ListQRCodesOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListQRCodesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListQRCodesOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the QR code query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListQRCodesInput, ListQRCodesOutput, ListQRCodesResult>
                    newListQRCodesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListQRCodesInput, ListQRCodesOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListQRCodesInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Caoliao connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListQRCodesResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ListQRCodesOperation fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "caoliao".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Caoliao connection is missing"));
        if (!"caoliao".equals(selected.getProvider()))
            throw new IllegalArgumentException("Caoliao connection provider differs");
        String base = "https://open.cli.im";
        long timeout = 10000000000L;
        int limit = 2 << 20;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Caoliao API URL setting");
                    if (!value.textValue().isEmpty()) base = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Caoliao timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Caoliao response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Caoliao configuration field");
            }
        }
        AddressPolicy policy =
                "http".equalsIgnoreCase(URI.create(base).getScheme())
                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                        : AddressPolicy.PUBLIC_HTTPS;
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("caoliao", connectionName),
                        material -> {
                            JsonNode token = material.get("api_key");
                            if (material.size() != 1
                                    || token == null
                                    || !token.isTextual()
                                    || token.textValue().isEmpty())
                                throw new IllegalArgumentException("Invalid Caoliao credentials");
                            return new SecretString(token.textValue());
                        },
                        null);
        return new ListQRCodesOperation(
                provider, base, new ProviderHttpClient(Duration.ofNanos(timeout), policy), limit);
    }

    /** Reads one QR code list using bounded responses and a redirect-safe transport. */
    public static final class ListQRCodesOperation
            implements Query<ListQRCodesInput, ListQRCodesOutput> {
        private final CredentialProvider<SecretString> credentials;
        private final ProviderHttpTransport transport;
        private final String endpoint;
        private final int maxResponseBytes;

        /** Use the deployment origin and the timeout and byte limit from the manifest. */
        public ListQRCodesOperation(CredentialProvider<SecretString> credentials, String baseUrl) {
            this(
                    credentials,
                    baseUrl,
                    new ProviderHttpClient(
                            Duration.ofSeconds(10),
                            java.net.URI.create(baseUrl).getScheme().equalsIgnoreCase("http")
                                    ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                    : AddressPolicy.PUBLIC_HTTPS),
                    2097152);
        }

        /** Use a configured provider base URL, transport and positive response size limit. */
        public ListQRCodesOperation(
                CredentialProvider<SecretString> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            String origin = ProviderHttp.validateBaseUrl(baseUrl);
            if (!origin.equals("https://open.cli.im"))
                throw new IllegalArgumentException("Caoliao requires the official HTTPS origin");
            this.endpoint = origin;
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException("Caoliao response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<ListQRCodesOutput> invoke(Call call, ListQRCodesInput input)
                throws InterruptedException {
            if (input.pageSize < 0 || input.pageSize > 100 || !safeToken(input.pageToken, 4096))
                return failed("defect", FailureKind.VALIDATION, "Invalid Caoliao pagination");
            SecretString key;
            try {
                key = credentials.resolve(call);
            } catch (IOException | IllegalArgumentException error) {
                key = null;
            }
            if (key == null || !validKey(key.reveal()))
                return failed("defect", FailureKind.AUTHENTICATION, "Invalid Caoliao API token");
            com.fasterxml.jackson.databind.node.ObjectNode selection = JSON.createObjectNode();
            if (input.pageSize != 0) selection.put("page_size", input.pageSize);
            if (!input.pageToken.isEmpty()) selection.put("page_token", input.pageToken);
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("POST", endpoint + "/api/v2/rpc/qrcodes/list")
                            .header("Authorization", "Bearer " + key.reveal())
                            .header("Accept", "application/json")
                            .header("Content-Type", "application/json")
                            .body(
                                    selection
                                            .toString()
                                            .getBytes(java.nio.charset.StandardCharsets.UTF_8))
                            .build();
            try (ProviderHttpResponse response = transport.send(request)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500)
                    return classifyStatus(response);
                byte[] body = response.readBoundedBody(maxResponseBytes);
                if (status != 200)
                    return failed(
                            "providerRejected",
                            (status == 401 || status == 403)
                                    ? FailureKind.AUTHENTICATION
                                    : FailureKind.PROVIDER_REJECTION,
                            "Caoliao rejected the request");
                try {
                    return decodePage(body, response);
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Caoliao response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.AVAILABILITY, "Caoliao request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/caoliao/operation-definitions.json";
        try (InputStream input = QRCodeDirectory.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<ListQRCodesOutput> classifyStatus(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(FailureKind.RATE_LIMIT, "Caoliao rate limited the request", delay);
        return retry(FailureKind.AVAILABILITY, "Caoliao is temporarily unavailable", delay);
    }

    private static boolean validKey(String key) {
        return key.length() > 0 && key.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static final class ProviderPage {
        public Long code;

        @JsonProperty("error_code")
        public long errorCode;

        public QRCodePage data;
    }

    private static final class QRCodePage {
        public ListQRCodesOutput.QRCodeSummary[] list;

        @JsonProperty("next_page_token")
        public String nextPageToken;

        public long total;
    }

    private static boolean safeToken(String value, int maximum) {
        return value.length() <= maximum && value.chars().allMatch(n -> n >= 33 && n <= 126);
    }

    private static QueryAttempt<ListQRCodesOutput> decodePage(
            byte[] body, ProviderHttpResponse response) throws IOException {
        ProviderPage page = JSON.readValue(body, ProviderPage.class);
        if (page == null || page.code == null) return invalid();
        if (page.code != 0) {
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (page.code == 429)
                return retry(FailureKind.RATE_LIMIT, "Caoliao rate limited the request", delay);
            if (page.code == 502 || page.errorCode == 100300)
                return retry(FailureKind.AVAILABILITY, "Caoliao temporarily unavailable", delay);
            return failed(
                    "providerRejected",
                    page.code == 401 || page.errorCode == 100315 || page.errorCode == 100316
                            ? FailureKind.AUTHENTICATION
                            : FailureKind.PROVIDER_REJECTION,
                    "Caoliao rejected the request");
        }
        QRCodePage data = page.data;
        if (data == null || data.list == null || data.list.length > 100 || data.total < 0)
            return invalid();
        String next = data.nextPageToken == null ? "" : data.nextPageToken;
        if (!safeToken(next, 4096)) return invalid();
        for (ListQRCodesOutput.QRCodeSummary item : data.list) {
            if (item == null
                    || item.name.isEmpty()
                    || item.name.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 1024
                    || item.coding.isEmpty()
                    || !safeToken(item.coding, 256)) return invalid();
        }
        return QueryAttempt.branch(
                "listed",
                new ListQRCodesOutput(java.util.Arrays.asList(data.list), next, data.total),
                Receipt.empty());
    }

    private static QueryAttempt<ListQRCodesOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid QR code response");
    }

    private static QueryAttempt<ListQRCodesOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ListQRCodesOutput(java.util.Collections.emptyList(), "", 0),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<ListQRCodesOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
