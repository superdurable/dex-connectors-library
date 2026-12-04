// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.textgen.*;

import java.io.*;
import java.util.Objects;

/**
 * The manifest generateText Query. Each validated Execute attempt resolves the current provider
 * key.
 */
public final class GenerateTextQuery
        implements Query<TextGenerationRequest, TextGenerationResponse> {
    private static final QueryDefinition DEFINITION = loadDefinition();
    private final GenerationConnection connection;
    private final CredentialProvider<SecretString> credentials;

    /** Bind the validated provider connection and its call-time credential source. */
    public GenerateTextQuery(
            GenerationConnection connection, CredentialProvider<SecretString> credentials) {
        this.connection = Objects.requireNonNull(connection);
        this.credentials = Objects.requireNonNull(credentials);
    }

    /**
     * Open a named llm connection in the loaded project and read its current API key on each
     * attempt.
     */
    public static GenerateTextQuery fromProject(LoadedProject project, String name) {
        ConnectionConfiguration entry =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                it ->
                                        "llm".equals(it.getConnectorId())
                                                && name.equals(it.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "LLM project connection missing"));
        if (!"llm".equals(entry.getProvider()))
            throw new IllegalArgumentException("LLM project connection provider differs");
        return new GenerateTextQuery(
                GenerationConnection.fromConfiguration(entry.getConfiguration()),
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("llm", name),
                        material -> {
                            if (material.size() != 1 || !material.path("api_key").isTextual())
                                throw new IllegalArgumentException("invalid LLM credential fields");
                            return new SecretString(material.get("api_key").textValue());
                        },
                        null));
    }

    @Override
    public QueryDefinition definition() {
        return DEFINITION;
    }

    @Override
    public QueryAttempt<TextGenerationResponse> invoke(Call call, TextGenerationRequest input)
            throws InterruptedException {
        Receipt.Builder receipt = Receipt.newBuilder().provider(connection.provider());
        if (call == null || call.getContext() == null)
            return new GenerationOutcome("", receipt.build())
                    .defect(FailureKind.LOCAL_DEFECT, "a Dex Step context is required");
        if (input == null)
            return new GenerationOutcome("", receipt.build())
                    .defect(FailureKind.VALIDATION, "a generation request is required");
        return connection.invokeWithCredential(
                input,
                () -> resolveKey(call),
                receipt.callId(call.getId()).observedAt(Rfc3339NanoTimestamp.now()).build(),
                call::writeText);
    }

    private String resolveKey(Call call) throws InterruptedException {
        try {
            SecretString key = credentials.resolve(call);
            return key == null ? null : key.reveal();
        } catch (IOException unavailable) {
            return null;
        }
    }

    private static QueryDefinition loadDefinition() {
        ObjectMapper json = new ObjectMapper();
        try (InputStream source =
                GenerateTextQuery.class.getResourceAsStream(
                        "/META-INF/dex-connectors/superdurable/llm/operation-definitions.json")) {
            return json.treeToValue(
                    json.readTree(Objects.requireNonNull(source)).required("generateText"),
                    QueryDefinition.class);
        } catch (IOException invalid) {
            throw new IllegalStateException("invalid LLM query definition", invalid);
        }
    }
}
