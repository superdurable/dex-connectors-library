// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.greenhouse;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.net.URI;
import java.time.*;
import java.util.*;

/** Shared binding for bounded Greenhouse candidate reads and renewable OAuth credentials. */
public final class GreenhouseClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private static final JsonNode AUTHORIZATION = readResource("refresh-authorization.json");
    private final CredentialProvider<GreenhouseCredentials> credentials;
    private final ManifestCredentialRefreshDriver<GreenhouseCredentials> refresh;
    private final ProviderHttpTransport transport;
    final String baseUrl;
    private final long byteLimit;

    /**
     * Bind a configured API root, a caller-owned transport, and a positive response limit in bytes.
     */
    public GreenhouseClient(
            CredentialProvider<GreenhouseCredentials> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Greenhouse endpoint or response size");
        this.byteLimit = maxResponseBytes;
        if (!this.baseUrl.endsWith("/v3"))
            throw new IllegalArgumentException("Greenhouse Harvest URL must end in /v3");
        this.refresh =
                new ManifestCredentialRefreshDriver<>(
                        "Greenhouse",
                        AUTHORIZATION,
                        GreenhouseCredentials.FIELDS,
                        transport,
                        Collections.emptyMap(),
                        Instant::now);
    }

    /** Load the connection's settings and bind its refresh-capable project credential provider. */
    public static GreenhouseClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "greenhouse".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Greenhouse connection is missing"));
        if (!"greenhouse".equals(selected.getProvider()))
            throw new IllegalArgumentException("Greenhouse connection provider differs");
        String base = "https://harvest.greenhouse.io/v3";
        long timeout = 15000000000L;
        long limit = 1 << 20;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Greenhouse API URL setting");
                    if (!value.textValue().isEmpty()) base = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Greenhouse timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Greenhouse response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Greenhouse configuration field");
            }
        }
        AddressPolicy policy =
                "http".equalsIgnoreCase(URI.create(base).getScheme())
                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                        : AddressPolicy.PUBLIC_HTTPS;
        return new GreenhouseClient(
                GreenhouseCredentials.fromProject(project, connectionName),
                base,
                new ProviderHttpClient(Duration.ofNanos(timeout), policy),
                limit);
    }

    /** Read one candidate by Harvest ID. */
    public Query<GetCandidateInput, CandidateProfile> getCandidate() {
        return new CandidateQueries.Get(this);
    }

    /** Read a page of candidates in provider order. */
    public Query<ListCandidatesInput, CandidateProfilesPage> listCandidates() {
        return new CandidateQueries.ListPage(this);
    }

    abstract static class CandidateQuery<I, O> implements Query<I, O> {
        final GreenhouseClient client;
        final String operation;
        final O empty;
        private final QueryDefinition definition;

        CandidateQuery(GreenhouseClient client, String operation, O empty) {
            this.client = client;
            this.operation = operation;
            this.empty = empty;
            try {
                definition =
                        JSON.treeToValue(DEFINITIONS.required(operation), QueryDefinition.class);
                definition.validate();
            } catch (IOException e) {
                throw new IllegalStateException("Invalid generated Greenhouse operation", e);
            }
        }

        public final QueryDefinition definition() {
            return definition;
        }

        abstract String suffix(I input) throws IOException;

        abstract O decode(byte[] body, String link, I input) throws IOException;

        abstract String successBranch();

        public final QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
            String path;
            try {
                path = suffix(input);
            } catch (IOException | IllegalArgumentException e) {
                return failed(
                        "defect",
                        FailureKind.VALIDATION,
                        "getCandidate".equals(operation)
                                ? "candidate ID must be positive"
                                : "page size or cursor is invalid");
            }
            String token;
            try {
                GreenhouseCredentials resolved =
                        Credentials.resolveCredential(client.credentials, call, client.refresh);
                token =
                        resolved == null || !resolved.hasClientId()
                                ? ""
                                : resolved.accessToken.reveal();
            } catch (ReauthorizationRequiredException e) {
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Greenhouse access token is unavailable or invalid");
            } catch (IOException | RuntimeException e) {
                return retry(FailureKind.TRANSPORT, "Greenhouse request failed", Duration.ZERO);
            }
            if (!ProviderHttp.isHeaderSafeCredential(token))
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Greenhouse access token is unavailable or invalid");
            try {
                return read(call, input, path, token, true);
            } catch (IOException ex) {
                return retry(FailureKind.TRANSPORT, "Greenhouse request failed", Duration.ZERO);
            }
        }

        private QueryAttempt<O> read(
                Call call, I input, String path, String token, boolean canRefresh)
                throws IOException, InterruptedException {
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("GET", client.baseUrl + path)
                            .header("Authorization", "Bearer " + token)
                            .header("Accept", "application/json")
                            .build();
            QueryAttempt<O> attempt;
            try (ProviderHttpResponse response = client.transport.send(request)) {
                attempt = classify(response, input, token);
                if (response.getStatusCode() != 401
                        || !"providerRejected".equals(attempt.getBranch())
                        || !canRefresh
                        || !(client.credentials instanceof RejectedCredentialRefreshingProvider))
                    return attempt;
            }
            try {
                GreenhouseCredentials next =
                        Credentials.resolveCredentialAfterRejection(
                                client.credentials, call, client.refresh);
                if (next != null && ProviderHttp.isHeaderSafeCredential(next.accessToken.reveal()))
                    return read(call, input, path, next.accessToken.reveal(), false);
                return attempt;
            } catch (ReauthorizationRequiredException rejected) {
                return attempt;
            }
        }

        private QueryAttempt<O> classify(ProviderHttpResponse response, I input, String token)
                throws IOException {
            int status = response.getStatusCode();
            String link = response.getHeaders().first("Link");
            if (link == null) link = "";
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
            if ((body != null && containsAccessToken(body, token))
                    || CandidateQueries.linkContainsToken(link, token))
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Greenhouse access token is unavailable or invalid");
            if (status == 408 || status == 429 || status >= 500)
                return retry(
                        status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                        status == 429
                                ? "Greenhouse rate limited the request"
                                : "Greenhouse is temporarily unavailable",
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now()));
            if (status == 404 && "getCandidate".equals(operation)) return notFound();
            if (status != 200)
                return failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "Greenhouse rejected HTTP " + status);
            if (oversized)
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Greenhouse response exceeded the configured limit");
            if (readError != null)
                return retry(
                        FailureKind.TRANSPORT,
                        "Greenhouse response was interrupted",
                        Duration.ZERO);
            try {
                O output = decode(body, link, input);
                return output == null
                        ? notFound()
                        : QueryAttempt.branch(successBranch(), output, Receipt.empty());
            } catch (IOException | IllegalArgumentException e) {
                return failed(
                        "invalidResponse",
                        FailureKind.PROTOCOL,
                        "getCandidate".equals(operation)
                                ? "Greenhouse returned invalid candidate JSON"
                                : "Greenhouse returned an invalid candidate page");
            }
        }

        private QueryAttempt<O> notFound() {
            return failed(
                    "notFound", FailureKind.NOT_FOUND, "Greenhouse did not expose the candidate");
        }

        private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
            return QueryAttempt.branch(
                    branch,
                    empty,
                    Receipt.empty(),
                    new Failure(kind, "greenhouse", operation, message));
        }

        private QueryAttempt<O> retry(FailureKind kind, String message, Duration delay) {
            return QueryAttempt.retry(new Failure(kind, "greenhouse", operation, message), delay);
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
                GreenhouseClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/greenhouse/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Greenhouse resource", e);
        }
    }
}
