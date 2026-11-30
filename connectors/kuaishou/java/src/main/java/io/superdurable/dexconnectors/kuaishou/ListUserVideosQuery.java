// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaishou;

import com.fasterxml.jackson.core.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;

final class ListUserVideosQuery implements Query<ListUserVideosInput, UserVideosPage> {
    private final KuaishouClient client;
    private static final UserVideosPage EMPTY = new UserVideosPage(Collections.emptyList(), "");
    private final QueryDefinition definition =
            KuaishouClient.definition("listUserVideos", QueryDefinition.class);

    ListUserVideosQuery(KuaishouClient client) {
        this.client = client;
        definition.validate();
    }

    public final QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<UserVideosPage> invoke(Call call, ListUserVideosInput input)
            throws InterruptedException {
        if (input == null || (!input.cursor.isEmpty() && !KuaishouClient.opaque(input.cursor, 128)))
            return failed("defect", FailureKind.VALIDATION, "Kuaishou cursor is invalid");
        try {
            KuaishouClient.Credentials credentials = client.resolveCredentials(call);
            try (ProviderHttpResponse response = client.send(credentials, input.cursor)) {
                int status = response.getStatusCode();
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now());
                if (status == 429 || status == 408 || status >= 500) {
                    return status == 429
                            ? retry(
                                    FailureKind.RATE_LIMIT,
                                    "Kuaishou rate limited the request",
                                    delay)
                            : retry(
                                    FailureKind.AVAILABILITY,
                                    "Kuaishou application API is temporarily unavailable",
                                    delay);
                }
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "Kuaishou response exceeded the configured limit");
                } catch (IOException e) {
                    return retry(
                            FailureKind.TRANSPORT,
                            "Kuaishou response was interrupted",
                            Duration.ZERO);
                }
                if (status != 200) {
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "Kuaishou rejected application query with HTTP " + status);
                }
                try {
                    return decode(body);
                } catch (IOException | IllegalArgumentException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "Kuaishou returned invalid application data");
                }
            }
        } catch (KuaishouClient.CredentialFailure missing) {
            return failed("defect", FailureKind.AUTHENTICATION, missing.getMessage());
        } catch (IOException interrupted) {
            return retry(FailureKind.TRANSPORT, "Kuaishou list query failed", Duration.ZERO);
        }
    }

    private QueryAttempt<UserVideosPage> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                EMPTY,
                Receipt.empty(),
                new Failure(kind, "kuaishou", "listUserVideos", message));
    }

    private QueryAttempt<UserVideosPage> retry(FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "kuaishou", "listUserVideos", message), delay);
    }

    private QueryAttempt<UserVideosPage> decode(byte[] body) throws IOException {
        String json =
                java.nio.charset.StandardCharsets.UTF_8
                        .newDecoder()
                        .decode(java.nio.ByteBuffer.wrap(body))
                        .toString();
        Long result = null;
        List<VideoFields> items = new ArrayList<>();
        int length = -1;
        try (JsonParser parser = KuaishouClient.JSON.getFactory().createParser(json)) {
            if (parser.nextToken() != JsonToken.START_OBJECT)
                throw new IOException("Expected video page");
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String field = parser.currentName().replace('ſ', 's').toLowerCase(Locale.ROOT);
                JsonToken value = parser.nextToken();
                if (field.equals("result")) {
                    result = value == JsonToken.VALUE_NULL ? null : integer(parser);
                } else if (field.equals("video_list")) {
                    if (value == JsonToken.VALUE_NULL) {
                        items.clear();
                        length = -1;
                    } else length = readVideos(parser, items);
                } else parser.skipChildren();
            }
            if (parser.currentToken() != JsonToken.END_OBJECT
                    || parser.nextToken() != null
                    || result == null) throw new IOException("Invalid video page");
        }
        if (result != 1)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "Kuaishou rejected the list query");
        if (length < 0 || length > client.pageSize())
            throw new IOException("Invalid video page size");
        List<UserVideo> videos = new ArrayList<>();
        String cursor = "";
        for (VideoFields item : items.subList(0, length)) {
            if (!KuaishouClient.opaque(item.photoID, 128)
                    || item.createdAtMilliseconds < 0
                    || item.likeCount < 0
                    || item.commentCount < 0
                    || item.viewCount < 0) throw new IOException("Invalid video metadata");
            videos.add(
                    new UserVideo(
                            item.photoID,
                            item.caption,
                            item.createdAtMilliseconds,
                            item.likeCount,
                            item.commentCount,
                            item.viewCount,
                            item.pending));
            cursor = item.photoID;
        }
        return QueryAttempt.branch(
                "listed", new UserVideosPage(videos, cursor), Receipt.empty(), null);
    }

    private static int readVideos(JsonParser parser, List<VideoFields> videos) throws IOException {
        if (parser.currentToken() != JsonToken.START_ARRAY)
            throw new IOException("Expected a video list");
        int index = 0;
        while (parser.nextToken() != JsonToken.END_ARRAY) {
            if (index == videos.size()) videos.add(new VideoFields());
            VideoFields video = videos.get(index++);
            if (parser.currentToken() == JsonToken.VALUE_NULL) continue;
            if (parser.currentToken() != JsonToken.START_OBJECT)
                throw new IOException("Expected video metadata");
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String field = parser.currentName().replace('ſ', 's').toLowerCase(Locale.ROOT);
                if (parser.nextToken() == JsonToken.VALUE_NULL) continue;
                switch (field) {
                    case "photo_id":
                        video.photoID = string(parser);
                        break;
                    case "caption":
                        video.caption = string(parser);
                        break;
                    case "create_time":
                        video.createdAtMilliseconds = integer(parser);
                        break;
                    case "like_count":
                        video.likeCount = integer(parser);
                        break;
                    case "comment_count":
                        video.commentCount = integer(parser);
                        break;
                    case "view_count":
                        video.viewCount = integer(parser);
                        break;
                    case "pending":
                        video.pending = parser.getBooleanValue();
                        break;
                    default:
                        parser.skipChildren();
                }
            }
            if (parser.currentToken() != JsonToken.END_OBJECT)
                throw new IOException("Expected end of video metadata");
        }
        if (index == 0) videos.clear();
        return index;
    }

    private static long integer(JsonParser parser) throws IOException {
        if (parser.currentToken() != JsonToken.VALUE_NUMBER_INT)
            throw new IOException("Expected integer");
        return parser.getLongValue();
    }

    private static String string(JsonParser parser) throws IOException {
        if (parser.currentToken() != JsonToken.VALUE_STRING)
            throw new IOException("Expected string");
        String value = parser.getText();
        StringBuilder text = new StringBuilder(value.length());
        value.codePoints()
                .forEach(cp -> text.appendCodePoint(cp >= 0xd800 && cp <= 0xdfff ? 0xfffd : cp));
        return text.toString();
    }

    private static final class VideoFields {
        String photoID = "", caption = "";
        long createdAtMilliseconds, likeCount, commentCount, viewCount;
        boolean pending;
    }
}
