// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amazonlambda;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import software.amazon.awssdk.auth.credentials.AwsCredentials;
import software.amazon.awssdk.auth.signer.Aws4Signer;
import software.amazon.awssdk.auth.signer.params.Aws4SignerParams;
import software.amazon.awssdk.http.ContentStreamProvider;
import software.amazon.awssdk.http.SdkHttpFullRequest;
import software.amazon.awssdk.http.SdkHttpMethod;
import software.amazon.awssdk.regions.Region;

import java.io.IOException;
import java.io.InputStream;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.Objects;

/** Lambda API binding for a Region, with per-attempt SigV4 credentials. */
public final class LambdaClient {
    static final String PROVIDER = "amazon-lambda";
    static final String FUNCTIONS = "/2015-03-31/functions";
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);

    // The Lambda contract signs the payload without an additional checksum header.
    @SuppressWarnings("deprecation")
    private static final Aws4Signer SIGNER = Aws4Signer.create();

    private static final JsonNode DEFINITIONS = readDefinitions();
    private final String region;
    private final String endpoint;
    private final int byteLimit;
    private final CredentialProvider<LambdaCredentials> credentials;
    private final ProviderHttpTransport transport;
    private final Clock clock;

    /**
     * Bind a client with an injected transport and clock. Blank Region and endpoint use manifest
     * defaults.
     */
    public LambdaClient(
            String region,
            String endpoint,
            int maxResponseBytes,
            CredentialProvider<LambdaCredentials> credentials,
            ProviderHttpTransport transport,
            Clock clock) {
        this.region = region(region);
        this.endpoint = endpoint(endpoint, this.region);
        if (maxResponseBytes < 0)
            throw new IllegalArgumentException("Invalid Lambda response limit");
        this.byteLimit = maxResponseBytes == 0 ? 2 << 20 : maxResponseBytes;
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.clock = Objects.requireNonNull(clock);
    }

    /** Bind the named Dex Web connection and use the SDK's redirect-safe HTTP transport. */
    public static LambdaClient fromProject(LoadedProject project, String name) {
        ConnectionConfiguration connection =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        PROVIDER.equals(entry.getConnectorId())
                                                && name.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Lambda connection is missing"));
        if (!PROVIDER.equals(connection.getProvider()))
            throw new IllegalArgumentException("Lambda connection provider differs");
        ObjectNode configuration = connection.getConfiguration();
        configuration
                .fieldNames()
                .forEachRemaining(
                        field -> {
                            if (!java.util.Arrays.asList(
                                            "region", "endpoint", "timeout", "maxResponseBytes")
                                    .contains(field))
                                throw new IllegalArgumentException(
                                        "Unknown Lambda configuration field");
                        });
        String region = region(text(configuration.path("region")));
        String endpoint = endpoint(text(configuration.path("endpoint")), region);
        JsonNode time = configuration.path("timeout");
        Duration timeout;
        if (time.isTextual()) timeout = GoDurations.parse(time.asText());
        else if (time.isMissingNode()) timeout = Duration.ZERO;
        else if (time.isIntegralNumber() && time.canConvertToLong())
            timeout = Duration.ofNanos(time.longValue());
        else throw new IllegalArgumentException("Invalid Lambda request timeout");
        if (timeout.isNegative())
            throw new IllegalArgumentException("Invalid Lambda request timeout");
        if (timeout.isZero()) timeout = Duration.ofSeconds(15);
        JsonNode bytes = configuration.path("maxResponseBytes");
        int limit;
        if (bytes.isMissingNode() || bytes.isTextual() && bytes.asText().isEmpty()) limit = 0;
        else if (bytes.isIntegralNumber() && bytes.canConvertToInt()) limit = bytes.intValue();
        else throw new IllegalArgumentException("Invalid Lambda response limit");

        ProjectCredentialProvider<LambdaCredentials> source =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey(PROVIDER, name),
                        LambdaCredentials::decode);
        AddressPolicy policy =
                endpoint.startsWith("http://")
                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                        : AddressPolicy.PUBLIC_HTTPS;
        return new LambdaClient(
                region,
                endpoint,
                limit,
                source,
                new ProviderHttpClient(timeout, policy),
                Clock.systemUTC());
    }

    /** Bind a function identity query. */
    public Query<GetFunctionInput, FunctionDetails> getFunction() {
        return new FunctionQueries.Get(this);
    }

    /** Bind a function page query. */
    public Query<ListFunctionsInput, FunctionPage> listFunctions() {
        return new FunctionQueries.ListPage(this);
    }

    /** Bind replacement of the complete function description. */
    public Mutation<UpdateFunctionDescriptionInput, FunctionDetails> updateFunctionDescription() {
        return new FunctionMutations.Update(this);
    }

    /** Bind deletion of the complete function. */
    public Mutation<DeleteFunctionInput, FunctionWriteResult> deleteFunction() {
        return new FunctionMutations.Delete(this);
    }

    Exchange send(Call call, String method, String path, byte[] body)
            throws IOException, InterruptedException {
        LambdaCredentials material;
        AwsCredentials identity;
        try {
            material = Objects.requireNonNull(credentials.resolve(call));
            identity = material.identity();
        } catch (IOException | RuntimeException invalid) {
            throw new CredentialFailure();
        }
        ProviderHttpRequest request = signedRequest(identity, method, endpoint + path, body);
        try (ProviderHttpResponse response = transport.send(request)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), clock.instant());
            byte[] bytes;
            try {
                bytes = response.readBoundedBody(byteLimit);
            } catch (BodyTooLargeException oversized) {
                return new Exchange(status, delay, null, FailureKind.RESPONSE_TOO_LARGE, material);
            } catch (IOException interrupted) {
                return new Exchange(status, delay, null, FailureKind.TRANSPORT, material);
            }
            if (material.appearsIn(new String(bytes, StandardCharsets.UTF_8)))
                throw new CredentialFailure();
            return new Exchange(status, delay, bytes, null, material);
        }
    }

    @SuppressWarnings("deprecation")
    private ProviderHttpRequest signedRequest(
            AwsCredentials identity, String method, String url, byte[] body) throws IOException {
        try {
            SdkHttpFullRequest.Builder aws =
                    SdkHttpFullRequest.builder()
                            .uri(URI.create(url))
                            .method(SdkHttpMethod.fromValue(method));
            ProviderHttpRequest.Builder request = ProviderHttpRequest.newBuilder(method, url);
            if (body != null) {
                aws.putHeader("Content-Type", "application/json")
                        .putHeader("Content-Length", Integer.toString(body.length));
                aws.contentStreamProvider(ContentStreamProvider.fromByteArrayUnsafe(body));
                request.header("Content-Type", "application/json").body(body);
            }
            SdkHttpFullRequest signed =
                    SIGNER.sign(
                            aws.build(),
                            Aws4SignerParams.builder()
                                    .awsCredentials(identity)
                                    .signingRegion(Region.of(region))
                                    .signingName("lambda")
                                    .signingClockOverride(clock)
                                    .build());
            for (String header :
                    new String[] {"Authorization", "X-Amz-Date", "X-Amz-Security-Token"})
                signed.firstMatchingHeader(header)
                        .ifPresent(value -> request.header(header, value));
            return request.build();
        } catch (RuntimeException signingFailed) {
            throw new IOException("Lambda request could not be signed");
        }
    }

    private static String text(JsonNode node) {
        if (node.isMissingNode()) return "";
        if (!node.isTextual()) throw new IllegalArgumentException("Invalid Lambda text setting");
        return node.asText();
    }

    private static String region(String requested) {
        String region = requested == null || requested.isEmpty() ? "us-east-1" : requested;
        if (!region.matches("[a-z]{2}(?:-gov)?-[a-z]+-[0-9]+"))
            throw new IllegalArgumentException("Invalid Lambda Region");
        return region;
    }

    private static String endpoint(String requested, String region) {
        String endpoint =
                requested == null || requested.isEmpty()
                        ? "https://lambda." + region + ".amazonaws.com"
                        : requested;
        return ProviderHttp.validateBaseUrl(endpoint).replaceAll("/+$", "");
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Lambda operation definition", invalid);
        }
    }

    private static JsonNode readDefinitions() {
        try (InputStream resource =
                LambdaClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/amazon/lambda/operation-definitions.json")) {
            return JSON.readTree(Objects.requireNonNull(resource));
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Lambda operation definitions", invalid);
        }
    }

    static final class CredentialFailure extends IOException {}

    static final class Exchange {
        final int status;
        final Duration delay;
        final byte[] body;
        final FailureKind bodyFailure;
        final LambdaCredentials credentials;

        Exchange(
                int status,
                Duration delay,
                byte[] body,
                FailureKind bodyFailure,
                LambdaCredentials credentials) {
            this.status = status;
            this.delay = delay;
            this.body = body;
            this.bodyFailure = bodyFailure;
            this.credentials = credentials;
        }
    }
}
