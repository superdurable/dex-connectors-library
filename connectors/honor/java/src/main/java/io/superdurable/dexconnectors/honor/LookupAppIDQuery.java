// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.honor;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.Objects;

final class LookupAppIDQuery implements Query<LookupAppIDInput, LookupAppIDOutput> {
    private static final QueryDefinition DEFINITION =
            HonorClient.definition("lookupAppID", QueryDefinition.class);
    private static final LookupAppIDOutput EMPTY = new LookupAppIDOutput("", 0);
    private final HonorClient client;

    LookupAppIDQuery(HonorClient client) {
        this.client = Objects.requireNonNull(client);
    }

    @Override
    public QueryDefinition definition() {
        return DEFINITION;
    }

    @Override
    public QueryAttempt<LookupAppIDOutput> invoke(Call call, LookupAppIDInput input)
            throws InterruptedException {
        if (input == null
                || input.packageName == null
                || input.packageName.length() > 255
                || !input.packageName.matches("[A-Za-z][A-Za-z0-9_]*(\\.[A-Za-z][A-Za-z0-9_]*)+"))
            return failed("defect", FailureKind.VALIDATION, "Invalid Android package name");
        HonorClient.Credentials credentials = client.resolve(call);
        if (credentials == null
                || !HonorClient.validCredential(credentials.clientID.reveal())
                || !HonorClient.validCredential(credentials.clientSecret.reveal()))
            return failed("defect", FailureKind.AUTHENTICATION, "Invalid connection credentials");
        try {
            String form =
                    "client_id="
                            + encodeFormValue(credentials.clientID.reveal())
                            + "&client_secret="
                            + encodeFormValue(credentials.clientSecret.reveal())
                            + "&grant_type=client_credentials";
            ProviderHttpRequest tokenRequest =
                    ProviderHttpRequest.newBuilder(
                                    "POST", "https://iam.developer.honor.com/auth/token")
                            .header("Accept", "application/json")
                            .header("Content-Type", "application/x-www-form-urlencoded")
                            .body(form.getBytes(StandardCharsets.UTF_8))
                            .build();
            Token token;
            try (ProviderHttpResponse response = client.send(tokenRequest)) {
                QueryAttempt<LookupAppIDOutput> failure = httpFailure(response);
                if (failure != null) return failure;
                token = read(response, Token.class);
                if (token == null
                        || !HonorClient.validCredential(token.access_token)
                        || token.expires_in <= 0
                        || !"Bearer".equals(token.token_type)) return invalid();
            }
            ProviderHttpRequest lookup =
                    ProviderHttpRequest.newBuilder(
                                    "GET",
                                    "https://appmarket-openapi-drcn.cloud.honor.com/openapi/v1/publish/get-app-id?pkgName="
                                            + input.packageName)
                            .header("Accept", "application/json")
                            .header("Authorization", "Bearer " + token.access_token)
                            .build();
            try (ProviderHttpResponse response = client.send(lookup)) {
                QueryAttempt<LookupAppIDOutput> failure = httpFailure(response);
                if (failure != null) return failure;
                Apps apps = read(response, Apps.class);
                if (apps == null || apps.code == null) return invalid();
                if (apps.code != 0)
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "HONOR rejected the app query");
                if (apps.data == null || apps.data.length == 0)
                    return QueryAttempt.branch(
                            "notFound",
                            new LookupAppIDOutput(input.packageName, 0),
                            Receipt.empty());
                App app = apps.data[0];
                if (apps.data.length != 1
                        || app == null
                        || !input.packageName.equals(app.packageName)
                        || app.appId <= 0) return invalid();
                return QueryAttempt.branch(
                        "found",
                        new LookupAppIDOutput(input.packageName, app.appId),
                        Receipt.empty());
            }
        } catch (BodyTooLargeException oversized) {
            return failed(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Response exceeded configured limit");
        } catch (com.fasterxml.jackson.core.JsonProcessingException malformed) {
            return invalid();
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private <T> T read(ProviderHttpResponse response, Class<T> type) throws IOException {
        byte[] body = response.readBoundedBody(client.byteLimit());
        return HonorClient.JSON.readValue(new String(body, StandardCharsets.UTF_8), type);
    }

    private QueryAttempt<LookupAppIDOutput> httpFailure(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        if (status == 429 || status == 408 || status >= 500)
            return retry(
                    status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                    delay(response));
        return status == 200
                ? null
                : failed(
                        "providerRejected",
                        status == 401
                                ? FailureKind.AUTHENTICATION
                                : status == 403
                                        ? FailureKind.AUTHORIZATION
                                        : FailureKind.PROVIDER_REJECTION,
                        "Provider rejected HTTP request");
    }

    private Duration delay(ProviderHttpResponse response) {
        return ProviderHttp.parseRetryAfter(
                response.getHeaders().first("Retry-After"), Instant.now());
    }

    private static String encodeFormValue(String value) throws IOException {
        return URLEncoder.encode(value, "UTF-8").replace("*", "%2A").replace("%7E", "~");
    }

    private static QueryAttempt<LookupAppIDOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
    }

    private static QueryAttempt<LookupAppIDOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "honor", "lookupAppID", "Provider temporarily unavailable"),
                delay);
    }

    private static QueryAttempt<LookupAppIDOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch, EMPTY, Receipt.empty(), new Failure(kind, "honor", "lookupAppID", message));
    }

    private static final class Token {
        public String access_token;
        public String token_type;
        public long expires_in;
    }

    private static final class Apps {
        public Long code;
        public App[] data;
    }

    private static final class App {
        public String packageName;
        public long appId;
    }
}
