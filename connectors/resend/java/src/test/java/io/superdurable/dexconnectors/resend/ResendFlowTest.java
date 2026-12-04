// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;
import com.sun.net.httpserver.HttpServer;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.AccountReadsModels.*;
import io.superdurable.dexconnectors.resend.AutomationsModels.*;
import io.superdurable.dexconnectors.resend.BroadcastRecipientModels.*;
import io.superdurable.dexconnectors.resend.ContactPropertyModels.*;
import io.superdurable.dexconnectors.resend.ContactsModels.*;
import io.superdurable.dexconnectors.resend.EmailDeliveryModels.*;
import io.superdurable.dexconnectors.resend.EmailReadsModels.*;
import io.superdurable.dexconnectors.resend.EventModels.*;
import io.superdurable.dexconnectors.resend.InboxMessageModels.*;
import io.superdurable.dexconnectors.resend.InboxMessageWriteModels.*;
import io.superdurable.dexconnectors.resend.InboxesModels.*;
import io.superdurable.dexconnectors.resend.LimitedWriteModels.*;
import io.superdurable.dexconnectors.resend.ReportingModels.*;
import io.superdurable.dexconnectors.resend.ResendModels.*;
import io.superdurable.dexconnectors.resend.ResourceActionModels.*;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;
import io.superdurable.dexconnectors.resend.TemplatesModels.*;
import io.superdurable.dexconnectors.resend.ThreadModels.*;
import io.superdurable.dexconnectors.resend.WebhooksModels.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;

@Tag("dex-dev")
class ResendFlowTest {
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void readsRetryAndReturnProjectedRecords(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/resend/scenarios.json");
        Queue<JsonNode> paginatedExchanges = new java.util.concurrent.ConcurrentLinkedQueue<>();
        Map<String, JsonNode> cases = new HashMap<>();
        Map<String, JsonNode> replies = new HashMap<>();
        for (JsonNode row : JSON.readTree(Paths.get(fixture).toFile()).get("scenarios")) {
            String op = row.get("operation").asText();
            if (row.get("name").asText().equals(op + "-restart-paginated-lookup"))
                cases.put(op + "-paginated", row);
            if (row.get("name").asText().equals(op + "-success")) {
                cases.putIfAbsent(op, row);
            } else if (row.get("name").asText().equals(op + "-workerUpdate")) {
                cases.put(op, row);
            }
        }
        Map<String, String> deliveryKeys = new ConcurrentHashMap<>();
        Map<String, Integer> attempts = new ConcurrentHashMap<>();
        try (java.io.InputStream manifest =
                getClass()
                        .getResourceAsStream(
                                "/META-INF/dex-connectors/resend/dex-connector.json")) {
            for (JsonNode factory : JSON.readTree(manifest).get("factories")) {
                JsonNode exchange =
                        cases.get(factory.get("operationId").asText()).get("exchanges").get(0);
                Map<String, List<String>> params = new TreeMap<>();
                exchange.path("query")
                        .fields()
                        .forEachRemaining(entry -> {
                            List<String> values = new ArrayList<>();
                            entry.getValue().forEach(value -> values.add(value.asText()));
                            params.put(entry.getKey(), values);
                        });
                replies.put(
                        exchange.get("method").asText()
                                + " "
                                + exchange.get("path").asText()
                                + "?"
                                + params,
                        exchange);
            }
        }
        java.util.concurrent.atomic.AtomicInteger cappedRequests =
                new java.util.concurrent.atomic.AtomicInteger();
        List<String> recoveryRequests = Collections.synchronizedList(new ArrayList<>());
        HttpServer provider = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        provider.createContext(
                "/",
                exchange -> {
                    try {
                        String path =
                                exchange.getRequestMethod()
                                        + " "
                                        + requestKey(exchange.getRequestURI());
                        JsonNode expected = paginatedExchanges.poll();
                        if (expected != null) {
                            Map<String, List<String>> query = new TreeMap<>();
                            expected.path("query")
                                    .fields()
                                    .forEachRemaining(entry -> {
                                        List<String> values = new ArrayList<>();
                                        entry.getValue()
                                                .forEach(value -> values.add(value.asText()));
                                        query.put(entry.getKey(), values);
                                    });
                            assertEquals(
                                    expected.get("method").asText()
                                            + " "
                                            + expected.get("path").asText()
                                            + "?"
                                            + query,
                                    path);
                            assertEquals(
                                    "Bearer test-secret-token",
                                    exchange.getRequestHeaders().getFirst("Authorization"));
                            assertNull(exchange.getRequestHeaders().getFirst("Idempotency-Key"));
                            if (expected.has("requestBody"))
                                assertEquals(
                                        expected.get("requestBody"),
                                        JSON.readTree(exchange.getRequestBody()));
                            else assertEquals(-1, exchange.getRequestBody().read());
                            byte[] body =
                                    expected.get("body").asText().getBytes(StandardCharsets.UTF_8);
                            exchange.sendResponseHeaders(
                                    expected.get("status").asInt(), body.length);
                            exchange.getResponseBody().write(body);
                            return;
                        }
                        if (exchange.getRequestURI()
                                .getPath()
                                .startsWith("/broadcasts/recovery-broadcast")) {
                            recoveryRequests.add(path);
                            assertEquals(
                                    "Bearer test-secret-token",
                                    exchange.getRequestHeaders().getFirst("Authorization"));
                            assertNull(exchange.getRequestHeaders().getFirst("Idempotency-Key"));
                            assertEquals(-1, exchange.getRequestBody().read());
                            int requestNumber = recoveryRequests.size();
                            int status = requestNumber == 1 ? 500 : requestNumber == 2 ? 503 : 200;
                            byte[] body =
                                    "{\"id\":\"recovery-broadcast\",\"status\":\"draft\"}"
                                            .getBytes(StandardCharsets.UTF_8);
                            exchange.sendResponseHeaders(status, body.length);
                            exchange.getResponseBody().write(body);
                            return;
                        }
                        if ("POST /templates/capped-template/duplicate?{}".equals(path)) {
                            assertEquals(
                                    "Bearer test-secret-token",
                                    exchange.getRequestHeaders().getFirst("Authorization"));
                            assertNull(exchange.getRequestHeaders().getFirst("Idempotency-Key"));
                            exchange.sendResponseHeaders(
                                    cappedRequests.incrementAndGet() == 1 ? 503 : 500, -1);
                            return;
                        }
                        JsonNode reply = replies.get(path);
                        if (reply == null
                                || !"Bearer test-secret-token"
                                        .equals(
                                                exchange.getRequestHeaders()
                                                        .getFirst("Authorization"))) {
                            exchange.sendResponseHeaders(400, -1);
                            return;
                        }
                        if (reply.has("requestBody")
                                && !reply.get("requestBody")
                                        .equals(JSON.readTree(exchange.getRequestBody()))) {
                            byte[] rejected =
                                    "{\"name\":\"unexpected_request_body\"}"
                                            .getBytes(StandardCharsets.UTF_8);
                            exchange.sendResponseHeaders(422, rejected.length);
                            exchange.getResponseBody().write(rejected);
                            return;
                        }
                        String key = exchange.getRequestHeaders().getFirst("Idempotency-Key");
                        if ("derived".equals(reply.path("keyMode").asText())) {
                            if (key == null
                                    || key.isEmpty()
                                    || key.length() > 256
                                    || !key.equals(
                                            deliveryKeys.computeIfAbsent(path, ignored -> key))) {
                                exchange.sendResponseHeaders(422, -1);
                                return;
                            }
                        } else if (key != null) {
                            exchange.sendResponseHeaders(422, -1);
                            return;
                        }
                        byte[] body = reply.get("body").asText().getBytes(StandardCharsets.UTF_8);
                        exchange.sendResponseHeaders(
                                attempts.merge(path, 1, Integer::sum) == 1 ? 503 : 200,
                                body.length);
                        exchange.getResponseBody().write(body);
                    } finally {
                        exchange.close();
                    }
                });
        provider.start();
        try {
            ResendClient client =
                    ResendClient.fromProject(
                            exampleProject("http://127.0.0.1:" + provider.getAddress().getPort()),
                            "resend");
            java.util.List<Flow<?>> flows = ResendWorker.flows(client);
            Registry registry = new Registry(flows);
            Map<Class<?>, Flow<?>> byType = new HashMap<>();
            for (Flow<?> flow : flows) byType.put(flow.getClass(), flow);
            try (BlobCache cache =
                            BlobCache.open(new BlobCacheConfig(directory.toString(), 16L << 20));
                    Client dex = new Client(registry, cache, new ClientOptions(address))) {
                FutureTask<Void> serving;
                try (Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
                    serving =
                            new FutureTask<>(() -> {
                                worker.start();
                                return null;
                            });
                    new Thread(serving, "resend-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(30));
                    verify(
                            dex,
                            GetEmailFlow.class.cast(byType.get(GetEmailFlow.class)),
                            cases.get("getEmail"),
                            GetEmailInput.class,
                            Email.class);
                    verify(
                            dex,
                            ListEmailsFlow.class.cast(byType.get(ListEmailsFlow.class)),
                            cases.get("listEmails"),
                            ListEmailsInput.class,
                            EmailPage.class);
                    verify(
                            dex,
                            GetContactFlow.class.cast(byType.get(GetContactFlow.class)),
                            cases.get("getContact"),
                            GetContactInput.class,
                            Contact.class);
                    verify(
                            dex,
                            ListContactsFlow.class.cast(byType.get(ListContactsFlow.class)),
                            cases.get("listContacts"),
                            ListContactsInput.class,
                            ContactPage.class);
                    verify(
                            dex,
                            GetDomainFlow.class.cast(byType.get(GetDomainFlow.class)),
                            cases.get("getDomain"),
                            GetDomainInput.class,
                            Domain.class);
                    verify(
                            dex,
                            ListDomainsFlow.class.cast(byType.get(ListDomainsFlow.class)),
                            cases.get("listDomains"),
                            ListDomainsInput.class,
                            DomainPage.class);
                    verify(
                            dex,
                            GetSegmentFlow.class.cast(byType.get(GetSegmentFlow.class)),
                            cases.get("getSegment"),
                            GetSegmentInput.class,
                            Segment.class);
                    verify(
                            dex,
                            ListSegmentsFlow.class.cast(byType.get(ListSegmentsFlow.class)),
                            cases.get("listSegments"),
                            ListSegmentsInput.class,
                            SegmentPage.class);
                    verify(
                            dex,
                            GetTopicFlow.class.cast(byType.get(GetTopicFlow.class)),
                            cases.get("getTopic"),
                            GetTopicInput.class,
                            Topic.class);
                    verify(
                            dex,
                            ListTopicsFlow.class.cast(byType.get(ListTopicsFlow.class)),
                            cases.get("listTopics"),
                            ListTopicsInput.class,
                            TopicPage.class);
                    verify(
                            dex,
                            GetBroadcastFlow.class.cast(byType.get(GetBroadcastFlow.class)),
                            cases.get("getBroadcast"),
                            GetBroadcastInput.class,
                            Broadcast.class);
                    verify(
                            dex,
                            ListBroadcastsFlow.class.cast(byType.get(ListBroadcastsFlow.class)),
                            cases.get("listBroadcasts"),
                            ListBroadcastsInput.class,
                            BroadcastPage.class);
                    verify(
                            dex,
                            GetTemplateFlow.class.cast(byType.get(GetTemplateFlow.class)),
                            cases.get("getTemplate"),
                            GetTemplateInput.class,
                            Template.class);
                    verify(
                            dex,
                            ListTemplatesFlow.class.cast(byType.get(ListTemplatesFlow.class)),
                            cases.get("listTemplates"),
                            ListTemplatesInput.class,
                            TemplatePage.class);
                    verify(
                            dex,
                            GetWebhookFlow.class.cast(byType.get(GetWebhookFlow.class)),
                            cases.get("getWebhook"),
                            GetWebhookInput.class,
                            Webhook.class);
                    verify(
                            dex,
                            ListWebhooksFlow.class.cast(byType.get(ListWebhooksFlow.class)),
                            cases.get("listWebhooks"),
                            ListWebhooksInput.class,
                            WebhookPage.class);
                    verify(
                            dex,
                            GetWebhookEventFlow.class.cast(byType.get(GetWebhookEventFlow.class)),
                            cases.get("getWebhookEvent"),
                            GetWebhookEventInput.class,
                            WebhookEvent.class);
                    verify(
                            dex,
                            ListWebhookEventsFlow.class.cast(
                                    byType.get(ListWebhookEventsFlow.class)),
                            cases.get("listWebhookEvents"),
                            ListWebhookEventsInput.class,
                            WebhookEventPage.class);
                    verify(
                            dex,
                            ListWebhookEventAttemptsFlow.class.cast(
                                    byType.get(ListWebhookEventAttemptsFlow.class)),
                            cases.get("listWebhookEventAttempts"),
                            ListWebhookEventAttemptsInput.class,
                            WebhookEventAttemptPage.class);
                    verify(
                            dex,
                            GetInboxFlow.class.cast(byType.get(GetInboxFlow.class)),
                            cases.get("getInbox"),
                            GetInboxInput.class,
                            Inbox.class);
                    verify(
                            dex,
                            ListInboxesFlow.class.cast(byType.get(ListInboxesFlow.class)),
                            cases.get("listInboxes"),
                            ListInboxesInput.class,
                            InboxPage.class);
                    verify(
                            dex,
                            GetInboxThreadFlow.class.cast(byType.get(GetInboxThreadFlow.class)),
                            cases.get("getInboxThread"),
                            GetInboxThreadInput.class,
                            InboxThreadReference.class);
                    verify(
                            dex,
                            ListInboxLabelsFlow.class.cast(byType.get(ListInboxLabelsFlow.class)),
                            cases.get("listInboxLabels"),
                            ListInboxLabelsInput.class,
                            InboxLabelList.class);
                    verify(
                            dex,
                            GetInboxAgentFlow.class.cast(byType.get(GetInboxAgentFlow.class)),
                            cases.get("getInboxAgent"),
                            GetInboxAgentInput.class,
                            InboxAgentSettings.class);
                    verify(
                            dex,
                            GetAutomationFlow.class.cast(byType.get(GetAutomationFlow.class)),
                            cases.get("getAutomation"),
                            GetAutomationInput.class,
                            Automation.class);
                    verify(
                            dex,
                            ListAutomationsFlow.class.cast(byType.get(ListAutomationsFlow.class)),
                            cases.get("listAutomations"),
                            ListAutomationsInput.class,
                            AutomationPage.class);
                    verify(
                            dex,
                            GetAutomationRunFlow.class.cast(byType.get(GetAutomationRunFlow.class)),
                            cases.get("getAutomationRun"),
                            GetAutomationRunInput.class,
                            AutomationRun.class);
                    verify(
                            dex,
                            ListAutomationRunsFlow.class.cast(
                                    byType.get(ListAutomationRunsFlow.class)),
                            cases.get("listAutomationRuns"),
                            ListAutomationRunsInput.class,
                            AutomationRunPage.class);
                    verify(
                            dex,
                            GetContactImportFlow.class.cast(byType.get(GetContactImportFlow.class)),
                            cases.get("getContactImport"),
                            GetContactImportInput.class,
                            ContactImport.class);
                    verify(
                            dex,
                            ListContactImportsFlow.class.cast(
                                    byType.get(ListContactImportsFlow.class)),
                            cases.get("listContactImports"),
                            ListContactImportsInput.class,
                            ContactImportPage.class);
                    verify(
                            dex,
                            ListContactSegmentsFlow.class.cast(
                                    byType.get(ListContactSegmentsFlow.class)),
                            cases.get("listContactSegments"),
                            ListContactSegmentsInput.class,
                            SegmentPage.class);
                    verify(
                            dex,
                            ListSegmentContactsFlow.class.cast(
                                    byType.get(ListSegmentContactsFlow.class)),
                            cases.get("listSegmentContacts"),
                            ListSegmentContactsInput.class,
                            ContactPage.class);
                    verify(
                            dex,
                            GetContactTopicsFlow.class.cast(byType.get(GetContactTopicsFlow.class)),
                            cases.get("getContactTopics"),
                            GetContactTopicsInput.class,
                            ContactTopicPage.class);
                    verify(
                            dex,
                            GetSuppressionFlow.class.cast(byType.get(GetSuppressionFlow.class)),
                            cases.get("getSuppression"),
                            GetSuppressionInput.class,
                            Suppression.class);
                    verify(
                            dex,
                            ListSuppressionsFlow.class.cast(byType.get(ListSuppressionsFlow.class)),
                            cases.get("listSuppressions"),
                            ListSuppressionsInput.class,
                            SuppressionPage.class);
                    verify(
                            dex,
                            GetReceivedEmailFlow.class.cast(byType.get(GetReceivedEmailFlow.class)),
                            cases.get("getReceivedEmail"),
                            GetReceivedEmailInput.class,
                            ReceivedEmail.class);
                    verify(
                            dex,
                            ListReceivedEmailsFlow.class.cast(
                                    byType.get(ListReceivedEmailsFlow.class)),
                            cases.get("listReceivedEmails"),
                            ListReceivedEmailsInput.class,
                            ReceivedEmailPage.class);
                    verify(
                            dex,
                            GetEmailAttachmentFlow.class.cast(
                                    byType.get(GetEmailAttachmentFlow.class)),
                            cases.get("getEmailAttachment"),
                            GetEmailAttachmentInput.class,
                            EmailAttachment.class);
                    verify(
                            dex,
                            ListEmailAttachmentsFlow.class.cast(
                                    byType.get(ListEmailAttachmentsFlow.class)),
                            cases.get("listEmailAttachments"),
                            ListEmailAttachmentsInput.class,
                            EmailAttachmentPage.class);
                    verify(
                            dex,
                            GetReceivedEmailAttachmentFlow.class.cast(
                                    byType.get(GetReceivedEmailAttachmentFlow.class)),
                            cases.get("getReceivedEmailAttachment"),
                            GetReceivedEmailAttachmentInput.class,
                            EmailAttachment.class);
                    verify(
                            dex,
                            ListReceivedEmailAttachmentsFlow.class.cast(
                                    byType.get(ListReceivedEmailAttachmentsFlow.class)),
                            cases.get("listReceivedEmailAttachments"),
                            ListReceivedEmailAttachmentsInput.class,
                            EmailAttachmentPage.class);
                    verify(
                            dex,
                            GetDomainClaimFlow.class.cast(byType.get(GetDomainClaimFlow.class)),
                            cases.get("getDomainClaim"),
                            GetDomainClaimInput.class,
                            DomainClaim.class);
                    verify(
                            dex,
                            ListInboxThreadsFlow.class.cast(byType.get(ListInboxThreadsFlow.class)),
                            cases.get("listInboxThreads"),
                            ListInboxThreadsInput.class,
                            InboxThreadPage.class);
                    verify(
                            dex,
                            SearchInboxThreadsFlow.class.cast(
                                    byType.get(SearchInboxThreadsFlow.class)),
                            cases.get("searchInboxThreads"),
                            SearchInboxThreadsInput.class,
                            InboxThreadPage.class);
                    verify(
                            dex,
                            ListInboxThreadEmailsFlow.class.cast(
                                    byType.get(ListInboxThreadEmailsFlow.class)),
                            cases.get("listInboxThreadEmails"),
                            ListInboxThreadEmailsInput.class,
                            InboxThreadEmailPage.class);
                    verify(
                            dex,
                            GetInboxThreadEmailFlow.class.cast(
                                    byType.get(GetInboxThreadEmailFlow.class)),
                            cases.get("getInboxThreadEmail"),
                            GetInboxThreadEmailInput.class,
                            InboxThreadEmail.class);
                    verify(
                            dex,
                            ListInboxDraftsFlow.class.cast(byType.get(ListInboxDraftsFlow.class)),
                            cases.get("listInboxDrafts"),
                            ListInboxDraftsInput.class,
                            InboxDraftPage.class);
                    verify(
                            dex,
                            GetInboxDraftFlow.class.cast(byType.get(GetInboxDraftFlow.class)),
                            cases.get("getInboxDraft"),
                            GetInboxDraftInput.class,
                            InboxDraft.class);
                    verify(
                            dex,
                            ListBroadcastRecipientsFlow.class.cast(
                                    byType.get(ListBroadcastRecipientsFlow.class)),
                            cases.get("listBroadcastRecipients"),
                            ListBroadcastRecipientsInput.class,
                            BroadcastRecipientPage.class);
                    verify(
                            dex,
                            GetContactPropertyFlow.class.cast(
                                    byType.get(GetContactPropertyFlow.class)),
                            cases.get("getContactProperty"),
                            GetContactPropertyInput.class,
                            ContactProperty.class);
                    verify(
                            dex,
                            ListContactPropertiesFlow.class.cast(
                                    byType.get(ListContactPropertiesFlow.class)),
                            cases.get("listContactProperties"),
                            ListContactPropertiesInput.class,
                            ContactPropertyPage.class);
                    verify(
                            dex,
                            GetEventFlow.class.cast(byType.get(GetEventFlow.class)),
                            cases.get("getEvent"),
                            GetEventInput.class,
                            Event.class);
                    verify(
                            dex,
                            ListEventsFlow.class.cast(byType.get(ListEventsFlow.class)),
                            cases.get("listEvents"),
                            ListEventsInput.class,
                            EventPage.class);
                    verify(
                            dex,
                            GetUsageFlow.class.cast(byType.get(GetUsageFlow.class)),
                            cases.get("getUsage"),
                            GetUsageInput.class,
                            AccountUsage.class);
                    verify(
                            dex,
                            GetEmailMetricsFlow.class.cast(byType.get(GetEmailMetricsFlow.class)),
                            cases.get("getEmailMetrics"),
                            GetEmailMetricsInput.class,
                            EmailMetrics.class);
                    verify(
                            dex,
                            DeleteContactFlow.class.cast(byType.get(DeleteContactFlow.class)),
                            cases.get("deleteContact"),
                            DeleteContactInput.class,
                            DeletedContact.class);
                    verify(
                            dex,
                            DeleteDomainFlow.class.cast(byType.get(DeleteDomainFlow.class)),
                            cases.get("deleteDomain"),
                            DeleteDomainInput.class,
                            DeletedDomain.class);
                    verify(
                            dex,
                            DeleteTopicFlow.class.cast(byType.get(DeleteTopicFlow.class)),
                            cases.get("deleteTopic"),
                            DeleteTopicInput.class,
                            DeletedTopic.class);
                    verify(
                            dex,
                            DeleteSegmentFlow.class.cast(byType.get(DeleteSegmentFlow.class)),
                            cases.get("deleteSegment"),
                            DeleteSegmentInput.class,
                            DeletedSegment.class);
                    verify(
                            dex,
                            DeleteContactPropertyFlow.class.cast(
                                    byType.get(DeleteContactPropertyFlow.class)),
                            cases.get("deleteContactProperty"),
                            DeleteContactPropertyInput.class,
                            DeletedContactProperty.class);
                    verify(
                            dex,
                            DeleteBroadcastFlow.class.cast(byType.get(DeleteBroadcastFlow.class)),
                            cases.get("deleteBroadcast"),
                            DeleteBroadcastInput.class,
                            DeletedBroadcast.class);
                    verify(
                            dex,
                            DeleteTemplateFlow.class.cast(byType.get(DeleteTemplateFlow.class)),
                            cases.get("deleteTemplate"),
                            DeleteTemplateInput.class,
                            DeletedTemplate.class);
                    verify(
                            dex,
                            DeleteSuppressionFlow.class.cast(
                                    byType.get(DeleteSuppressionFlow.class)),
                            cases.get("deleteSuppression"),
                            DeleteSuppressionInput.class,
                            DeletedSuppression.class);
                    verify(
                            dex,
                            DeleteWebhookFlow.class.cast(byType.get(DeleteWebhookFlow.class)),
                            cases.get("deleteWebhook"),
                            DeleteWebhookInput.class,
                            DeletedWebhook.class);
                    verify(
                            dex,
                            DeleteEventFlow.class.cast(byType.get(DeleteEventFlow.class)),
                            cases.get("deleteEvent"),
                            DeleteEventInput.class,
                            DeletedEvent.class);
                    verify(
                            dex,
                            DeleteAutomationFlow.class.cast(byType.get(DeleteAutomationFlow.class)),
                            cases.get("deleteAutomation"),
                            DeleteAutomationInput.class,
                            DeletedAutomation.class);
                    verify(
                            dex,
                            DeleteInboxFlow.class.cast(byType.get(DeleteInboxFlow.class)),
                            cases.get("deleteInbox"),
                            DeleteInboxInput.class,
                            DeletedInbox.class);
                    verify(
                            dex,
                            DeleteInboxLabelFlow.class.cast(byType.get(DeleteInboxLabelFlow.class)),
                            cases.get("deleteInboxLabel"),
                            DeleteInboxLabelInput.class,
                            DeletedInboxLabel.class);
                    verify(
                            dex,
                            DeleteInboxThreadFlow.class.cast(
                                    byType.get(DeleteInboxThreadFlow.class)),
                            cases.get("deleteInboxThread"),
                            DeleteInboxThreadInput.class,
                            DeletedInboxThread.class);
                    verify(
                            dex,
                            DeleteInboxDraftFlow.class.cast(byType.get(DeleteInboxDraftFlow.class)),
                            cases.get("deleteInboxDraft"),
                            DeleteInboxDraftInput.class,
                            DeletedInboxDraft.class);
                    verify(
                            dex,
                            StopAutomationFlow.class.cast(byType.get(StopAutomationFlow.class)),
                            cases.get("stopAutomation"),
                            StopAutomationInput.class,
                            AutomationStatus.class);
                    verify(
                            dex,
                            PublishTemplateFlow.class.cast(byType.get(PublishTemplateFlow.class)),
                            cases.get("publishTemplate"),
                            PublishTemplateInput.class,
                            TemplateReference.class);
                    verify(
                            dex,
                            CancelBroadcastFlow.class.cast(byType.get(CancelBroadcastFlow.class)),
                            cases.get("cancelBroadcast"),
                            CancelBroadcastInput.class,
                            BroadcastReference.class);
                    verify(
                            dex,
                            VerifyDomainFlow.class.cast(byType.get(VerifyDomainFlow.class)),
                            cases.get("verifyDomain"),
                            VerifyDomainInput.class,
                            DomainReference.class);
                    verify(
                            dex,
                            CancelScheduledEmailFlow.class.cast(
                                    byType.get(CancelScheduledEmailFlow.class)),
                            cases.get("cancelScheduledEmail"),
                            CancelScheduledEmailInput.class,
                            EmailReference.class);
                    verify(
                            dex,
                            VerifyDomainClaimFlow.class.cast(
                                    byType.get(VerifyDomainClaimFlow.class)),
                            cases.get("verifyDomainClaim"),
                            VerifyDomainClaimInput.class,
                            DomainClaim.class);
                    verify(
                            dex,
                            AddContactToSegmentFlow.class.cast(
                                    byType.get(AddContactToSegmentFlow.class)),
                            cases.get("addContactToSegment"),
                            ContactSegmentInput.class,
                            ContactSegmentReference.class);
                    verify(
                            dex,
                            RemoveContactFromSegmentFlow.class.cast(
                                    byType.get(RemoveContactFromSegmentFlow.class)),
                            cases.get("removeContactFromSegment"),
                            ContactSegmentInput.class,
                            RemovedContactSegment.class);
                    verify(
                            dex,
                            UpdateContactFlow.class.cast(byType.get(UpdateContactFlow.class)),
                            cases.get("updateContact"),
                            UpdateContactInput.class,
                            ContactReference.class);
                    verify(
                            dex,
                            UpdateDomainFlow.class.cast(byType.get(UpdateDomainFlow.class)),
                            cases.get("updateDomain"),
                            UpdateDomainInput.class,
                            DomainReference.class);
                    verify(
                            dex,
                            UpdateSegmentFlow.class.cast(byType.get(UpdateSegmentFlow.class)),
                            cases.get("updateSegment"),
                            UpdateSegmentInput.class,
                            SegmentReference.class);
                    verify(
                            dex,
                            UpdateTopicFlow.class.cast(byType.get(UpdateTopicFlow.class)),
                            cases.get("updateTopic"),
                            UpdateTopicInput.class,
                            TopicReference.class);
                    verify(
                            dex,
                            UpdateInboxLabelFlow.class.cast(byType.get(UpdateInboxLabelFlow.class)),
                            cases.get("updateInboxLabel"),
                            UpdateInboxLabelInput.class,
                            InboxLabelReference.class);
                    verify(
                            dex,
                            UpdateInboxFlow.class.cast(byType.get(UpdateInboxFlow.class)),
                            cases.get("updateInbox"),
                            UpdateInboxInput.class,
                            InboxReference.class);
                    verify(
                            dex,
                            UpdateInboxThreadFlow.class.cast(
                                    byType.get(UpdateInboxThreadFlow.class)),
                            cases.get("updateInboxThread"),
                            UpdateInboxThreadInput.class,
                            InboxThreadReference.class);
                    verify(
                            dex,
                            AddInboxThreadLabelsFlow.class.cast(
                                    byType.get(AddInboxThreadLabelsFlow.class)),
                            cases.get("addInboxThreadLabels"),
                            ChangeInboxThreadLabelsInput.class,
                            InboxThreadLabelList.class);
                    verify(
                            dex,
                            SetInboxThreadLabelsFlow.class.cast(
                                    byType.get(SetInboxThreadLabelsFlow.class)),
                            cases.get("setInboxThreadLabels"),
                            ChangeInboxThreadLabelsInput.class,
                            InboxThreadLabelList.class);
                    verify(
                            dex,
                            RemoveInboxThreadLabelFlow.class.cast(
                                    byType.get(RemoveInboxThreadLabelFlow.class)),
                            cases.get("removeInboxThreadLabel"),
                            RemoveInboxThreadLabelInput.class,
                            InboxThreadLabelList.class);
                    verify(
                            dex,
                            UpdateInboxAgentFlow.class.cast(byType.get(UpdateInboxAgentFlow.class)),
                            cases.get("updateInboxAgent"),
                            UpdateInboxAgentInput.class,
                            InboxAgentReference.class);
                    verify(
                            dex,
                            UpdateBroadcastFlow.class.cast(byType.get(UpdateBroadcastFlow.class)),
                            cases.get("updateBroadcast"),
                            UpdateBroadcastInput.class,
                            BroadcastReference.class);
                    verify(
                            dex,
                            UpdateWebhookFlow.class.cast(byType.get(UpdateWebhookFlow.class)),
                            cases.get("updateWebhook"),
                            UpdateWebhookInput.class,
                            WebhookReference.class);
                    verify(
                            dex,
                            UpdateInboxDraftFlow.class.cast(byType.get(UpdateInboxDraftFlow.class)),
                            cases.get("updateInboxDraft"),
                            UpdateInboxDraftInput.class,
                            InboxDraftReference.class);
                    verify(
                            dex,
                            UpdateEventFlow.class.cast(byType.get(UpdateEventFlow.class)),
                            cases.get("updateEvent"),
                            UpdateEventInput.class,
                            EventReference.class);
                    verify(
                            dex,
                            UpdateScheduledEmailFlow.class.cast(
                                    byType.get(UpdateScheduledEmailFlow.class)),
                            cases.get("updateScheduledEmail"),
                            UpdateScheduledEmailInput.class,
                            EmailReference.class);
                    verify(
                            dex,
                            UpdateContactPropertyFlow.class.cast(
                                    byType.get(UpdateContactPropertyFlow.class)),
                            cases.get("updateContactProperty"),
                            UpdateContactPropertyInput.class,
                            ContactPropertyReference.class);
                    verify(
                            dex,
                            UpdateContactTopicsFlow.class.cast(
                                    byType.get(UpdateContactTopicsFlow.class)),
                            cases.get("updateContactTopics"),
                            UpdateContactTopicsInput.class,
                            UpdatedContactTopics.class);
                    verify(
                            dex,
                            SendEmailFlow.class.cast(byType.get(SendEmailFlow.class)),
                            cases.get("sendEmail"),
                            SendEmailInput.class,
                            SentEmail.class);
                    verify(
                            dex,
                            SendBatchEmailsFlow.class.cast(byType.get(SendBatchEmailsFlow.class)),
                            cases.get("sendBatchEmails"),
                            SendBatchEmailsInput.class,
                            SentEmailPage.class);
                    verify(
                            dex,
                            UpdateTemplateFlow.class.cast(byType.get(UpdateTemplateFlow.class)),
                            cases.get("updateTemplate"),
                            UpdateTemplateInput.class,
                            TemplateReference.class);
                    verify(
                            dex,
                            UpdateAutomationFlow.class.cast(byType.get(UpdateAutomationFlow.class)),
                            cases.get("updateAutomation"),
                            UpdateAutomationInput.class,
                            AutomationReference.class);
                    verify(
                            dex,
                            BatchRemoveSuppressionsFlow.class.cast(
                                    byType.get(BatchRemoveSuppressionsFlow.class)),
                            cases.get("batchRemoveSuppressions"),
                            BatchRemoveSuppressionsInput.class,
                            RemovedSuppressionBatch.class);
                    verify(
                            dex,
                            ReplyInboxThreadEmailFlow.class.cast(
                                    byType.get(ReplyInboxThreadEmailFlow.class)),
                            cases.get("replyInboxThreadEmail"),
                            ReplyInboxThreadEmailInput.class,
                            SentInboxThreadEmail.class);
                    verify(
                            dex,
                            ForwardInboxThreadEmailFlow.class.cast(
                                    byType.get(ForwardInboxThreadEmailFlow.class)),
                            cases.get("forwardInboxThreadEmail"),
                            ForwardInboxThreadEmailInput.class,
                            SentInboxThreadEmail.class);
                    verify(
                            dex,
                            CreateInboxDraftFlow.class.cast(byType.get(CreateInboxDraftFlow.class)),
                            cases.get("createInboxDraft"),
                            CreateInboxDraftInput.class,
                            InboxDraftReference.class);
                    verify(
                            dex,
                            SendInboxDraftFlow.class.cast(byType.get(SendInboxDraftFlow.class)),
                            cases.get("sendInboxDraft"),
                            SendInboxDraftInput.class,
                            SentInboxDraft.class);
                    verify(
                            dex,
                            DuplicateTemplateFlow.class.cast(
                                    byType.get(DuplicateTemplateFlow.class)),
                            cases.get("duplicateTemplate"),
                            DuplicateTemplateInput.class,
                            TemplateReference.class);
                    verify(
                            dex,
                            DuplicateAutomationFlow.class.cast(
                                    byType.get(DuplicateAutomationFlow.class)),
                            cases.get("duplicateAutomation"),
                            DuplicateAutomationInput.class,
                            AutomationReference.class);
                    verify(
                            dex,
                            DuplicateBroadcastFlow.class.cast(
                                    byType.get(DuplicateBroadcastFlow.class)),
                            cases.get("duplicateBroadcast"),
                            DuplicateBroadcastInput.class,
                            BroadcastReference.class);
                    verify(
                            dex,
                            ReplayWebhookEventFlow.class.cast(
                                    byType.get(ReplayWebhookEventFlow.class)),
                            cases.get("replayWebhookEvent"),
                            ReplayWebhookEventInput.class,
                            WebhookEvent.class);
                    verify(
                            dex,
                            SendEventFlow.class.cast(byType.get(SendEventFlow.class)),
                            cases.get("sendEvent"),
                            SendEventInput.class,
                            EventSendReference.class);
                    verify(
                            dex,
                            CreateContactFlow.class.cast(byType.get(CreateContactFlow.class)),
                            cases.get("createContact"),
                            CreateContactInput.class,
                            ContactReference.class);
                    verify(
                            dex,
                            CreateInboxFlow.class.cast(byType.get(CreateInboxFlow.class)),
                            cases.get("createInbox"),
                            CreateInboxInput.class,
                            InboxReference.class);
                    verify(
                            dex,
                            CreateSuppressionFlow.class.cast(
                                    byType.get(CreateSuppressionFlow.class)),
                            cases.get("createSuppression"),
                            CreateSuppressionInput.class,
                            SuppressionReference.class);
                    verify(
                            dex,
                            BatchAddSuppressionsFlow.class.cast(
                                    byType.get(BatchAddSuppressionsFlow.class)),
                            cases.get("batchAddSuppressions"),
                            BatchAddSuppressionsInput.class,
                            SuppressionBatch.class);
                    verify(
                            dex,
                            SendBroadcastFlow.class.cast(byType.get(SendBroadcastFlow.class)),
                            cases.get("sendBroadcast"),
                            SendBroadcastInput.class,
                            BroadcastReference.class);
                    verify(
                            dex,
                            CreateDomainFlow.class.cast(byType.get(CreateDomainFlow.class)),
                            cases.get("createDomain"),
                            CreateDomainInput.class,
                            DomainReference.class);
                    verify(
                            dex,
                            CreateDomainClaimFlow.class.cast(
                                    byType.get(CreateDomainClaimFlow.class)),
                            cases.get("createDomainClaim"),
                            CreateDomainClaimInput.class,
                            DomainClaim.class);
                    verify(
                            dex,
                            CreateInboxLabelFlow.class.cast(byType.get(CreateInboxLabelFlow.class)),
                            cases.get("createInboxLabel"),
                            CreateInboxLabelInput.class,
                            InboxLabelReference.class);
                    verify(
                            dex,
                            CreateSegmentFlow.class.cast(byType.get(CreateSegmentFlow.class)),
                            cases.get("createSegment"),
                            CreateSegmentInput.class,
                            SegmentReference.class);
                    verify(
                            dex,
                            CreateTopicFlow.class.cast(byType.get(CreateTopicFlow.class)),
                            cases.get("createTopic"),
                            CreateTopicInput.class,
                            TopicReference.class);
                    verify(
                            dex,
                            CreateContactPropertyFlow.class.cast(
                                    byType.get(CreateContactPropertyFlow.class)),
                            cases.get("createContactProperty"),
                            CreateContactPropertyInput.class,
                            ContactPropertyReference.class);
                    verify(
                            dex,
                            CreateWebhookFlow.class.cast(byType.get(CreateWebhookFlow.class)),
                            cases.get("createWebhook"),
                            CreateWebhookInput.class,
                            WebhookReference.class);
                    verify(
                            dex,
                            CreateEventFlow.class.cast(byType.get(CreateEventFlow.class)),
                            cases.get("createEvent"),
                            CreateEventInput.class,
                            EventReference.class);
                    verify(
                            dex,
                            CreateBroadcastFlow.class.cast(byType.get(CreateBroadcastFlow.class)),
                            cases.get("createBroadcast"),
                            CreateBroadcastInput.class,
                            BroadcastReference.class);
                    verify(
                            dex,
                            CreateTemplateFlow.class.cast(byType.get(CreateTemplateFlow.class)),
                            cases.get("createTemplate"),
                            CreateTemplateInput.class,
                            TemplateReference.class);
                    verify(
                            dex,
                            CreateAutomationFlow.class.cast(byType.get(CreateAutomationFlow.class)),
                            cases.get("createAutomation"),
                            CreateAutomationInput.class,
                            AutomationReference.class);
                    verify(
                            dex,
                            GetLogFlow.class.cast(byType.get(GetLogFlow.class)),
                            cases.get("getLog"),
                            GetLogInput.class,
                            RequestLog.class);
                    verify(
                            dex,
                            ListLogsFlow.class.cast(byType.get(ListLogsFlow.class)),
                            cases.get("listLogs"),
                            ListLogsInput.class,
                            RequestLogPage.class);
                    verify(
                            dex,
                            ListBroadcastClickedLinksFlow.class.cast(
                                    byType.get(ListBroadcastClickedLinksFlow.class)),
                            cases.get("listBroadcastClickedLinks"),
                            ListBroadcastClickedLinksInput.class,
                            BroadcastClickedLinkPage.class);
                    JsonNode paginated = cases.get("createSegment-paginated");
                    paginated.get("exchanges").forEach(paginatedExchanges::add);
                    verify(
                            dex,
                            CreateSegmentFlow.class.cast(byType.get(CreateSegmentFlow.class)),
                            paginated,
                            CreateSegmentInput.class,
                            SegmentReference.class);
                    assertTrue(paginatedExchanges.isEmpty());
                    paginated = cases.get("createEvent-paginated");
                    paginated.get("exchanges").forEach(paginatedExchanges::add);
                    verify(
                            dex,
                            CreateEventFlow.class.cast(byType.get(CreateEventFlow.class)),
                            paginated,
                            CreateEventInput.class,
                            EventReference.class);
                    assertTrue(paginatedExchanges.isEmpty());
                    paginated = cases.get("createWebhook-paginated");
                    paginated.get("exchanges").forEach(paginatedExchanges::add);
                    verify(
                            dex,
                            CreateWebhookFlow.class.cast(byType.get(CreateWebhookFlow.class)),
                            paginated,
                            CreateWebhookInput.class,
                            WebhookReference.class);
                    assertTrue(paginatedExchanges.isEmpty());
                    paginated = cases.get("createBroadcast-paginated");
                    paginated.get("exchanges").forEach(paginatedExchanges::add);
                    verify(
                            dex,
                            CreateBroadcastFlow.class.cast(byType.get(CreateBroadcastFlow.class)),
                            paginated,
                            CreateBroadcastInput.class,
                            BroadcastReference.class);
                    assertTrue(paginatedExchanges.isEmpty());
                    paginated = cases.get("createTemplate-paginated");
                    paginated.get("exchanges").forEach(paginatedExchanges::add);
                    verify(
                            dex,
                            CreateTemplateFlow.class.cast(byType.get(CreateTemplateFlow.class)),
                            paginated,
                            CreateTemplateInput.class,
                            TemplateReference.class);
                    assertTrue(paginatedExchanges.isEmpty());
                    paginated = cases.get("createAutomation-paginated");
                    paginated.get("exchanges").forEach(paginatedExchanges::add);
                    verify(
                            dex,
                            CreateAutomationFlow.class.cast(byType.get(CreateAutomationFlow.class)),
                            paginated,
                            CreateAutomationInput.class,
                            AutomationReference.class);
                    assertTrue(paginatedExchanges.isEmpty());

                    String recoveryId = "resend-read-back-" + UUID.randomUUID();
                    dex.startFlow(
                            SendBroadcastFlow.class.cast(byType.get(SendBroadcastFlow.class)),
                            recoveryId,
                            new SendBroadcastInput("recovery-broadcast", ""));
                    FlowResult recovered = dex.waitForFlow(recoveryId, Duration.ofSeconds(30));
                    assertEquals(
                            FlowStatus.COMPLETED,
                            recovered.getStatus(),
                            recovered.getErrorMessage());
                    assertEquals(
                            "recovery-broadcast",
                            recovered.getSingleOutput(BroadcastReference.class).id);
                    assertEquals(
                            Arrays.asList(
                                    "POST /broadcasts/recovery-broadcast/send?{}",
                                    "GET /broadcasts/recovery-broadcast?{}",
                                    "GET /broadcasts/recovery-broadcast?{}",
                                    "POST /broadcasts/recovery-broadcast/send?{}"),
                            recoveryRequests);
                    String cappedId = "resend-capped-" + UUID.randomUUID();
                    dex.startFlow(
                            DuplicateTemplateFlow.class.cast(
                                    byType.get(DuplicateTemplateFlow.class)),
                            cappedId,
                            new DuplicateTemplateInput("capped-template"));
                    FlowResult capped = dex.waitForFlow(cappedId, Duration.ofSeconds(30));
                    assertEquals(FlowStatus.FAILED, capped.getStatus());
                    assertTrue(
                            String.valueOf(capped.getErrorMessage()).contains("uncertain"),
                            String.valueOf(capped.getErrorMessage()));
                    assertEquals(4, cappedRequests.get());
                }
                serving.get(30, TimeUnit.SECONDS);
            }
            assertEquals(replies.keySet(), attempts.keySet());
            attempts.forEach((path, count) -> assertEquals(2, count.intValue(), path));
        } finally {
            provider.stop(0);
        }
    }

    private static String requestKey(java.net.URI uri) throws java.io.UnsupportedEncodingException {
        Map<String, List<String>> params = new TreeMap<>();
        if (uri.getRawQuery() != null) {
            for (String pair : uri.getRawQuery().split("&")) {
                String[] parts = pair.split("=", 2);
                params.computeIfAbsent(
                                java.net.URLDecoder.decode(parts[0], "UTF-8"),
                                ignored -> new ArrayList<>())
                        .add(java.net.URLDecoder.decode(parts[1], "UTF-8"));
            }
        }
        return uri.getPath() + "?" + params;
    }

    private static <I, O> void verify(
            Client dex, Flow<I> flow, JsonNode row, Class<I> input, Class<O> output)
            throws Exception {
        String id = "resend-" + UUID.randomUUID();
        dex.startFlow(flow, id, JSON.treeToValue(row.get("input"), input));
        FlowResult result = dex.waitForFlow(id, Duration.ofSeconds(30));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        assertEquals(
                row.at("/expected/output"),
                JSON.readTree(JSON.writeValueAsBytes(result.getSingleOutput(output))));
    }

    private static LoadedProject exampleProject(String endpoint) throws java.io.IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("resend-profile", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("api_key", "test-secret-token");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("resend", "resend"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ObjectNode settings =
                json.createObjectNode()
                        .put("baseUrl", endpoint)
                        .put("timeout", 0)
                        .put("maxResponseBytes", 0);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "resend",
                        "resend",
                        "github.com/superdurable/dex-connectors-library/connectors/resend/go",
                        "resend",
                        settings);
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
