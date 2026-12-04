// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.quanshi;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.time.*;
import java.util.*;
import java.util.function.Supplier;

final class ListRoomsQuery implements Query<ListRoomsInput, ListRoomsOutput> {
    private static final QueryDefinition DEFINITION =
            QuanshiClient.definition("listRooms", QueryDefinition.class);
    private static final ListRoomsOutput EMPTY = new ListRoomsOutput(Collections.emptyList());
    private final QuanshiClient client;

    private static final SecureRandom RANDOM = new SecureRandom();
    private final Clock clock;
    private final Supplier<byte[]> nonce;

    ListRoomsQuery(QuanshiClient client) {
        this(
                client,
                Clock.systemUTC(),
                () -> {
                    byte[] bytes = new byte[16];
                    RANDOM.nextBytes(bytes);
                    return bytes;
                });
    }

    ListRoomsQuery(QuanshiClient client, Clock clock, Supplier<byte[]> nonce) {
        this.clock = clock;
        this.nonce = nonce;
        this.client = Objects.requireNonNull(client);
    }

    @Override
    public QueryDefinition definition() {
        return DEFINITION;
    }

    @Override
    public QueryAttempt<ListRoomsOutput> invoke(Call call, ListRoomsInput input)
            throws InterruptedException {
        QuanshiClient.Credentials credentials = client.resolve(call);
        if (credentials == null
                || !QuanshiClient.validCredential(credentials.appId.reveal())
                || !QuanshiClient.validCredential(credentials.appSecret.reveal()))
            return failed("defect", FailureKind.AUTHENTICATION, "Invalid connection credentials");
        try {
            String nonceText = hex(nonce.get());
            String timestamp = Long.toString(clock.millis());
            MessageDigest sha1;
            try {
                sha1 = MessageDigest.getInstance("SHA-1");
            } catch (NoSuchAlgorithmException missing) {
                throw new IllegalStateException(missing);
            }
            String checksum =
                    hex(
                            sha1.digest(
                                    (credentials.appSecret.reveal() + nonceText + timestamp)
                                            .getBytes(StandardCharsets.UTF_8)));
            ProviderHttpRequest tokenRequest =
                    ProviderHttpRequest.newBuilder(
                                    "POST", client.origin + "/eventopenapi/token/v2/create")
                            .header("Accept", "application/json")
                            .header("Content-Type", "application/json")
                            .header("Appid", credentials.appId.reveal())
                            .header("Nonce", nonceText)
                            .header("Curtime", timestamp)
                            .header("Checksum", checksum)
                            .body("{}".getBytes(StandardCharsets.UTF_8))
                            .build();
            RoomResponse.TokenEnvelope auth;
            try (ProviderHttpResponse response = client.send(tokenRequest)) {
                QueryAttempt<ListRoomsOutput> failure = httpRetry(response);
                if (failure != null) return failure;
                byte[] body = response.readBoundedBody(client.byteLimit());
                if (response.getStatusCode() != 200) return rejected(response);
                try {
                    auth = RoomResponse.document(body, RoomResponse.TokenEnvelope::new);
                } catch (IOException malformed) {
                    return invalid();
                }
                if (auth.code == null) return invalid();
                if (auth.code != 200) return providerFailure(auth.code);
                if (auth.data == null
                        || !QuanshiClient.validCredential(auth.data.token)
                        || auth.data.userId <= 0) return invalid();
            }
            ProviderHttpRequest lookup =
                    ProviderHttpRequest.newBuilder("POST", client.origin + "/confopenapi/room/list")
                            .header("Accept", "application/json")
                            .header("Content-Type", "application/json")
                            .header("Token", auth.data.token)
                            .body(
                                    QuanshiClient.JSON.writeValueAsBytes(
                                            QuanshiClient.JSON
                                                    .createObjectNode()
                                                    .put("userId", auth.data.userId)))
                            .build();
            try (ProviderHttpResponse response = client.send(lookup)) {
                QueryAttempt<ListRoomsOutput> failure = httpRetry(response);
                if (failure != null) return failure;
                byte[] body = response.readBoundedBody(client.byteLimit());
                if (response.getStatusCode() != 200) return rejected(response);
                RoomResponse.RoomEnvelope list;
                try {
                    list = RoomResponse.document(body, RoomResponse.RoomEnvelope::new);
                } catch (IOException malformed) {
                    return invalid();
                }
                if (list.status == null) return invalid();
                if (list.status != 0) return providerFailure(list.status);
                if (list.result == null
                        || list.result.rooms == null
                        || list.result.rooms.size() > 1000) return invalid();
                List<RoomSummary> rooms = new ArrayList<>(list.result.rooms.size());
                for (RoomResponse.Room room : list.result.rooms) {
                    if (room.id <= 0
                            || room.name.isEmpty()
                            || room.name.getBytes(StandardCharsets.UTF_8).length > 512
                            || room.capacity < 0
                            || room.status == null
                            || room.name.contains(credentials.appId.reveal())
                            || room.name.contains(credentials.appSecret.reveal())
                            || room.name.contains(auth.data.token)) return invalid();
                    rooms.add(new RoomSummary(room.id, room.name, room.capacity, room.status));
                }
                return QueryAttempt.branch("listed", new ListRoomsOutput(rooms), Receipt.empty());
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

    private static QueryAttempt<ListRoomsOutput> httpRetry(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        if (status != 429 && status != 408 && status < 500) return null;
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        return retry(status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY, delay);
    }

    private static QueryAttempt<ListRoomsOutput> rejected(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        return failed(
                "providerRejected",
                status == 401
                        ? FailureKind.AUTHENTICATION
                        : status == 403
                                ? FailureKind.AUTHORIZATION
                                : FailureKind.PROVIDER_REJECTION,
                "Quanshi rejected the request");
    }

    private static QueryAttempt<ListRoomsOutput> providerFailure(long code) {
        return failed(
                "providerRejected",
                code == 9004
                        ? FailureKind.AUTHENTICATION
                        : code == 9020 ? FailureKind.AUTHORIZATION : FailureKind.PROVIDER_REJECTION,
                "Quanshi rejected the request");
    }

    private static QueryAttempt<ListRoomsOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
    }

    private static QueryAttempt<ListRoomsOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "quanshi", "listRooms", "Provider temporarily unavailable"),
                delay);
    }

    private static QueryAttempt<ListRoomsOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch, EMPTY, Receipt.empty(), new Failure(kind, "quanshi", "listRooms", message));
    }
}
