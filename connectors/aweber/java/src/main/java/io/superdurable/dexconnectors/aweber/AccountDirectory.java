// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.aweber;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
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

/** The AWeber account query and its operation-specific Dex Step configuration. */
public final class AccountDirectory {
    private static final String CONNECTOR = "aweber";
    private static final String OPERATION = "listAccounts";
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

    private AccountDirectory() {}

    /** Select a page of authorized accounts. */
    public static final class ListAccountsInput {
        /**
         * offset is the zero-based number of accounts to skip; zero starts at the first account.
         */
        @com.fasterxml.jackson.annotation.JsonInclude(
                com.fasterxml.jackson.annotation.JsonInclude.Include.NON_DEFAULT)
        public final long offset;

        /** limit is the maximum account count; zero uses the provider default of 100. */
        @com.fasterxml.jackson.annotation.JsonInclude(
                com.fasterxml.jackson.annotation.JsonInclude.Include.NON_DEFAULT)
        public final long limit;

        /** Restore ListAccountsInput from Dex wire fields. */
        @JsonCreator
        public ListAccountsInput(
                @JsonProperty("offset") long offset, @JsonProperty("limit") long limit) {
            this.offset = offset;
            this.limit = limit;
        }
    }

    /** Concrete Dex Step input for an account result. */
    public static final class ListAccountsResult extends QueryResult<AccountsPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListAccountsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AccountsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the account query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListAccountsInput, AccountsPage, ListAccountsResult>
                    newListAccountsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListAccountsInput, AccountsPage> operation,
                            ConnectionRef connection,
                            Function<I, ListAccountsInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("AWeber connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListAccountsResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ListAccountsOperation fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "aweber".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("AWeber connection is missing"));
        if (!"aweber".equals(selected.getProvider()))
            throw new IllegalArgumentException("AWeber connection provider differs");
        String base = "https://api.aweber.com";
        long timeout = 15000000000L;
        int limit = 1 << 20;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid AWeber API URL setting");
                    if (!value.textValue().isEmpty()) base = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid AWeber timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid AWeber response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown AWeber configuration field");
            }
        }
        AddressPolicy policy =
                "http".equalsIgnoreCase(URI.create(base).getScheme())
                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                        : AddressPolicy.PUBLIC_HTTPS;
        CredentialProvider<AWeberCredentials> provider =
                AWeberCredentials.fromProject(project, connectionName);
        return new ListAccountsOperation(
                provider, base, new ProviderHttpClient(Duration.ofNanos(timeout), policy), limit);
    }

    /** Reads one account list using bounded responses and a redirect-safe transport. */
    public static final class ListAccountsOperation
            implements Query<ListAccountsInput, AccountsPage> {
        private final CredentialProvider<AWeberCredentials> credentials;
        private final ProviderHttpTransport transport;
        private final ManifestCredentialRefreshDriver<AWeberCredentials> refresh;
        private final String endpoint;
        private final int maxResponseBytes;

        /** Use the deployment origin and the timeout and byte limit from the manifest. */
        public ListAccountsOperation(
                CredentialProvider<AWeberCredentials> credentials, String baseUrl) {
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
        public ListAccountsOperation(
                CredentialProvider<AWeberCredentials> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            String origin = ProviderHttp.validateBaseUrl(baseUrl);
            this.endpoint = origin;
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException("AWeber response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
            this.refresh =
                    new ManifestCredentialRefreshDriver<>(
                            "AWeber",
                            AUTHORIZATION,
                            AWeberCredentials.FIELDS,
                            transport,
                            java.util.Collections.emptyMap(),
                            Instant::now);
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<AccountsPage> invoke(Call call, ListAccountsInput input)
                throws InterruptedException {
            if (input.offset < 0 || input.limit < 0 || input.limit > 100)
                return failed("defect", FailureKind.VALIDATION, "Invalid AWeber offset or limit");
            long limit = input.limit == 0 ? 100 : input.limit;
            AWeberCredentials keys;
            try {
                keys = Credentials.resolveCredential(credentials, call, refresh);
            } catch (ReauthorizationRequiredException expired) {
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "AWeber connection needs authorization");
            } catch (IOException | RuntimeException unavailable) {
                return retry(
                        FailureKind.TRANSPORT,
                        "AWeber credential resolution failed",
                        Duration.ZERO);
            }
            if (keys == null
                    || !keys.hasRefreshCredentials()
                    || !ProviderHttp.isHeaderSafeCredential(keys.accessToken.reveal()))
                return failed("defect", FailureKind.AUTHENTICATION, "Invalid AWeber credentials");
            String token = keys.accessToken.reveal();
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder(
                                    "GET",
                                    endpoint
                                            + "/1.0/accounts?ws.size="
                                            + limit
                                            + "&ws.start="
                                            + input.offset)
                            .header("Accept", "application/json")
                            .header("Authorization", "Bearer " + token)
                            .build();
            try (ProviderHttpResponse response = transport.send(request)) {
                int status = response.getStatusCode();
                boolean retryable = status == 429 || status == 408 || status >= 500;
                byte[] body;
                try {
                    body = response.readBoundedBody(maxResponseBytes);
                } catch (BodyTooLargeException tooLarge) {
                    if (retryable) return classifyStatus(response);
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "AWeber response exceeded the configured limit");
                } catch (IOException interrupted) {
                    if (retryable) return classifyStatus(response);
                    throw interrupted;
                }
                if (containsAccessToken(body, token))
                    return failed(
                            "defect",
                            FailureKind.AUTHENTICATION,
                            "AWeber response contained a credential");
                if (retryable) return classifyStatus(response);
                if (status == 403 && isRateLimit(body))
                    return retry(
                            FailureKind.RATE_LIMIT,
                            "AWeber rate limited the request",
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now()));
                if (status != 200)
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "AWeber rejected HTTP " + status);
                try {
                    return decodePage(body, input.offset, limit);
                } catch (IOException malformed) {
                    return invalid();
                }
            } catch (IOException interrupted) {
                return retry(FailureKind.TRANSPORT, "AWeber request failed", Duration.ZERO);
            }
        }
    }

    private static final JsonNode AUTHORIZATION = readResource("refresh-authorization.json");

    private static boolean containsAccessToken(byte[] body, String token) {
        String wire = new String(body, java.nio.charset.StandardCharsets.UTF_8);
        if (wire.contains(token)) return true;
        if (wire.indexOf('\\') < 0) return false;
        try (com.fasterxml.jackson.core.JsonParser fields = JSON.getFactory().createParser(wire)) {
            com.fasterxml.jackson.core.JsonToken field;
            while ((field = fields.nextToken()) != null) {
                if ((field == com.fasterxml.jackson.core.JsonToken.FIELD_NAME
                                || field == com.fasterxml.jackson.core.JsonToken.VALUE_STRING)
                        && fields.getText().contains(token)) return true;
            }
        } catch (IOException ignored) {
            // The operation classifies malformed provider JSON.
        }
        return false;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                AccountDirectory.class.getResourceAsStream(
                        "/META-INF/dex-connectors/aweber/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid AWeber resource", e);
        }
    }

    private static QueryDefinition loadDefinition() {
        try {
            QueryDefinition definition =
                    JSON.treeToValue(
                            readResource("operation-definitions.json").get(OPERATION),
                            QueryDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException error) {
            throw new ExceptionInInitializerError(error);
        }
    }

    private static QueryAttempt<AccountsPage> classifyStatus(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(FailureKind.RATE_LIMIT, "AWeber rate limited the request", delay);
        return retry(FailureKind.AVAILABILITY, "AWeber is temporarily unavailable", delay);
    }

    private static final class ProviderPage {
        public ProviderAccount[] entries;
        public long start;

        @JsonProperty("total_size")
        public long total;
    }

    private static final class ProviderAccount {
        public long id;
        public String company;
    }

    private static final class ErrorEnvelope {
        public ProviderError error;
    }

    private static final class ProviderError {
        public String type;
        public String message;
    }

    private static boolean isRateLimit(byte[] body) {
        try {
            ErrorEnvelope envelope = JSON.readValue(body, ErrorEnvelope.class);
            return envelope != null
                    && envelope.error != null
                    && "ForbiddenError".equals(envelope.error.type)
                    && "Rate Limit Error".equalsIgnoreCase(envelope.error.message);
        } catch (IOException invalid) {
            return false;
        }
    }

    private static QueryAttempt<AccountsPage> decodePage(byte[] body, long offset, long limit)
            throws IOException {
        ProviderPage page = JSON.readValue(body, ProviderPage.class);
        if (page == null
                || page.entries == null
                || page.start != offset
                || page.total < page.entries.length) return invalid();
        java.util.List<AccountsPage.Account> accounts =
                new java.util.ArrayList<>(page.entries.length);
        for (ProviderAccount account : page.entries) {
            if (account == null
                    || account.id <= 0
                    || account.id > Integer.MAX_VALUE
                    || account.company == null) return invalid();
            accounts.add(new AccountsPage.Account(Long.toString(account.id), account.company));
        }
        return QueryAttempt.branch(
                "listed", new AccountsPage(accounts, offset, limit, page.total), Receipt.empty());
    }

    private static QueryAttempt<AccountsPage> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid account response");
    }

    private static QueryAttempt<AccountsPage> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new AccountsPage(java.util.Collections.emptyList(), 0, 0, 0),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<AccountsPage> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
