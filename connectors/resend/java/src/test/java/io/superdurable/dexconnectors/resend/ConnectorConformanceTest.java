// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dex.Context;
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
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.DynamicTest;
import org.junit.jupiter.api.TestFactory;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Paths;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

class ConnectorConformanceTest {
    private static final ObjectMapper JSON = new ObjectMapper();
    private static final String ORIGIN = "https://api.resend.com";
    private static final String FIXTURE = "../../../conformance/connectors/resend/scenarios.json";

    @TestFactory
    protected Iterable<DynamicTest> replayPublicQueries() throws IOException {
        String selected = System.getenv().getOrDefault("CONNECTOR_CONFORMANCE_FIXTURE", FIXTURE);
        JsonNode scenarios = JSON.readTree(Paths.get(selected).toFile()).get("scenarios");
        assertTrue(scenarios.size() > 0);
        List<DynamicTest> tests = new java.util.ArrayList<>();
        java.util.Set<String> declared = new java.util.HashSet<>();
        try (java.io.InputStream manifest =
                getClass()
                        .getResourceAsStream(
                                "/META-INF/dex-connectors/resend/dex-connector.json")) {
            for (JsonNode factory : JSON.readTree(manifest).get("factories"))
                declared.add(factory.get("operationId").asText());
        }
        java.util.Set<String> checked = new java.util.HashSet<>();
        for (JsonNode scenario : scenarios) {
            String operation = scenario.get("operation").asText();
            if (!declared.contains(operation)) continue;
            checked.add(operation);
            tests.add(
                    DynamicTest.dynamicTest(scenario.get("name").asText(), () -> replay(scenario)));
        }
        assertEquals(declared, checked);
        assertFalse(tests.isEmpty());
        return tests;
    }

    private static <I, O> QueryAttempt<O> mutationAttempt(
            Mutation<I, O> operation, Call call, I input, JsonNode scenario)
            throws InterruptedException {
        assertEquals(
                scenario.get("idempotencyKey").asText(),
                operation.idempotencyKey(call.getId(), input));
        MutationAttempt<O> attempt =
                operation.invoke(
                        io.superdurable.dexconnectors.sdk.RecordedMutationCall.withProviderKey(
                                call, operation.idempotencyKey(call.getId(), input)),
                        input);
        assertNotEquals(MutationAttempt.Kind.UNCERTAIN, attempt.getKind());
        if (attempt.getKind() == MutationAttempt.Kind.RETRY)
            return QueryAttempt.retry(attempt.getFailure(), attempt.getRetryAfter());
        return QueryAttempt.branch(
                attempt.getBranch(),
                attempt.getValue(),
                attempt.getReceipt(),
                attempt.getFailure());
    }

    private void replay(JsonNode scenario) throws Exception {
        String name = scenario.get("name").asText();
        assertFalse(scenario.has("pending"), name + " is pending");
        String operation = scenario.get("operation").asText();
        RecordedProvider provider = new RecordedProvider(scenario.get("exchanges"), ORIGIN);
        Call call =
                Call.create(
                        CallId.of(scenario.get("callId").asText()),
                        new ConnectionRef("resend", "resend"),
                        new OperationRef("resend", operation),
                        null,
                        1);
        JsonNode input = scenario.get("input");
        ResendClient client =
                new ResendClient(
                        ORIGIN,
                        ignored -> new SecretString("test-secret-token"),
                        provider,
                        name.endsWith("-smallLimit") ? 16 : 2_097_152);
        QueryAttempt<?> attempt;
        switch (operation) {
            case "duplicateTemplate":
                replayLimited(
                        client.duplicateTemplate(),
                        call,
                        JSON.treeToValue(input, DuplicateTemplateInput.class),
                        scenario,
                        provider);
                return;
            case "duplicateAutomation":
                replayLimited(
                        client.duplicateAutomation(),
                        call,
                        JSON.treeToValue(input, DuplicateAutomationInput.class),
                        scenario,
                        provider);
                return;
            case "duplicateBroadcast":
                replayLimited(
                        client.duplicateBroadcast(),
                        call,
                        JSON.treeToValue(input, DuplicateBroadcastInput.class),
                        scenario,
                        provider);
                return;
            case "replayWebhookEvent":
                replayLimited(
                        client.replayWebhookEvent(),
                        call,
                        JSON.treeToValue(input, ReplayWebhookEventInput.class),
                        scenario,
                        provider);
                return;
            case "sendEvent":
                replayLimited(
                        client.sendEvent(),
                        call,
                        JSON.treeToValue(input, SendEventInput.class),
                        scenario,
                        provider);
                return;
            case "createContact":
                replayLimited(
                        client.createContact(),
                        call,
                        JSON.treeToValue(input, CreateContactInput.class),
                        scenario,
                        provider);
                return;
            case "createInbox":
                replayLimited(
                        client.createInbox(),
                        call,
                        JSON.treeToValue(input, CreateInboxInput.class),
                        scenario,
                        provider);
                return;
            case "createSuppression":
                replayLimited(
                        client.createSuppression(),
                        call,
                        JSON.treeToValue(input, CreateSuppressionInput.class),
                        scenario,
                        provider);
                return;
            case "batchAddSuppressions":
                replayLimited(
                        client.batchAddSuppressions(),
                        call,
                        JSON.treeToValue(input, BatchAddSuppressionsInput.class),
                        scenario,
                        provider);
                return;
            case "sendBroadcast":
                replayLimited(
                        client.sendBroadcast(),
                        call,
                        JSON.treeToValue(input, SendBroadcastInput.class),
                        scenario,
                        provider);
                return;
            case "createDomain":
                replayLimited(
                        client.createDomain(),
                        call,
                        JSON.treeToValue(input, CreateDomainInput.class),
                        scenario,
                        provider);
                return;
            case "createDomainClaim":
                replayLimited(
                        client.createDomainClaim(),
                        call,
                        JSON.treeToValue(input, CreateDomainClaimInput.class),
                        scenario,
                        provider);
                return;
            case "createInboxLabel":
                replayLimited(
                        client.createInboxLabel(),
                        call,
                        JSON.treeToValue(input, CreateInboxLabelInput.class),
                        scenario,
                        provider);
                return;
            case "createSegment":
                replayLimited(
                        client.createSegment(),
                        call,
                        JSON.treeToValue(input, CreateSegmentInput.class),
                        scenario,
                        provider);
                return;
            case "createTopic":
                replayLimited(
                        client.createTopic(),
                        call,
                        JSON.treeToValue(input, CreateTopicInput.class),
                        scenario,
                        provider);
                return;
            case "createContactProperty":
                replayLimited(
                        client.createContactProperty(),
                        call,
                        JSON.treeToValue(input, CreateContactPropertyInput.class),
                        scenario,
                        provider);
                return;
            case "createWebhook":
                replayLimited(
                        client.createWebhook(),
                        call,
                        JSON.treeToValue(input, CreateWebhookInput.class),
                        scenario,
                        provider);
                return;
            case "createEvent":
                replayLimited(
                        client.createEvent(),
                        call,
                        JSON.treeToValue(input, CreateEventInput.class),
                        scenario,
                        provider);
                return;
            case "createBroadcast":
                replayLimited(
                        client.createBroadcast(),
                        call,
                        JSON.treeToValue(input, CreateBroadcastInput.class),
                        scenario,
                        provider);
                return;
            case "createTemplate":
                replayLimited(
                        client.createTemplate(),
                        call,
                        JSON.treeToValue(input, CreateTemplateInput.class),
                        scenario,
                        provider);
                return;
            case "createAutomation":
                replayLimited(
                        client.createAutomation(),
                        call,
                        JSON.treeToValue(input, CreateAutomationInput.class),
                        scenario,
                        provider);
                return;
            case "getEmail":
                attempt =
                        client.getEmail()
                                .invoke(call, JSON.treeToValue(input, GetEmailInput.class));
                break;
            case "listEmails":
                attempt =
                        client.listEmails()
                                .invoke(call, JSON.treeToValue(input, ListEmailsInput.class));
                break;
            case "getTemplate":
                attempt =
                        client.getTemplate()
                                .invoke(call, JSON.treeToValue(input, GetTemplateInput.class));
                break;
            case "listTemplates":
                attempt =
                        client.listTemplates()
                                .invoke(call, JSON.treeToValue(input, ListTemplatesInput.class));
                break;
            case "getWebhook":
                attempt =
                        client.getWebhook()
                                .invoke(call, JSON.treeToValue(input, GetWebhookInput.class));
                break;
            case "listWebhooks":
                attempt =
                        client.listWebhooks()
                                .invoke(call, JSON.treeToValue(input, ListWebhooksInput.class));
                break;
            case "getWebhookEvent":
                attempt =
                        client.getWebhookEvent()
                                .invoke(call, JSON.treeToValue(input, GetWebhookEventInput.class));
                break;
            case "listWebhookEvents":
                attempt =
                        client.listWebhookEvents()
                                .invoke(
                                        call,
                                        JSON.treeToValue(input, ListWebhookEventsInput.class));
                break;
            case "listWebhookEventAttempts":
                attempt =
                        client.listWebhookEventAttempts()
                                .invoke(
                                        call,
                                        JSON.treeToValue(
                                                input, ListWebhookEventAttemptsInput.class));
                break;
            case "getInbox":
                attempt =
                        client.getInbox()
                                .invoke(call, JSON.treeToValue(input, GetInboxInput.class));
                break;
            case "listInboxes":
                attempt =
                        client.listInboxes()
                                .invoke(call, JSON.treeToValue(input, ListInboxesInput.class));
                break;
            case "getInboxThread":
                attempt =
                        client.getInboxThread()
                                .invoke(call, JSON.treeToValue(input, GetInboxThreadInput.class));
                break;
            case "listInboxLabels":
                attempt =
                        client.listInboxLabels()
                                .invoke(call, JSON.treeToValue(input, ListInboxLabelsInput.class));
                break;
            case "getInboxAgent":
                attempt =
                        client.getInboxAgent()
                                .invoke(call, JSON.treeToValue(input, GetInboxAgentInput.class));
                break;
            case "getAutomation":
                attempt =
                        client.getAutomation()
                                .invoke(call, JSON.treeToValue(input, GetAutomationInput.class));
                break;
            case "listAutomations":
                attempt =
                        client.listAutomations()
                                .invoke(call, JSON.treeToValue(input, ListAutomationsInput.class));
                break;
            case "getAutomationRun":
                attempt =
                        client.getAutomationRun()
                                .invoke(call, JSON.treeToValue(input, GetAutomationRunInput.class));
                break;
            case "listAutomationRuns":
                attempt =
                        client.listAutomationRuns()
                                .invoke(
                                        call,
                                        JSON.treeToValue(input, ListAutomationRunsInput.class));
                break;
            case "getContactImport":
                attempt =
                        client.getContactImport()
                                .invoke(call, JSON.treeToValue(input, GetContactImportInput.class));
                break;
            case "listContactImports":
                attempt =
                        client.listContactImports()
                                .invoke(
                                        call,
                                        JSON.treeToValue(input, ListContactImportsInput.class));
                break;
            case "listContactSegments":
                attempt =
                        client.listContactSegments()
                                .invoke(
                                        call,
                                        JSON.treeToValue(input, ListContactSegmentsInput.class));
                break;
            case "listSegmentContacts":
                attempt =
                        client.listSegmentContacts()
                                .invoke(
                                        call,
                                        JSON.treeToValue(input, ListSegmentContactsInput.class));
                break;
            case "getContactTopics":
                attempt =
                        client.getContactTopics()
                                .invoke(call, JSON.treeToValue(input, GetContactTopicsInput.class));
                break;
            case "getSuppression":
                attempt =
                        client.getSuppression()
                                .invoke(call, JSON.treeToValue(input, GetSuppressionInput.class));
                break;
            case "listSuppressions":
                attempt =
                        client.listSuppressions()
                                .invoke(call, JSON.treeToValue(input, ListSuppressionsInput.class));
                break;
            case "getReceivedEmail":
                attempt =
                        client.getReceivedEmail()
                                .invoke(call, JSON.treeToValue(input, GetReceivedEmailInput.class));
                break;
            case "listReceivedEmails":
                attempt =
                        client.listReceivedEmails()
                                .invoke(
                                        call,
                                        JSON.treeToValue(input, ListReceivedEmailsInput.class));
                break;
            case "getEmailAttachment":
                attempt =
                        client.getEmailAttachment()
                                .invoke(
                                        call,
                                        JSON.treeToValue(input, GetEmailAttachmentInput.class));
                break;
            case "listEmailAttachments":
                attempt =
                        client.listEmailAttachments()
                                .invoke(
                                        call,
                                        JSON.treeToValue(input, ListEmailAttachmentsInput.class));
                break;
            case "getReceivedEmailAttachment":
                attempt =
                        client.getReceivedEmailAttachment()
                                .invoke(
                                        call,
                                        JSON.treeToValue(
                                                input, GetReceivedEmailAttachmentInput.class));
                break;
            case "listReceivedEmailAttachments":
                attempt =
                        client.listReceivedEmailAttachments()
                                .invoke(
                                        call,
                                        JSON.treeToValue(
                                                input, ListReceivedEmailAttachmentsInput.class));
                break;
            case "getDomainClaim":
                attempt =
                        client.getDomainClaim()
                                .invoke(call, JSON.treeToValue(input, GetDomainClaimInput.class));
                break;
            case "listInboxThreads":
                attempt =
                        client.listInboxThreads()
                                .invoke(call, JSON.treeToValue(input, ListInboxThreadsInput.class));
                break;
            case "searchInboxThreads":
                attempt =
                        client.searchInboxThreads()
                                .invoke(
                                        call,
                                        JSON.treeToValue(input, SearchInboxThreadsInput.class));
                break;
            case "listInboxThreadEmails":
                attempt =
                        client.listInboxThreadEmails()
                                .invoke(
                                        call,
                                        JSON.treeToValue(input, ListInboxThreadEmailsInput.class));
                break;
            case "getInboxThreadEmail":
                attempt =
                        client.getInboxThreadEmail()
                                .invoke(
                                        call,
                                        JSON.treeToValue(input, GetInboxThreadEmailInput.class));
                break;
            case "listInboxDrafts":
                attempt =
                        client.listInboxDrafts()
                                .invoke(call, JSON.treeToValue(input, ListInboxDraftsInput.class));
                break;
            case "getInboxDraft":
                attempt =
                        client.getInboxDraft()
                                .invoke(call, JSON.treeToValue(input, GetInboxDraftInput.class));
                break;
            case "listBroadcastRecipients":
                attempt =
                        client.listBroadcastRecipients()
                                .invoke(
                                        call,
                                        JSON.treeToValue(
                                                input, ListBroadcastRecipientsInput.class));
                break;
            case "getContactProperty":
                attempt =
                        client.getContactProperty()
                                .invoke(
                                        call,
                                        JSON.treeToValue(input, GetContactPropertyInput.class));
                break;
            case "listContactProperties":
                attempt =
                        client.listContactProperties()
                                .invoke(
                                        call,
                                        JSON.treeToValue(input, ListContactPropertiesInput.class));
                break;
            case "getEvent":
                attempt =
                        client.getEvent()
                                .invoke(call, JSON.treeToValue(input, GetEventInput.class));
                break;
            case "listEvents":
                attempt =
                        client.listEvents()
                                .invoke(call, JSON.treeToValue(input, ListEventsInput.class));
                break;
            case "getUsage":
                attempt =
                        client.getUsage()
                                .invoke(call, JSON.treeToValue(input, GetUsageInput.class));
                break;
            case "getEmailMetrics":
                attempt =
                        client.getEmailMetrics()
                                .invoke(call, JSON.treeToValue(input, GetEmailMetricsInput.class));
                break;
            case "deleteContact":
                attempt =
                        mutationAttempt(
                                client.deleteContact(),
                                call,
                                JSON.treeToValue(input, DeleteContactInput.class),
                                scenario);
                break;
            case "deleteDomain":
                attempt =
                        mutationAttempt(
                                client.deleteDomain(),
                                call,
                                JSON.treeToValue(input, DeleteDomainInput.class),
                                scenario);
                break;
            case "deleteTopic":
                attempt =
                        mutationAttempt(
                                client.deleteTopic(),
                                call,
                                JSON.treeToValue(input, DeleteTopicInput.class),
                                scenario);
                break;
            case "deleteSegment":
                attempt =
                        mutationAttempt(
                                client.deleteSegment(),
                                call,
                                JSON.treeToValue(input, DeleteSegmentInput.class),
                                scenario);
                break;
            case "deleteContactProperty":
                attempt =
                        mutationAttempt(
                                client.deleteContactProperty(),
                                call,
                                JSON.treeToValue(input, DeleteContactPropertyInput.class),
                                scenario);
                break;
            case "deleteBroadcast":
                attempt =
                        mutationAttempt(
                                client.deleteBroadcast(),
                                call,
                                JSON.treeToValue(input, DeleteBroadcastInput.class),
                                scenario);
                break;
            case "deleteTemplate":
                attempt =
                        mutationAttempt(
                                client.deleteTemplate(),
                                call,
                                JSON.treeToValue(input, DeleteTemplateInput.class),
                                scenario);
                break;
            case "deleteSuppression":
                attempt =
                        mutationAttempt(
                                client.deleteSuppression(),
                                call,
                                JSON.treeToValue(input, DeleteSuppressionInput.class),
                                scenario);
                break;
            case "deleteWebhook":
                attempt =
                        mutationAttempt(
                                client.deleteWebhook(),
                                call,
                                JSON.treeToValue(input, DeleteWebhookInput.class),
                                scenario);
                break;
            case "deleteEvent":
                attempt =
                        mutationAttempt(
                                client.deleteEvent(),
                                call,
                                JSON.treeToValue(input, DeleteEventInput.class),
                                scenario);
                break;
            case "deleteAutomation":
                attempt =
                        mutationAttempt(
                                client.deleteAutomation(),
                                call,
                                JSON.treeToValue(input, DeleteAutomationInput.class),
                                scenario);
                break;
            case "deleteInbox":
                attempt =
                        mutationAttempt(
                                client.deleteInbox(),
                                call,
                                JSON.treeToValue(input, DeleteInboxInput.class),
                                scenario);
                break;
            case "deleteInboxLabel":
                attempt =
                        mutationAttempt(
                                client.deleteInboxLabel(),
                                call,
                                JSON.treeToValue(input, DeleteInboxLabelInput.class),
                                scenario);
                break;
            case "deleteInboxThread":
                attempt =
                        mutationAttempt(
                                client.deleteInboxThread(),
                                call,
                                JSON.treeToValue(input, DeleteInboxThreadInput.class),
                                scenario);
                break;
            case "deleteInboxDraft":
                attempt =
                        mutationAttempt(
                                client.deleteInboxDraft(),
                                call,
                                JSON.treeToValue(input, DeleteInboxDraftInput.class),
                                scenario);
                break;
            case "stopAutomation":
                attempt =
                        mutationAttempt(
                                client.stopAutomation(),
                                call,
                                JSON.treeToValue(input, StopAutomationInput.class),
                                scenario);
                break;
            case "publishTemplate":
                attempt =
                        mutationAttempt(
                                client.publishTemplate(),
                                call,
                                JSON.treeToValue(input, PublishTemplateInput.class),
                                scenario);
                break;
            case "cancelBroadcast":
                attempt =
                        mutationAttempt(
                                client.cancelBroadcast(),
                                call,
                                JSON.treeToValue(input, CancelBroadcastInput.class),
                                scenario);
                break;
            case "verifyDomain":
                attempt =
                        mutationAttempt(
                                client.verifyDomain(),
                                call,
                                JSON.treeToValue(input, VerifyDomainInput.class),
                                scenario);
                break;
            case "cancelScheduledEmail":
                attempt =
                        mutationAttempt(
                                client.cancelScheduledEmail(),
                                call,
                                JSON.treeToValue(input, CancelScheduledEmailInput.class),
                                scenario);
                break;
            case "verifyDomainClaim":
                attempt =
                        mutationAttempt(
                                client.verifyDomainClaim(),
                                call,
                                JSON.treeToValue(input, VerifyDomainClaimInput.class),
                                scenario);
                break;
            case "addContactToSegment":
                attempt =
                        mutationAttempt(
                                client.addContactToSegment(),
                                call,
                                JSON.treeToValue(input, ContactSegmentInput.class),
                                scenario);
                break;
            case "removeContactFromSegment":
                attempt =
                        mutationAttempt(
                                client.removeContactFromSegment(),
                                call,
                                JSON.treeToValue(input, ContactSegmentInput.class),
                                scenario);
                break;
            case "updateContact":
                attempt =
                        mutationAttempt(
                                client.updateContact(),
                                call,
                                JSON.treeToValue(input, UpdateContactInput.class),
                                scenario);
                break;
            case "updateDomain":
                attempt =
                        mutationAttempt(
                                client.updateDomain(),
                                call,
                                JSON.treeToValue(input, UpdateDomainInput.class),
                                scenario);
                break;
            case "updateSegment":
                attempt =
                        mutationAttempt(
                                client.updateSegment(),
                                call,
                                JSON.treeToValue(input, UpdateSegmentInput.class),
                                scenario);
                break;
            case "updateTopic":
                attempt =
                        mutationAttempt(
                                client.updateTopic(),
                                call,
                                JSON.treeToValue(input, UpdateTopicInput.class),
                                scenario);
                break;
            case "updateInboxLabel":
                attempt =
                        mutationAttempt(
                                client.updateInboxLabel(),
                                call,
                                JSON.treeToValue(input, UpdateInboxLabelInput.class),
                                scenario);
                break;
            case "updateInbox":
                attempt =
                        mutationAttempt(
                                client.updateInbox(),
                                call,
                                JSON.treeToValue(input, UpdateInboxInput.class),
                                scenario);
                break;
            case "updateInboxThread":
                attempt =
                        mutationAttempt(
                                client.updateInboxThread(),
                                call,
                                JSON.treeToValue(input, UpdateInboxThreadInput.class),
                                scenario);
                break;
            case "addInboxThreadLabels":
                attempt =
                        mutationAttempt(
                                client.addInboxThreadLabels(),
                                call,
                                JSON.treeToValue(input, ChangeInboxThreadLabelsInput.class),
                                scenario);
                break;
            case "setInboxThreadLabels":
                attempt =
                        mutationAttempt(
                                client.setInboxThreadLabels(),
                                call,
                                JSON.treeToValue(input, ChangeInboxThreadLabelsInput.class),
                                scenario);
                break;
            case "removeInboxThreadLabel":
                attempt =
                        mutationAttempt(
                                client.removeInboxThreadLabel(),
                                call,
                                JSON.treeToValue(input, RemoveInboxThreadLabelInput.class),
                                scenario);
                break;
            case "updateInboxAgent":
                attempt =
                        mutationAttempt(
                                client.updateInboxAgent(),
                                call,
                                JSON.treeToValue(input, UpdateInboxAgentInput.class),
                                scenario);
                break;
            case "updateBroadcast":
                attempt =
                        mutationAttempt(
                                client.updateBroadcast(),
                                call,
                                JSON.treeToValue(input, UpdateBroadcastInput.class),
                                scenario);
                break;
            case "updateWebhook":
                attempt =
                        mutationAttempt(
                                client.updateWebhook(),
                                call,
                                JSON.treeToValue(input, UpdateWebhookInput.class),
                                scenario);
                break;
            case "updateInboxDraft":
                attempt =
                        mutationAttempt(
                                client.updateInboxDraft(),
                                call,
                                JSON.treeToValue(input, UpdateInboxDraftInput.class),
                                scenario);
                break;
            case "updateEvent":
                attempt =
                        mutationAttempt(
                                client.updateEvent(),
                                call,
                                JSON.treeToValue(input, UpdateEventInput.class),
                                scenario);
                break;
            case "updateScheduledEmail":
                attempt =
                        mutationAttempt(
                                client.updateScheduledEmail(),
                                call,
                                JSON.treeToValue(input, UpdateScheduledEmailInput.class),
                                scenario);
                break;
            case "updateContactProperty":
                attempt =
                        mutationAttempt(
                                client.updateContactProperty(),
                                call,
                                JSON.treeToValue(input, UpdateContactPropertyInput.class),
                                scenario);
                break;
            case "updateContactTopics":
                attempt =
                        mutationAttempt(
                                client.updateContactTopics(),
                                call,
                                JSON.treeToValue(input, UpdateContactTopicsInput.class),
                                scenario);
                break;
            case "sendEmail":
                attempt =
                        mutationAttempt(
                                client.sendEmail(),
                                call,
                                JSON.treeToValue(input, SendEmailInput.class),
                                scenario);
                break;
            case "sendBatchEmails":
                attempt =
                        mutationAttempt(
                                client.sendBatchEmails(),
                                call,
                                JSON.treeToValue(input, SendBatchEmailsInput.class),
                                scenario);
                break;
            case "updateTemplate":
                attempt =
                        mutationAttempt(
                                client.updateTemplate(),
                                call,
                                JSON.treeToValue(input, UpdateTemplateInput.class),
                                scenario);
                break;
            case "updateAutomation":
                attempt =
                        mutationAttempt(
                                client.updateAutomation(),
                                call,
                                JSON.treeToValue(input, UpdateAutomationInput.class),
                                scenario);
                break;
            case "batchRemoveSuppressions":
                attempt =
                        mutationAttempt(
                                client.batchRemoveSuppressions(),
                                call,
                                JSON.treeToValue(input, BatchRemoveSuppressionsInput.class),
                                scenario);
                break;
            case "replyInboxThreadEmail":
                attempt =
                        mutationAttempt(
                                client.replyInboxThreadEmail(),
                                call,
                                JSON.treeToValue(input, ReplyInboxThreadEmailInput.class),
                                scenario);
                break;
            case "forwardInboxThreadEmail":
                attempt =
                        mutationAttempt(
                                client.forwardInboxThreadEmail(),
                                call,
                                JSON.treeToValue(input, ForwardInboxThreadEmailInput.class),
                                scenario);
                break;
            case "createInboxDraft":
                attempt =
                        mutationAttempt(
                                client.createInboxDraft(),
                                call,
                                JSON.treeToValue(input, CreateInboxDraftInput.class),
                                scenario);
                break;
            case "sendInboxDraft":
                attempt =
                        mutationAttempt(
                                client.sendInboxDraft(),
                                call,
                                JSON.treeToValue(input, SendInboxDraftInput.class),
                                scenario);
                break;
            case "getLog":
                attempt = client.getLog().invoke(call, JSON.treeToValue(input, GetLogInput.class));
                break;
            case "listLogs":
                attempt =
                        client.listLogs()
                                .invoke(call, JSON.treeToValue(input, ListLogsInput.class));
                break;
            case "listBroadcastClickedLinks":
                attempt =
                        client.listBroadcastClickedLinks()
                                .invoke(
                                        call,
                                        JSON.treeToValue(
                                                input, ListBroadcastClickedLinksInput.class));
                break;
            case "getContact":
                attempt =
                        client.getContact()
                                .invoke(call, JSON.treeToValue(input, GetContactInput.class));
                break;
            case "listContacts":
                attempt =
                        client.listContacts()
                                .invoke(call, JSON.treeToValue(input, ListContactsInput.class));
                break;
            case "getDomain":
                attempt =
                        client.getDomain()
                                .invoke(call, JSON.treeToValue(input, GetDomainInput.class));
                break;
            case "listDomains":
                attempt =
                        client.listDomains()
                                .invoke(call, JSON.treeToValue(input, ListDomainsInput.class));
                break;
            case "getSegment":
                attempt =
                        client.getSegment()
                                .invoke(call, JSON.treeToValue(input, GetSegmentInput.class));
                break;
            case "listSegments":
                attempt =
                        client.listSegments()
                                .invoke(call, JSON.treeToValue(input, ListSegmentsInput.class));
                break;
            case "getTopic":
                attempt =
                        client.getTopic()
                                .invoke(call, JSON.treeToValue(input, GetTopicInput.class));
                break;
            case "listTopics":
                attempt =
                        client.listTopics()
                                .invoke(call, JSON.treeToValue(input, ListTopicsInput.class));
                break;
            case "getBroadcast":
                attempt =
                        client.getBroadcast()
                                .invoke(call, JSON.treeToValue(input, GetBroadcastInput.class));
                break;
            case "listBroadcasts":
                attempt =
                        client.listBroadcasts()
                                .invoke(call, JSON.treeToValue(input, ListBroadcastsInput.class));
                break;
            default:
                throw new AssertionError(operation);
        }
        JsonNode expected = scenario.get("expected");
        assertEquals(expected.get("branch").asText(), attempt.getBranch());
        assertEquals(expected.get("retry").asBoolean(), attempt.isRetry());
        assertFalse(expected.get("uncertain").asBoolean());
        assertEquals(expected.get("retryAfterMs").asLong(), attempt.getRetryAfter().toMillis());
        assertEquals(
                expected.get("failureKind").asText(),
                attempt.getFailure() == null ? "" : attempt.getFailure().getKind().name());
        if (expected.has("output"))
            assertEquals(
                    expected.get("output"),
                    JSON.readTree(JSON.writeValueAsBytes(attempt.getValue())));
        assertEquals(expected.get("requestCount").asInt(), provider.sent);
        assertEquals(provider.exchanges.size(), provider.attempted);
    }

    private static <I, O> void replayLimited(
            Mutation<I, O> operation,
            Call original,
            I input,
            JsonNode scenario,
            RecordedProvider provider)
            throws Exception {
        assertEquals(
                scenario.required("idempotencyKey").asText(),
                operation.idempotencyKey(original.getId(), input));
        JsonNode restored = scenario.get("priorHeartbeat");
        int first = restored == null ? 1 : restored.path("attempt").asInt() + 1;
        JsonNode prior =
                restored != null && restored.has("value") ? restored.get("value") : restored;
        List<JsonNode> expectedAttempts = new java.util.ArrayList<>();
        scenario.path("intermediate").forEach(expectedAttempts::add);
        expectedAttempts.add(scenario.required("expected"));
        for (int index = 0; index < expectedAttempts.size(); index++) {
            JsonNode expected = expectedAttempts.get(index);
            boolean isIntermediate = index + 1 < expectedAttempts.size();
            RecordedStepAttempt attempt = new RecordedStepAttempt(first + index, prior);
            Call call =
                    Call.create(
                            original.getId(),
                            original.getConnection(),
                            original.getOperation(),
                            attempt.context(),
                            operation.definition().getMaxSends());
            try {
                MutationResult<O> result = ConnectorOperations.runMutation(operation, call, input);
                assertFalse(isIntermediate);
                assertFalse(expected.required("retry").asBoolean());
                assertEquals(expected.required("branch").asText(), result.getBranch());
                assertEquals(expected.required("output"), JSON.valueToTree(result.getValue()));
                assertEquals(
                        expected.required("uncertain").asBoolean(),
                        "uncertain".equals(result.getBranch()));
                assertEquals(
                        expected.required("failureKind").asText(),
                        result.getFailure() == null ? "" : result.getFailure().getKind().name());
                assertEquals(0, expected.required("retryAfterMs").asLong());
            } catch (RetryException retry) {
                assertTrue(isIntermediate || expected.required("retry").asBoolean());
                if (!isIntermediate) {
                    assertFalse(expected.required("uncertain").asBoolean());
                    assertEquals("", expected.required("branch").asText());
                }
                assertEquals(
                        expected.required("failureKind").asText(),
                        retry.getFailure().getKind().name());
                assertEquals(
                        expected.required("retryAfterMs").asLong(),
                        retry.getRetryAfter().toMillis());
            }
            if (expected.has("exchangeCount"))
                assertEquals(expected.get("exchangeCount").asInt(), provider.attempted);
            assertEquals(expected.has("heartbeat"), attempt.written != null);
            if (attempt.written != null) {
                JsonNode entries = attempt.written.required("singleDispatchMarkers");
                assertEquals(1, entries.size());
                com.fasterxml.jackson.databind.node.ObjectNode marker =
                        entries.required(original.getId().value()).deepCopy();
                JsonNode expectedMarker = expected.required("heartbeat");
                if (!expectedMarker.has("sendCount") && marker.has("sendCount")) {
                    int implicitCount =
                            expectedMarker.required("attempt").asInt()
                                    - ("claimed".equals(expectedMarker.required("state").asText())
                                            ? 0
                                            : 1);
                    assertEquals(implicitCount, marker.remove("sendCount").intValue());
                }
                assertEquals(expectedMarker, marker);
                prior = attempt.written;
            }
        }
        assertEquals(scenario.required("expected").required("requestCount").asInt(), provider.sent);
        assertEquals(provider.exchanges.size(), provider.attempted);
    }

    private static final class RecordedStepAttempt {
        final int attempt;
        final JsonNode prior;
        JsonNode written;

        RecordedStepAttempt(int attempt, JsonNode prior) {
            this.attempt = attempt;
            this.prior = prior;
        }

        Context context() {
            return (Context)
                    java.lang.reflect.Proxy.newProxyInstance(
                            Context.class.getClassLoader(),
                            new Class<?>[] {Context.class},
                            (proxy, method, arguments) -> {
                                switch (method.getName()) {
                                    case "getAttempt":
                                        return attempt;
                                    case "getAttemptDeadline":
                                        return java.time.Instant.now().plusSeconds(30);
                                    case "getTimeStamp":
                                        return java.time.Instant.now();
                                    case "hasLastHeartbeatValue":
                                        return prior != null;
                                    case "getLastHeartbeatValue":
                                        return JSON.convertValue(prior, (Class<?>) arguments[0]);
                                    case "recordHeartbeat":
                                        written = JSON.valueToTree(arguments[0]);
                                        return null;
                                    case "isCancellationRequested":
                                        return false;
                                    case "hashCode":
                                        return System.identityHashCode(proxy);
                                    case "equals":
                                        return proxy == arguments[0];
                                    case "toString":
                                        return "RecordedStepAttempt";
                                    default:
                                        throw new UnsupportedOperationException(method.getName());
                                }
                            });
        }
    }

    private static final class RecordedProvider implements ProviderHttpTransport {
        final JsonNode exchanges;
        int attempted;
        int sent;
        final String origin;

        RecordedProvider(JsonNode exchanges, String origin) {
            this.exchanges = exchanges;
            this.origin = origin;
        }

        @Override
        public ProviderHttpResponse send(ProviderHttpRequest request) throws IOException {
            JsonNode exchange = exchanges.get(attempted++);
            assertNotNull(exchange, "unexpected request");

            assertEquals(exchange.get("method").asText(), request.getMethod());
            String[] url = request.getUrl().split("\\?", 2);
            assertTrue(url[0].startsWith(origin + "/"));
            assertEquals(exchange.get("path").asText(), java.net.URI.create(url[0]).getPath());
            Map<String, List<String>> parameters = new LinkedHashMap<>();
            if (url.length == 2) {
                for (String pair : url[1].split("&")) {
                    String[] parts = pair.split("=", 2);
                    String key = java.net.URLDecoder.decode(parts[0], "UTF-8");
                    parameters
                            .computeIfAbsent(key, ignored -> new java.util.ArrayList<>())
                            .add(java.net.URLDecoder.decode(parts[1], "UTF-8"));
                }
            }
            assertEquals(
                    exchange.has("query") ? exchange.get("query") : JSON.createObjectNode(),
                    JSON.valueToTree(parameters));
            Map<String, List<String>> headers = new LinkedHashMap<>();
            request.getHeaders()
                    .forEach((name, value) -> headers.put(name, Collections.singletonList(value)));
            if (exchange.required("keyMode").asText().equals("derived")) {
                assertEquals(
                        Collections.singletonList(exchange.required("derivedKey").asText()),
                        headers.remove("Idempotency-Key"));
            } else assertEquals("absent", exchange.required("keyMode").asText());
            assertEquals(exchange.get("requestHeaders"), JSON.valueToTree(headers));
            if (exchange.has("requestBody")) {
                assertNotNull(request.getBody());
                assertEquals(exchange.get("requestBody"), JSON.readTree(request.getBody()));
            } else {
                assertTrue(request.getBody() == null || request.getBody().length == 0);
            }
            if ("before-send".equals(exchange.path("transportFailure").asText()))
                throw new IOException("fixture");
            sent++;
            if ("after-send".equals(exchange.path("transportFailure").asText()))
                throw new IOException("fixture");
            Map<String, List<String>> responseHeaders = new LinkedHashMap<>();
            exchange.path("headers")
                    .fields()
                    .forEachRemaining(entry ->
                            responseHeaders.put(
                                    entry.getKey(),
                                    Collections.singletonList(entry.getValue().asText())));
            return ProviderHttpResponse.buffered(
                    exchange.get("status").asInt(),
                    new ProviderHttpHeaders(responseHeaders),
                    exchange.path("body").asText("").getBytes(StandardCharsets.UTF_8));
        }
    }
}
