// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.providerhttp.ServerSentEventReader;
import io.superdurable.dexconnectors.sdk.textgen.ErrorOutcome;
import io.superdurable.dexconnectors.sdk.textgen.TextGenerationRequest;

import org.junit.jupiter.api.Test;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Paths;
import java.util.*;
import java.util.concurrent.*;

class ResponsesTest {
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void matchesGoRecordedRequestsAndDecodedResponses() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../../conformance/connectors/superdurable/llm/scenarios.json");
        int exchanges = 0;
        for (JsonNode scenario : JSON.readTree(Paths.get(fixture).toFile()).required("scenarios")) {
            JsonNode exchange = scenario.path("exchanges").path(0);
            if (!"/responses".equals(exchange.path("path").asText())) continue;
            JsonNode expected = exchange.required("requestBody");
            TextGenerationRequest input =
                    JSON.treeToValue(scenario.required("input"), TextGenerationRequest.class);
            assertEquals(
                    expected,
                    JSON.readTree(
                            JSON.writeValueAsBytes(
                                    ResponsesRequest.encode(
                                            input, expected.required("model").textValue()))),
                    scenario.get("name").asText());
            exchanges++;
            if (exchange.path("status").asInt() != 200) continue;
            ResponsesDecoder.Result result =
                    ResponsesDecoder.decodeBody(
                            exchange.required("body").textValue().getBytes(StandardCharsets.UTF_8));
            JsonNode output = scenario.required("expected").required("output");
            assertEquals(output.path("text").asText(""), result.text);
            assertEquals(output.path("servedModel").asText(""), result.servedModel);
            assertEquals(output.path("responseId").asText(""), result.responseId);
            assertEquals(
                    output.path("providerFinishReason").asText(""), result.providerFinishReason);
            assertEquals(
                    output.get("usage"),
                    JSON.readTree(JSON.writeValueAsBytes(result.usage.complete())));
        }
        assertEquals(13, exchanges);
    }

    @Test
    void snapshotRulesAndFineTunedSchemas() throws Exception {
        String raw =
                "{\"messages\":[{\"role\":\"user\",\"text\":\"x\"}],\"temperature\":0,\"structuredOutput\":{\"name\":\"out\",\"schema\":{\"type\":\"object\",\"properties\":{\"name\":{\"type\":\"string\",\"maxLength\":4,\"description\":\"Name\"}},\"required\":[\"name\"],\"additionalProperties\":false}}}";
        TextGenerationRequest plain = JSON.readValue(raw, TextGenerationRequest.class);
        assertThrows(
                IllegalArgumentException.class,
                () -> ResponsesRequest.encode(plain, "gpt-6-sol-2026-10-01"));
        TextGenerationRequest noReason =
                JSON.treeToValue(
                        ((com.fasterxml.jackson.databind.node.ObjectNode) JSON.readTree(raw))
                                .put("reasoningEffort", "none"),
                        TextGenerationRequest.class);
        assertTrue(ResponsesRequest.encode(noReason, "gpt-6-sol-2026-10-01").has("temperature"));
        assertEquals(
                "Name (maxLength: 4)",
                ResponsesRequest.encode(noReason, "ft:custom")
                        .at("/text/format/schema/properties/name/description")
                        .asText());
        assertThrows(
                IllegalArgumentException.class,
                () -> noReason.extractStructuredAnswer("{\"name\":\"abcde\"}"));
        assertFalse(
                ResponsesRequest.encode(
                                JSON.readValue(
                                        "{\"messages\":[{\"role\":\"user\",\"text\":\"x\"}]}",
                                        TextGenerationRequest.class),
                                "gpt-5.5-pro")
                        .has("stream"));
    }

    private ServerSentEventReader reader(String body, int total, int event) {
        return new ServerSentEventReader(
                new ByteArrayInputStream(body.getBytes(StandardCharsets.UTF_8)), total, event);
    }

    @Test
    void boundedStreamsAndTerminalEvents() throws Exception {
        String delta =
                "data: {\"type\":\"response.output_text.delta\",\"delta\":\"yellow\"}\r\n\r\n";
        String done =
                "data:"
                    + " {\"type\":\"response.completed\",\"response\":{\"id\":\"r\",\"status\":\"completed\"}}\n\n";
        List<String> parts = new ArrayList<>();
        assertEquals(
                "yellow",
                ResponsesDecoder.decodeStream(
                                reader(":ping\n\n" + delta + done, 2048, 512), parts::add)
                        .text);
        assertEquals(Collections.singletonList("yellow"), parts);
        assertThrows(
                EOFException.class,
                () ->
                        ResponsesDecoder.decodeStream(
                                reader(delta.trim(), 1024, 1024), s -> fail("incomplete SSE")));
        assertTrue(
                assertThrows(
                                ServerSentEventReader.SizeLimitException.class,
                                () ->
                                        ResponsesDecoder.decodeStream(
                                                reader(delta, 1, 512), parts::add))
                        .isStreamLimit);
        assertFalse(
                assertThrows(
                                ServerSentEventReader.SizeLimitException.class,
                                () ->
                                        ResponsesDecoder.decodeStream(
                                                reader(delta, 1024, 4), parts::add))
                        .isStreamLimit);
        String failed =
                "data:"
                    + " {\"type\":\"response.failed\",\"response\":{\"error\":{\"code\":\"server_error\",\"message\":\"private\"}}}\n\n";
        assertEquals(
                Collections.singletonList("server_error"),
                assertThrows(
                                ResponsesDecoder.ReportedException.class,
                                () ->
                                        ResponsesDecoder.decodeStream(
                                                reader(failed, 2048, 512), parts::add))
                        .errorTokens);
        assertThrows(
                IOException.class,
                () ->
                        ResponsesDecoder.decodeBody(
                                "{\"usage\":{\"input_tokens\":\"private\"}}"
                                        .getBytes(StandardCharsets.UTF_8)));
        String terminal =
                "data:"
                    + " {\"type\":\"response.completed\",\"response\":{\"output\":[{\"type\":\"reasoning\",\"content\":[{\"type\":\"output_text\",\"text\":\"hidden\"}]},{\"type\":\"message\",\"content\":[{\"type\":\"output_text\",\"text\":\"final\"},{\"type\":\"refusal\"}]}]}}\n\n";
        ResponsesDecoder.Result result =
                ResponsesDecoder.decodeStream(reader(delta + terminal, 2048, 512), parts::add);
        assertTrue(result.isRefusal);
        assertEquals("final", result.text);
    }

    @Test
    void readsLiveDeltasBeforeTheTerminalEvent() throws Exception {
        try (ServerSocket server = new ServerSocket(0, 1, InetAddress.getLoopbackAddress())) {
            BlockingQueue<String> text = new LinkedBlockingQueue<>();
            FutureTask<Void> provider =
                    new FutureTask<>(
                            () -> {
                                try (Socket socket = server.accept()) {
                                    OutputStream out = socket.getOutputStream();
                                    out.write(
                                            ": ping\r\nevent: progress\r\ndata: {\"type\":\"response.output_text.delta\",\r\ndata: \"delta\":\"first\"}\r\n\r\n"
                                                    .getBytes(StandardCharsets.UTF_8));
                                    out.flush();
                                    assertEquals("first", text.poll(3, TimeUnit.SECONDS));
                                    out.write(
                                            "data: {\"type\":\"response.completed\",\"response\":{\"status\":\"completed\"}}\n\n"
                                                    .getBytes(StandardCharsets.UTF_8));
                                }
                                return null;
                            });
            new Thread(provider, "responses-stream-test").start();
            try (Socket socket = new Socket(server.getInetAddress(), server.getLocalPort())) {
                socket.setSoTimeout(5000);
                assertEquals(
                        "first",
                        ResponsesDecoder.decodeStream(
                                        new ServerSentEventReader(
                                                socket.getInputStream(), 4096, 1024),
                                        text::add)
                                .text);
            } finally {
                provider.get(5, TimeUnit.SECONDS);
            }
        }
    }

    @Test
    void preservesStatusAndTokenPrecedence() {
        Object[][] cases = {
            {429, "insufficient_quota", "PROVIDER_REJECTED", "QUOTA_EXHAUSTED"},
            {429, "unknown", "RETRY", "RATE_LIMIT"},
            {503, "", "RETRY", "AVAILABILITY"},
            {501, "server_error", "PROVIDER_REJECTED", "PROVIDER_REJECTION"},
            {403, "misalignment_policy_violation", "BLOCKED", "PROVIDER_REJECTION"},
            {null, "server_error", "RETRY", "AVAILABILITY"},
            {null, "insufficient_quota", "INVALID_RESPONSE", "PROTOCOL"},
            {404, "", "PROVIDER_REJECTED", "NOT_FOUND"},
            {302, "", "INVALID_RESPONSE", "PROTOCOL"}
        };
        for (Object[] item : cases) {
            ErrorOutcome outcome =
                    ResponsesDecoder.classifyError(
                            (Integer) item[0], Collections.singletonList((String) item[1]));
            assertEquals(ErrorOutcome.Disposition.valueOf((String) item[2]), outcome.disposition);
            assertEquals(FailureKind.valueOf((String) item[3]), outcome.kind);
        }
    }

    @Test
    void countsFieldsAndBlankKeepalives() throws Exception {
        String wire =
                "event: ignored\nid: unused\n\nevent: first\nevent: last\ndata:\ndata:  two\n\n";
        ServerSentEventReader events = reader(wire, wire.length(), 256);
        ServerSentEventReader.Event event = events.readEvent();
        assertEquals("last", event.eventType);
        assertEquals("\n two", event.data);
        assertNull(events.readEvent());
        assertFalse(
                assertThrows(
                                ServerSentEventReader.SizeLimitException.class,
                                () -> reader("x:3\ny:4\ndata: a\n\n", 99, 12).readEvent())
                        .isStreamLimit);
        assertTrue(
                assertThrows(
                                ServerSentEventReader.SizeLimitException.class,
                                () -> reader("\n\n\n", 2, 8).readEvent())
                        .isStreamLimit);
    }
}
