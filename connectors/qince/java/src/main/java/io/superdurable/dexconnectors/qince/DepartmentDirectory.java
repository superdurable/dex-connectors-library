// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qince;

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
import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Duration;
import java.time.Instant;
import java.util.Iterator;
import java.util.Map;
import java.util.Objects;
import java.util.function.Function;
import java.util.function.LongSupplier;
import java.util.function.Supplier;

/** The Qince department query and its operation-specific Dex Step configuration. */
public final class DepartmentDirectory {
    private static final String CONNECTOR = "qince";
    private static final String OPERATION = "listDepartments";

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

    private static final java.security.SecureRandom MESSAGE_ENTROPY =
            new java.security.SecureRandom();
    private static final QueryDefinition DEFINITION = loadDefinition();

    private DepartmentDirectory() {}

    /** Request the department directory associated with the connection. */
    public static final class ListDepartmentsInput {}

    /** Credentials resolved for each signed OpenAPI request. */
    public static final class Credentials {
        /** Enterprise OpenID from the OpenAPI settings. */
        public final String openId;

        /** Application signing key held outside Flow state. */
        public final SecretString appKey;

        /** Bind the enterprise OpenID and its signing key. */
        public Credentials(String openId, SecretString appKey) {
            this.openId = Objects.requireNonNull(openId);
            this.appKey = Objects.requireNonNull(appKey);
        }
    }

    /** Concrete Dex Step input for a department result. */
    public static final class ListDepartmentsResult extends QueryResult<ListDepartmentsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListDepartmentsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListDepartmentsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the department query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListDepartmentsInput, ListDepartmentsOutput, ListDepartmentsResult>
                    newListDepartmentsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListDepartmentsInput, ListDepartmentsOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListDepartmentsInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Qince connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListDepartmentsResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ListDepartmentsOperation fromProject(
            LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "qince".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Qince connection is missing"));
        if (!"qince".equals(selected.getProvider()))
            throw new IllegalArgumentException("Qince connection provider differs");
        String baseUrl = "";
        long timeout = 10000000000L;
        int limit = 2 << 20;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Qince origin");
                    baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() <= 0)
                        throw new IllegalArgumentException("Invalid Qince timeout setting");
                    timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Qince response limit");
                    limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Qince configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("qince", connectionName),
                        material -> {
                            JsonNode openId = material.path("open_id"),
                                    appKey = material.path("app_key");
                            if (material.size() != 2 || !openId.isTextual() || !appKey.isTextual())
                                throw new IllegalArgumentException("Invalid Qince credentials");
                            return new Credentials(
                                    openId.textValue(), new SecretString(appKey.textValue()));
                        },
                        null);
        return new ListDepartmentsOperation(
                provider,
                baseUrl,
                new ProviderHttpClient(Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Performs one bounded, redirect-safe provider request per Execute attempt. */
    public static final class ListDepartmentsOperation
            implements Query<ListDepartmentsInput, ListDepartmentsOutput> {
        private final CredentialProvider<Credentials> credentials;
        private final ProviderHttpTransport transport;
        private final String endpoint;
        private final int maxResponseBytes;

        private final LongSupplier timestamp;
        private final Supplier<String> messageID;

        /** Use the supplied official OpenAPI origin with the manifest timeout and size defaults. */
        public ListDepartmentsOperation(
                CredentialProvider<Credentials> credentials, String baseUrl) {
            this(
                    credentials,
                    baseUrl,
                    new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
                    2 << 20);
        }

        /** Use a configured provider base URL, transport and positive response size limit. */
        public ListDepartmentsOperation(
                CredentialProvider<Credentials> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this(
                    credentials,
                    baseUrl,
                    transport,
                    maxResponseBytes,
                    System::currentTimeMillis,
                    DepartmentDirectory::newMessageId);
        }

        ListDepartmentsOperation(
                CredentialProvider<Credentials> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes,
                LongSupplier timestamp,
                Supplier<String> messageID) {
            String origin = ProviderHttp.validateBaseUrl(baseUrl);
            java.net.URI uri = java.net.URI.create(origin);
            String host = uri.getHost();
            if (!"https".equals(uri.getScheme())
                    || host == null
                    || !uri.getPath().isEmpty()
                    || !(host.equals("openapi.qince.com")
                            || host.startsWith("openapi.") && host.endsWith(".qince.com")))
                throw new IllegalArgumentException(
                        "Qince requires an official OpenAPI HTTPS origin");
            this.endpoint = origin;
            this.timestamp = Objects.requireNonNull(timestamp);
            this.messageID = Objects.requireNonNull(messageID);
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException("Qince response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<ListDepartmentsOutput> invoke(Call call, ListDepartmentsInput input)
                throws InterruptedException {
            Credentials key;
            try {
                key = credentials.resolve(call);
            } catch (IOException error) {
                key = null;
            }
            if (key == null
                    || !key.openId.matches("[A-Za-z0-9]{19}")
                    || !key.appKey.reveal().matches("[A-Za-z0-9]{18}"))
                return failed("defect", FailureKind.AUTHENTICATION, "Invalid Qince credentials");
            long milliseconds = timestamp.getAsLong();
            String id = messageID.get();
            String digest = signature(key.appKey.reveal(), milliseconds);
            String url =
                    endpoint
                            + "/api/organization/v1/queryOrganization/"
                            + key.openId
                            + "/"
                            + milliseconds
                            + "/"
                            + digest
                            + "/"
                            + id;
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("POST", url)
                            .header("Accept", "application/json")
                            .header("Content-Type", "application/json")
                            .body("{}".getBytes(StandardCharsets.UTF_8))
                            .build();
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
                                            : FailureKind.PROVIDER_REJECTION;
                    return failed("providerRejected", kind, "Qince rejected the request");
                }
                try {
                    return decodeDepartments(body, id, key.appKey.reveal());
                } catch (IOException invalidJSON) {
                    return invalid();
                }
            } catch (BodyTooLargeException error) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Qince response exceeded the configured limit");
            } catch (IOException error) {
                return retry(FailureKind.AVAILABILITY, "Qince request failed", Duration.ZERO);
            }
        }
    }

    private static String newMessageId() {
        byte[] entropy = new byte[16];
        MESSAGE_ENTROPY.nextBytes(entropy);
        return String.format("%032x", new BigInteger(1, entropy));
    }

    private static String signature(String appKey, long milliseconds) {
        try {
            byte[] hash =
                    MessageDigest.getInstance("MD5")
                            .digest(
                                    ("{}|" + appKey + "|" + milliseconds)
                                            .getBytes(StandardCharsets.UTF_8));
            return String.format("%032x", new BigInteger(1, hash));
        } catch (NoSuchAlgorithmException unavailable) {
            throw new IllegalStateException("MD5 is required for Qince OpenAPI", unavailable);
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/qince/operation-definitions.json";
        try (InputStream input = DepartmentDirectory.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<ListDepartmentsOutput> classifyStatus(
            ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(
                    FailureKind.RATE_LIMIT, "Qince rate limited the department request", delay);
        return retry(FailureKind.AVAILABILITY, "Qince is temporarily unavailable", delay);
    }

    private static final class DirectoryResponse {
        @com.fasterxml.jackson.databind.annotation.JsonDeserialize(using = ResultCodeDecoder.class)
        public String return_code;

        public String msg_id;
        public JsonNode response_data;
    }

    private static final class ResultCodeDecoder extends JsonDeserializer<String> {
        @Override
        public String getNullValue(DeserializationContext context) {
            return "null";
        }

        @Override
        public String deserialize(
                com.fasterxml.jackson.core.JsonParser parser, DeserializationContext context)
                throws IOException {
            String code = parser.getText();
            parser.skipChildren();
            return code;
        }
    }

    private static final class WireDepartment {
        public String id, org_code, org_name, org_status;
    }

    private static boolean whitespace(int code) {
        return (Character.isWhitespace(code) && !(code >= 28 && code <= 31))
                || Character.isSpaceChar(code)
                || code == 0x85;
    }

    private static boolean validText(String value, int maximum, String secret) {
        return value != null
                && !value.isEmpty()
                && value.codePointCount(0, value.length()) <= maximum
                && !whitespace(value.codePointAt(0))
                && !whitespace(value.codePointBefore(value.length()))
                && !value.contains(secret)
                && value.indexOf(0) < 0
                && value.indexOf(13) < 0
                && value.indexOf(10) < 0;
    }

    private static QueryAttempt<ListDepartmentsOutput> decodeDepartments(
            byte[] body, String id, String secret) throws IOException {
        DirectoryResponse envelope = JSON.readValue(body, DirectoryResponse.class);
        if (envelope == null || envelope.return_code == null || !id.equals(envelope.msg_id))
            return invalid();
        if (!"0".equals(envelope.return_code))
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "Qince rejected the department query");
        JsonNode data = envelope.response_data;
        if (data != null && data.isTextual()) data = JSON.readTree(data.textValue());
        if (data == null || !data.isArray() || data.size() > 10000) return invalid();
        java.util.List<ListDepartmentsOutput.Department> departments =
                new java.util.ArrayList<>(data.size());
        for (JsonNode record : data) {
            WireDepartment item = JSON.treeToValue(record, WireDepartment.class);
            if (item == null
                    || !validText(item.id, 32, secret)
                    || !validText(item.org_code, 100, secret)
                    || !validText(item.org_name, 100, secret)
                    || !("0".equals(item.org_status) || "1".equals(item.org_status)))
                return invalid();
            departments.add(
                    new ListDepartmentsOutput.Department(
                            item.id, item.org_name, item.org_code, "1".equals(item.org_status)));
        }
        return QueryAttempt.branch(
                "listed", new ListDepartmentsOutput(departments), Receipt.empty());
    }

    private static QueryAttempt<ListDepartmentsOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid department response");
    }

    private static QueryAttempt<ListDepartmentsOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ListDepartmentsOutput(java.util.Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<ListDepartmentsOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
