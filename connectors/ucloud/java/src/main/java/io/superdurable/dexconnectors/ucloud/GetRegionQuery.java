// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.ucloud;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.*;
import java.util.*;

final class GetRegionQuery implements Query<GetRegionInput, GetRegionOutput> {
    private static final QueryDefinition DEFINITION =
            UCloudClient.definition("getRegion", QueryDefinition.class);
    private static final GetRegionOutput EMPTY = new GetRegionOutput(Collections.emptyList());
    private final UCloudClient client;

    GetRegionQuery(UCloudClient client) {
        this.client = Objects.requireNonNull(client);
    }

    @Override
    public QueryDefinition definition() {
        return DEFINITION;
    }

    @Override
    public QueryAttempt<GetRegionOutput> invoke(Call call, GetRegionInput input)
            throws InterruptedException {
        UCloudClient.Credentials credentials = client.resolve(call);
        if (credentials == null
                || !UCloudClient.validCredential(credentials.publicKey.reveal())
                || !UCloudClient.validCredential(credentials.privateKey.reveal()))
            return failed("defect", FailureKind.AUTHENTICATION, "Invalid connection credentials");
        try {
            String publicKey = credentials.publicKey.reveal();
            MessageDigest sha1;
            try {
                sha1 = MessageDigest.getInstance("SHA-1");
            } catch (NoSuchAlgorithmException unavailable) {
                throw new IllegalStateException(unavailable);
            }
            String signature =
                    hex(
                            sha1.digest(
                                    ("ActionGetRegionPublicKey"
                                                    + publicKey
                                                    + credentials.privateKey.reveal())
                                            .getBytes(StandardCharsets.UTF_8)));
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("POST", client.origin)
                            .header("Accept", "application/json")
                            .header("Content-Type", "application/json")
                            .body(
                                    UCloudClient.JSON.writeValueAsBytes(
                                            UCloudClient.JSON
                                                    .createObjectNode()
                                                    .put("Action", "GetRegion")
                                                    .put("PublicKey", publicKey)
                                                    .put("Signature", signature)))
                            .build();
            try (ProviderHttpResponse response = client.send(request)) {
                QueryAttempt<GetRegionOutput> failure = httpRetry(response);
                if (failure != null) return failure;
                if (response.getStatusCode() != 200) return rejected(response);
                byte[] body = response.readBoundedBody(client.byteLimit());
                RegionResponse.Envelope parsed;
                try {
                    parsed = RegionResponse.document(body, RegionResponse.Envelope::new);
                } catch (IOException malformed) {
                    return invalid();
                }
                if (!"GetRegionResponse".equals(parsed.action) || parsed.code == null)
                    return invalid();
                long code = parsed.code;
                if (code != 0)
                    return providerFailure(
                            code,
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now()));
                List<RegionInfo> regions = new ArrayList<>();
                for (RegionResponse.Row row : parsed.regions) {
                    if (row.id == null
                            || row.name.isEmpty()
                            || row.isDefault == null
                            || row.bits == null
                            || row.region.isEmpty()
                            || row.zone.isEmpty()) return invalid();
                    regions.add(
                            new RegionInfo(
                                    row.id,
                                    row.name,
                                    row.isDefault,
                                    row.bits,
                                    row.region,
                                    row.zone));
                }
                return QueryAttempt.branch("found", new GetRegionOutput(regions), Receipt.empty());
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

    private static String hex(byte[] bytes) {
        StringBuilder result = new StringBuilder(bytes.length * 2);
        for (byte value : bytes) {
            result.append(Character.forDigit((value & 255) >>> 4, 16))
                    .append(Character.forDigit(value & 15, 16));
        }
        return result.toString();
    }

    private static QueryAttempt<GetRegionOutput> httpRetry(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        if (status != 429 && status != 408 && status < 500) return null;
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        return retry(status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY, delay);
    }

    private static QueryAttempt<GetRegionOutput> rejected(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        return failed(
                "providerRejected",
                status == 401
                        ? FailureKind.AUTHENTICATION
                        : status == 403
                                ? FailureKind.AUTHORIZATION
                                : FailureKind.PROVIDER_REJECTION,
                "UCloud rejected the request");
    }

    private static QueryAttempt<GetRegionOutput> providerFailure(long code, Duration delay) {
        if (code == 110 || code == 130 || code == 150)
            return retry(FailureKind.AVAILABILITY, delay);
        if (code == 153) return retry(FailureKind.RATE_LIMIT, delay);
        FailureKind kind = FailureKind.PROVIDER_REJECTION;
        if (code == 170 || code == 171 || code == 172 || code == 174)
            kind = FailureKind.AUTHENTICATION;
        if (code == 293 || code == 294 || code == 295 || code == 299)
            kind = FailureKind.AUTHORIZATION;
        return failed("providerRejected", kind, "UCloud rejected GetRegion");
    }

    private static QueryAttempt<GetRegionOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
    }

    private static QueryAttempt<GetRegionOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "ucloud", "getRegion", "Provider temporarily unavailable"),
                delay);
    }

    private static QueryAttempt<GetRegionOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch, EMPTY, Receipt.empty(), new Failure(kind, "ucloud", "getRegion", message));
    }
}
