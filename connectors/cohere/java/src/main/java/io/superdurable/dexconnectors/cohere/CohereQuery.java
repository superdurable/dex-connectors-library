// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cohere;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

abstract class CohereQuery<I, O> implements Query<I, O> {
    final CohereClient client;
    final String operation, branch;
    final O empty;
    final QueryDefinition definition;

    CohereQuery(CohereClient client, String operation, String branch, O empty) {
        this.client = client;
        this.operation = operation;
        this.branch = branch;
        this.empty = empty;
        definition = CohereClient.definition(operation, QueryDefinition.class);
    }

    public final QueryDefinition definition() {
        return definition;
    }

    abstract JsonNode payload(I input);

    abstract O decode(JsonNode root, I input);

    public final QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
        if (input == null) return failed("defect", FailureKind.VALIDATION, "input is required");
        JsonNode request = payload(input);
        if (request == null)
            return failed("defect", FailureKind.VALIDATION, "invalid Cohere query input");
        try {
            String token = client.resolveToken(call);
            byte[] body = CohereClient.JSON.writeValueAsBytes(request);
            try (ProviderHttpResponse response = client.send(token, "/v2/" + operation, body)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status == 409 || status >= 500) {
                    Duration delay =
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now());
                    return retry(
                            status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                            delay);
                }
                if (status != 200) {
                    FailureKind kind =
                            status == 401 || status == 498
                                    ? FailureKind.AUTHENTICATION
                                    : status == 403
                                            ? FailureKind.AUTHORIZATION
                                            : FailureKind.PROVIDER_REJECTION;
                    return failed("providerRejected", kind, "Cohere rejected the request");
                }
                byte[] bytes = response.readBoundedBody(client.byteLimit());
                try {
                    JsonNode root =
                            CohereClient.JSON.readTree(new String(bytes, StandardCharsets.UTF_8));
                    return QueryAttempt.branch(
                            branch, decode(record(root), input), Receipt.empty());
                } catch (IOException | IllegalArgumentException invalid) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "Cohere returned unusable JSON");
                }
            }
        } catch (CohereClient.CredentialFailure unavailable) {
            return failed("defect", FailureKind.AUTHENTICATION, unavailable.getMessage());
        } catch (BodyTooLargeException tooLarge) {
            return failed(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Cohere response exceeds the byte limit");
        } catch (IOException interrupted) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<O> failed(String target, FailureKind kind, String message) {
        return QueryAttempt.branch(
                target, empty, Receipt.empty(), new Failure(kind, "cohere", operation, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "cohere", operation, "Cohere temporarily unavailable"), delay);
    }

    static final class Chat extends CohereQuery<ChatInput, ChatOutput> {
        Chat(CohereClient client) {
            super(client, "chat", "answered", new ChatOutput("", "", ""));
        }

        JsonNode payload(ChatInput input) {
            if (blank(input.model)
                    || input.messages.isEmpty()
                    || input.messages.size() > 100
                    || input.maxTokens < 0) return null;
            for (ChatMessage message : input.messages) {
                if (message == null
                        || blank(message.content)
                        || !Arrays.asList("user", "system", "assistant").contains(message.role))
                    return null;
            }
            return CohereClient.JSON.valueToTree(input);
        }

        ChatOutput decode(JsonNode root, ChatInput input) {
            String id = text(field(root, "id")), reason = text(field(root, "finish_reason"));
            JsonNode message = record(field(root, "message"));
            if (id.isEmpty()
                    || reason.isEmpty()
                    || !"assistant".equals(text(field(message, "role")))) throw invalid();
            StringBuilder content = new StringBuilder();
            for (JsonNode part : array(field(message, "content"))) {
                JsonNode block = record(part);
                if (!"text".equals(text(field(block, "type")))) throw invalid();
                content.append(text(field(block, "text")));
            }
            if (content.length() == 0) throw invalid();
            return new ChatOutput(id, content.toString(), reason);
        }
    }

    static final class Embed extends CohereQuery<EmbedInput, EmbedOutput> {
        Embed(CohereClient client) {
            super(client, "embed", "embedded", new EmbedOutput("", Collections.emptyList()));
        }

        JsonNode payload(EmbedInput input) {
            if (blank(input.model)
                    || input.texts.isEmpty()
                    || input.texts.size() > 96
                    || input.texts.stream().anyMatch(CohereQuery::blank)
                    || !Arrays.asList(
                                    "search_document",
                                    "search_query",
                                    "classification",
                                    "clustering")
                            .contains(input.inputType)) return null;
            ObjectNode fields = CohereClient.JSON.valueToTree(input);
            fields.putArray("embedding_types").add("float");
            return fields;
        }

        EmbedOutput decode(JsonNode root, EmbedInput input) {
            String id = text(field(root, "id"));
            JsonNode matrix = array(field(record(field(root, "embeddings")), "float"));
            if (id.isEmpty() || matrix.size() != input.texts.size()) throw invalid();
            List<List<Double>> vectors = new ArrayList<>();
            for (JsonNode row : matrix) {
                if (array(row).size() == 0) throw invalid();
                List<Double> values = new ArrayList<>();
                for (JsonNode value : row) values.add(number(value));
                vectors.add(values);
            }
            return new EmbedOutput(id, vectors);
        }
    }

    static final class Rerank extends CohereQuery<RerankInput, RerankOutput> {
        Rerank(CohereClient client) {
            super(client, "rerank", "ranked", new RerankOutput(Collections.emptyList()));
        }

        JsonNode payload(RerankInput input) {
            if (blank(input.model)
                    || blank(input.query)
                    || input.documents.isEmpty()
                    || input.documents.size() > 1000
                    || input.topN < 0
                    || input.topN > input.documents.size()
                    || input.documents.stream().anyMatch(CohereQuery::blank)) return null;
            return CohereClient.JSON.valueToTree(input);
        }

        RerankOutput decode(JsonNode root, RerankInput input) {
            List<RankedDocument> results = new ArrayList<>();
            Set<Long> seen = new HashSet<>();
            for (JsonNode entry : array(field(root, "results"))) {
                JsonNode row = record(entry);
                JsonNode index = field(row, "index");
                long rank = 0;
                if (index != null && !index.isNull()) {
                    if (!index.isIntegralNumber() || !index.canConvertToLong()) throw invalid();
                    rank = index.longValue();
                }
                if (rank < 0 || rank >= input.documents.size() || !seen.add(rank)) throw invalid();
                results.add(new RankedDocument(rank, number(field(row, "relevance_score"))));
            }
            return new RerankOutput(results);
        }
    }

    private static boolean blank(String text) {
        return text == null
                || text.codePoints()
                        .allMatch(c -> c >= 9 && c <= 13 || c == 0x85 || Character.isSpaceChar(c));
    }

    private static JsonNode field(JsonNode record, String name) {
        JsonNode value = null;
        Iterator<Map.Entry<String, JsonNode>> fields = record.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            String folded = field.getKey().toLowerCase(Locale.ROOT).replace('ſ', 's');
            if (name.equals(folded)) value = field.getValue();
        }
        return value;
    }

    private static JsonNode record(JsonNode value) {
        if (value == null || value.isNull()) return CohereClient.JSON.createObjectNode();
        if (!value.isObject()) throw invalid();
        return value;
    }

    private static JsonNode array(JsonNode value) {
        if (value == null || !value.isArray()) throw invalid();
        return value;
    }

    private static String text(JsonNode value) {
        if (value == null || value.isNull()) return "";
        if (!value.isTextual()) throw invalid();
        return value.textValue();
    }

    private static double number(JsonNode value) {
        if (value == null || value.isNull()) return 0;
        if (!value.isNumber() || !Double.isFinite(value.doubleValue())) throw invalid();
        return value.doubleValue();
    }

    private static IllegalArgumentException invalid() {
        return new IllegalArgumentException("Invalid Cohere response fields");
    }
}
