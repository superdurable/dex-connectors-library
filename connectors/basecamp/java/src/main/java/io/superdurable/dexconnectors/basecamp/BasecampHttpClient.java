// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.io.InputStream;
import java.net.URI;
import java.time.*;
import java.util.*;
import java.util.function.Supplier;

final class BasecampHttpClient {
    private static final ObjectMapper JSON = new ObjectMapper();
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private static final JsonNode AUTHORIZATION = readResource("refresh-authorization.json");
    private final String endpoint;
    private final ProviderHttpTransport transport;
    private final int maxResponseBytes;
    private final CredentialProvider<BasecampCredentials> credentials;
    private final ManifestCredentialRefreshDriver<BasecampCredentials> refresh;

    BasecampHttpClient(
            CredentialProvider<BasecampCredentials> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this.endpoint = ProviderHttp.validateBaseUrl(baseUrl);
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0) {
            throw new IllegalArgumentException("Basecamp response limit must be positive");
        }
        this.maxResponseBytes = maxResponseBytes;
        this.refresh =
                new ManifestCredentialRefreshDriver<>(
                        "Basecamp",
                        AUTHORIZATION,
                        BasecampCredentials.FIELDS,
                        transport,
                        java.util.Collections.emptyMap(),
                        Instant::now);
    }

    static BasecampHttpClient fromProject(
            LoadedProject project, String connectionName, boolean resources) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "basecamp".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "Basecamp connection is missing"));
        if (!"basecamp".equals(selected.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider differs");
        String base = "https://launchpad.37signals.com";
        String resourceBase = "https://3.basecampapi.com";
        long timeout = 15000000000L;
        int limit = 1 << 20;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Basecamp API URL setting");
                    if (!value.textValue().isEmpty()) base = value.textValue();
                    break;
                case "apiBaseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException(
                                "Invalid Basecamp resource API URL setting");
                    if (!value.textValue().isEmpty()) resourceBase = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Basecamp timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Basecamp response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Basecamp configuration field");
            }
        }
        ProviderHttp.validateBaseUrl(base);
        ProviderHttp.validateBaseUrl(resourceBase);
        String endpoint = resources ? resourceBase : base;
        AddressPolicy policy =
                "http".equalsIgnoreCase(URI.create(endpoint).getScheme())
                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                        : AddressPolicy.PUBLIC_HTTPS;
        CredentialProvider<BasecampCredentials> provider =
                BasecampCredentials.fromProject(project, connectionName);
        return new BasecampHttpClient(
                provider,
                endpoint,
                new ProviderHttpClient(Duration.ofNanos(timeout), policy),
                limit);
    }

    interface Decoder<O> {
        O decode(byte[] body) throws IOException;
    }

    <O> QueryAttempt<O> read(
            Call call, String path, boolean singular, Outcome<O> outcome, Decoder<O> decoder)
            throws InterruptedException {
        try {
            Response response = exchange(call, "GET", path, null);
            if (singular && response.status == 404)
                return outcome.failed(
                        "notFound", FailureKind.NOT_FOUND, "Basecamp resource does not exist");
            if (response.status != 200)
                return outcome.failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "Basecamp rejected HTTP " + response.status);
            try {
                return QueryAttempt.branch(
                        singular ? "found" : "listed",
                        decoder.decode(response.body),
                        Receipt.empty());
            } catch (IOException malformed) {
                return outcome.failed(
                        "invalidResponse", FailureKind.PROTOCOL, "Basecamp returned invalid JSON");
            }
        } catch (ExchangeFailure failure) {
            if (failure.kind == FailureKind.AUTHENTICATION)
                return outcome.failed("defect", failure.kind, failure.getMessage());
            if (failure.kind == FailureKind.RESPONSE_TOO_LARGE)
                return outcome.failed("invalidResponse", failure.kind, failure.getMessage());
            return outcome.retry(failure.kind, failure.getMessage(), failure.delay);
        }
    }

    static final class Response {
        final int status;
        final byte[] body;

        Response(int status, byte[] body) {
            this.status = status;
            this.body = body;
        }
    }

    static final class ExchangeFailure extends IOException {
        final FailureKind kind;
        final Duration delay;
        final int status;

        ExchangeFailure(FailureKind kind, String message) {
            this(kind, message, Duration.ZERO);
        }

        ExchangeFailure(FailureKind kind, String message, Duration delay) {
            this(kind, message, delay, 0);
        }

        ExchangeFailure(FailureKind kind, String message, Duration delay, int status) {
            super(message);
            this.status = status;
            this.kind = kind;
            this.delay = delay;
        }
    }

    Response exchange(Call call, String method, String path, byte[] payload)
            throws InterruptedException, ExchangeFailure {
        BasecampCredentials keys;
        try {
            keys = Credentials.resolveCredential(credentials, call, refresh);
        } catch (ReauthorizationRequiredException expired) {
            throw new ExchangeFailure(
                    FailureKind.AUTHENTICATION, "Basecamp connection needs authorization");
        } catch (IOException | RuntimeException unavailable) {
            throw new ExchangeFailure(
                    FailureKind.TRANSPORT, "Basecamp credential resolution failed");
        }
        if (keys == null
                || !ProviderHttp.isHeaderSafeCredential(keys.accessToken.reveal())
                || (!"GET".equals(method) && !keys.hasWriteCredentials()))
            throw new ExchangeFailure(FailureKind.AUTHENTICATION, "Invalid Basecamp credentials");
        String token = keys.accessToken.reveal();
        ProviderHttpRequest.Builder request =
                ProviderHttpRequest.newBuilder(method, endpoint + path)
                        .header("Accept", "application/json")
                        .header("User-Agent", "Dex Connector (support@superdurable.io)")
                        .header("Authorization", "Bearer " + token);
        if (payload != null) request.header("Content-Type", "application/json").body(payload);
        try (ProviderHttpResponse response = transport.send(request.build())) {
            int status = response.getStatusCode();
            byte[] body = null;
            ExchangeFailure readFailure = null;
            try {
                body = response.readBoundedBody(maxResponseBytes);
            } catch (BodyTooLargeException large) {
                readFailure =
                        new ExchangeFailure(
                                FailureKind.RESPONSE_TOO_LARGE,
                                "Basecamp response exceeded the configured limit");
            } catch (IOException interrupted) {
                readFailure =
                        new ExchangeFailure(
                                FailureKind.TRANSPORT, "Basecamp response was interrupted");
            }
            boolean temporaryWriteRefusal =
                    !"GET".equals(method) && (status == 429 || status == 503);
            if (!temporaryWriteRefusal && body != null && containsAccessToken(body, token))
                throw new ExchangeFailure(
                        FailureKind.AUTHENTICATION, "Basecamp response contained a credential");
            if (status == 429 || status == 408 || status >= 500) {
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now());
                throw status == 429
                        ? new ExchangeFailure(
                                FailureKind.RATE_LIMIT,
                                "Basecamp rate limited the request",
                                delay,
                                status)
                        : new ExchangeFailure(
                                FailureKind.AVAILABILITY,
                                "Basecamp is temporarily unavailable",
                                delay,
                                status);
            }
            if (readFailure != null) throw readFailure;
            return new Response(status, body);
        } catch (ExchangeFailure classified) {
            throw classified;
        } catch (IOException unavailable) {
            throw new ExchangeFailure(FailureKind.TRANSPORT, "Basecamp request failed");
        }
    }

    static final class Outcome<O> {
        private final String operation;
        private final Supplier<O> empty;

        Outcome(String operation, Supplier<O> empty) {
            this.operation = operation;
            this.empty = empty;
        }

        QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
            return QueryAttempt.branch(
                    branch,
                    empty.get(),
                    Receipt.empty(),
                    new Failure(kind, "basecamp", operation, message));
        }

        QueryAttempt<O> retry(FailureKind kind, String message, Duration delay) {
            return QueryAttempt.retry(new Failure(kind, "basecamp", operation, message), delay);
        }
    }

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
                BasecampHttpClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/basecamp/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Basecamp resource", e);
        }
    }

    static QueryDefinition loadDefinition(String operation) {
        try {
            QueryDefinition definition =
                    JSON.treeToValue(DEFINITIONS.get(operation), QueryDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException error) {
            throw new ExceptionInInitializerError(error);
        }
    }

    static MutationDefinition loadMutationDefinition(String operation) {
        try {
            MutationDefinition definition =
                    JSON.treeToValue(DEFINITIONS.get(operation), MutationDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException error) {
            throw new ExceptionInInitializerError(error);
        }
    }
}
