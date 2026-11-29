// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshbooks;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.net.URI;
import java.time.*;
import java.util.*;

/** Shared binding for bounded FreshBooks invoice reads and renewable OAuth credentials. */
public final class FreshBooksClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private static final JsonNode AUTHORIZATION = readResource("refresh-authorization.json");
    private final CredentialProvider<FreshBooksCredentials> credentials;
    private final ManifestCredentialRefreshDriver<FreshBooksCredentials> refresh;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final long byteLimit;

    /**
     * Bind a configured API root, a caller-owned transport, and a positive response limit in bytes.
     */
    public FreshBooksClient(
            CredentialProvider<FreshBooksCredentials> credentials,
            String baseUrl,
            String redirectUri,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid FreshBooks endpoint or response size");
        this.byteLimit = maxResponseBytes;
        com.fasterxml.jackson.databind.node.ObjectNode authorization = AUTHORIZATION.deepCopy();
        ((com.fasterxml.jackson.databind.node.ObjectNode)
                        authorization.path("oauth2").path("refresh"))
                .putObject("additionalParameters")
                .put("redirect_uri", validateRedirectUri(redirectUri));
        this.refresh =
                new ManifestCredentialRefreshDriver<>(
                        "FreshBooks",
                        authorization,
                        FreshBooksCredentials.FIELDS,
                        transport,
                        Collections.emptyMap(),
                        Instant::now);
    }

    /** Load the connection's settings and bind its refresh-capable project credential provider. */
    public static FreshBooksClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "freshbooks".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("FreshBooks connection is missing"));
        if (!"freshbooks".equals(selected.getProvider()))
            throw new IllegalArgumentException("FreshBooks connection provider differs");
        String base = "https://api.freshbooks.com";
        String redirectUri = null;
        long timeout = 15000000000L;
        long limit = 1 << 20;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid FreshBooks API URL setting");
                    if (!value.textValue().isEmpty()) base = value.textValue();
                    break;
                case "redirectUri":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid FreshBooks redirect URI");
                    redirectUri = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid FreshBooks timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid FreshBooks response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown FreshBooks configuration field");
            }
        }
        if (redirectUri == null)
            throw new IllegalArgumentException("FreshBooks redirect URI is required");
        AddressPolicy policy =
                "http".equalsIgnoreCase(URI.create(base).getScheme())
                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                        : AddressPolicy.PUBLIC_HTTPS;
        return new FreshBooksClient(
                FreshBooksCredentials.fromProject(project, connectionName),
                base,
                redirectUri,
                new ProviderHttpClient(Duration.ofNanos(timeout), policy),
                limit);
    }

    /** Read one invoice from an accounting account. */
    public Query<GetInvoiceInput, Invoice> getInvoice() {
        return new InvoiceQueries.Get(this);
    }

    /** Read a page of invoices in provider order. */
    public Query<ListInvoicesInput, InvoicePage> listInvoices() {
        return new InvoiceQueries.ListPage(this);
    }

    abstract static class InvoiceQuery<I, O> implements Query<I, O> {
        final FreshBooksClient client;
        final String operation;
        final O empty;
        private final QueryDefinition definition;

        InvoiceQuery(FreshBooksClient client, String operation, O empty) {
            this.client = client;
            this.operation = operation;
            this.empty = empty;
            try {
                definition =
                        JSON.treeToValue(DEFINITIONS.required(operation), QueryDefinition.class);
                definition.validate();
            } catch (IOException e) {
                throw new IllegalStateException("Invalid generated FreshBooks operation", e);
            }
        }

        public final QueryDefinition definition() {
            return definition;
        }

        abstract String suffix(I input) throws IOException;

        abstract O decode(byte[] body, I input) throws IOException;

        abstract String successBranch();

        public final QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
            String path;
            try {
                path = suffix(input);
            } catch (IOException | IllegalArgumentException e) {
                return failed(
                        "defect",
                        FailureKind.VALIDATION,
                        "FreshBooks account ID or "
                                + ("getInvoice".equals(operation) ? "invoice ID" : "page")
                                + " is invalid");
            }
            String token;
            try {
                FreshBooksCredentials resolved =
                        Credentials.resolveCredential(client.credentials, call, client.refresh);
                token =
                        resolved == null || !resolved.hasRequiredFields()
                                ? ""
                                : resolved.accessToken.reveal();
            } catch (ReauthorizationRequiredException e) {
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "FreshBooks OAuth credentials are unavailable or invalid");
            } catch (IOException | RuntimeException e) {
                return retry(FailureKind.TRANSPORT, "FreshBooks request failed", Duration.ZERO);
            }
            if (!ProviderHttp.isHeaderSafeCredential(token))
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "FreshBooks OAuth credentials are unavailable or invalid");
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("GET", client.baseUrl + path)
                            .header("Authorization", "Bearer " + token)
                            .header("Accept", "application/json")
                            .build();
            try (ProviderHttpResponse response = client.transport.send(request)) {
                int status = response.getStatusCode();
                byte[] body = null;
                IOException readError = null;
                boolean oversized = false;
                try {
                    body = response.readBoundedBody(client.byteLimit);
                } catch (BodyTooLargeException e) {
                    oversized = true;
                } catch (IOException e) {
                    readError = e;
                }
                if (body != null && containsAccessToken(body, token))
                    return failed(
                            "defect",
                            FailureKind.AUTHENTICATION,
                            "FreshBooks OAuth credentials are unavailable or invalid");
                if (status == 408 || status == 429 || status >= 500)
                    return retry(
                            status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                            status == 429
                                    ? "FreshBooks rate limited the request"
                                    : "FreshBooks is temporarily unavailable",
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now()));
                if (oversized)
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "FreshBooks response exceeded the configured limit");
                if (readError != null)
                    return retry(
                            FailureKind.TRANSPORT,
                            "FreshBooks response was interrupted",
                            Duration.ZERO);
                if (status == 404)
                    return "getInvoice".equals(operation)
                            ? QueryAttempt.branch("missing", empty, Receipt.empty())
                            : failed(
                                    "missing",
                                    FailureKind.NOT_FOUND,
                                    "FreshBooks did not find the account");
                if (status != 200)
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "FreshBooks rejected HTTP " + status);
                try {
                    return QueryAttempt.branch(
                            successBranch(), decode(body, input), Receipt.empty());
                } catch (IOException | IllegalArgumentException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "getInvoice".equals(operation)
                                    ? "FreshBooks returned invalid invoice JSON"
                                    : "FreshBooks returned invalid invoice page JSON");
                }
            } catch (IOException e) {
                return retry(FailureKind.TRANSPORT, "FreshBooks request failed", Duration.ZERO);
            }
        }

        private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
            return QueryAttempt.branch(
                    branch,
                    empty,
                    Receipt.empty(),
                    new Failure(kind, "freshbooks", operation, message));
        }

        private QueryAttempt<O> retry(FailureKind kind, String message, Duration delay) {
            return QueryAttempt.retry(new Failure(kind, "freshbooks", operation, message), delay);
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

    private static String validateRedirectUri(String endpoint) {
        try {
            URI uri = URI.create(endpoint);
            if ("https".equalsIgnoreCase(uri.getScheme())
                    && uri.getRawQuery() == null
                    && uri.getHost() != null
                    && uri.getRawUserInfo() == null
                    && uri.getFragment() == null) return endpoint;
        } catch (IllegalArgumentException ignored) {
            // Omit the original URI from configuration errors.
        }
        throw new IllegalArgumentException("Invalid FreshBooks redirect URI");
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                FreshBooksClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/freshbooks/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid FreshBooks resource", e);
        }
    }
}
