// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.resend.AccountReadsModels.*;
import io.superdurable.dexconnectors.resend.AutomationsModels.*;
import io.superdurable.dexconnectors.resend.BroadcastRecipientModels.*;
import io.superdurable.dexconnectors.resend.ContactPropertyModels.*;
import io.superdurable.dexconnectors.resend.ContactsModels.*;
import io.superdurable.dexconnectors.resend.EmailReadsModels.*;
import io.superdurable.dexconnectors.resend.EventModels.*;
import io.superdurable.dexconnectors.resend.InboxMessageModels.*;
import io.superdurable.dexconnectors.resend.InboxesModels.*;
import io.superdurable.dexconnectors.resend.ReportingModels.*;
import io.superdurable.dexconnectors.resend.ResendModels.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionModels.*;
import io.superdurable.dexconnectors.resend.TemplatesModels.*;
import io.superdurable.dexconnectors.resend.WebhooksModels.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;
import java.util.function.BiFunction;
import java.util.function.Function;

/** Bind read-only Resend operations to per-attempt credentials and a bounded transport. */
public final class ResendClient {
    private static final String ORIGIN = "https://api.resend.com";
    private static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final Map<String, QueryDefinition> DEFINITIONS =
            loadDefinitions(QueryDefinition.class);
    private static final Map<String, MutationDefinition> DELETIONS =
            loadDefinitions(MutationDefinition.class);
    private final String baseUrl;
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final int maxResponseBytes;

    /** Use the public Resend endpoint with a 15-second timeout and 2 MiB response limit. */
    public ResendClient(CredentialProvider<SecretString> credentials) {
        this(
                ORIGIN,
                credentials,
                new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
                2_097_152);
    }

    /** Bind a compatible API base URL, per-call key source, transport, and positive byte limit. */
    public ResendClient(
            String baseUrl,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl);
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Resend response limit must be positive");
        this.maxResponseBytes = maxResponseBytes;
    }

    /**
     * Load settings and resolve each request's private API key from the selected project
     * connection.
     */
    public static ResendClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "resend".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Resend connection is missing"));
        if (!"resend".equals(selected.getProvider()))
            throw new IllegalArgumentException("Resend connection provider differs");
        String baseUrl = "https://api.resend.com";
        long timeout = 15000000000L;
        int limit = 2_097_152;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Resend base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isIntegralNumber()
                            && value.canConvertToLong()
                            && value.longValue() == 0) break;
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() <= 0)
                        throw new IllegalArgumentException("Invalid Resend timeout setting");
                    timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isIntegralNumber()
                            && value.canConvertToInt()
                            && value.intValue() == 0) break;
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Resend response limit");
                    limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Resend configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("resend", connectionName),
                        material -> {
                            if (material.size() != 1 || !material.path("api_key").isTextual())
                                throw new IllegalArgumentException("Resend API key is missing");
                            return new SecretString(material.get("api_key").textValue());
                        },
                        null);
        return new ResendClient(
                baseUrl,
                provider,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Bind the getEmail query using this client's settings. */
    public Query<GetEmailInput, Email> getEmail() {
        return new ResourceQuery<>(
                "getEmail",
                "found",
                new Email("", "", Collections.emptyList(), "", ""),
                input ->
                        input == null || input.id.isEmpty()
                                ? null
                                : "/emails/" + encodedSegment(input.id),
                fields -> {
                    Email value = decodeEmail(fields);
                    if (value.id.isEmpty())
                        throw new IllegalArgumentException("incomplete Resend resource");
                    return value;
                });
    }

    /** Bind the listEmails query using this client's settings. */
    public Query<ListEmailsInput, EmailPage> listEmails() {
        return new ResourceQuery<>(
                "listEmails",
                "listed",
                new EmailPage(Collections.emptyList(), false),
                input -> {
                    if (input == null) return null;
                    String query = pageQuery(input.limit, input.after, false);
                    return query == null ? null : "/emails" + query;
                },
                fields ->
                        new EmailPage(
                                page(fields, ResendClient::decodeEmail), flag(fields, "has_more")));
    }

    /** Bind the getContact query using this client's settings. */
    public Query<GetContactInput, Contact> getContact() {
        return new ResourceQuery<>(
                "getContact",
                "found",
                new Contact("", "", "", "", false),
                input ->
                        input == null || isBlank(input.idOrEmail)
                                ? null
                                : "/contacts/" + encodedSegment(input.idOrEmail),
                fields -> {
                    Contact value = decodeContact(fields);
                    if (value.id.isEmpty() || value.email.isEmpty())
                        throw new IllegalArgumentException("incomplete Resend resource");
                    return value;
                });
    }

    /** Bind the listContacts query using this client's settings. */
    public Query<ListContactsInput, ContactPage> listContacts() {
        return new ResourceQuery<>(
                "listContacts",
                "listed",
                new ContactPage(Collections.emptyList(), false),
                input -> {
                    if (input == null) return null;
                    String query = pageQuery(input.limit, input.after, false);
                    return query == null ? null : "/contacts" + query;
                },
                fields ->
                        new ContactPage(
                                page(fields, ResendClient::decodeContact),
                                flag(fields, "has_more")));
    }

    /** Bind the getDomain query using this client's settings. */
    public Query<GetDomainInput, Domain> getDomain() {
        return new ResourceQuery<>(
                "getDomain",
                "found",
                new Domain("", "", ""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/domains/" + encodedSegment(input.id),
                fields -> {
                    Domain value = decodeDomain(fields);
                    if (value.id.isEmpty() || value.name.isEmpty())
                        throw new IllegalArgumentException("incomplete Resend resource");
                    return value;
                });
    }

    /** Bind the listDomains query using this client's settings. */
    public Query<ListDomainsInput, DomainPage> listDomains() {
        return new ResourceQuery<>(
                "listDomains",
                "listed",
                new DomainPage(Collections.emptyList(), false),
                input -> {
                    if (input == null) return null;
                    String query = pageQuery(input.limit, input.after, true);
                    return query == null ? null : "/domains" + query;
                },
                fields ->
                        new DomainPage(
                                page(fields, ResendClient::decodeDomain),
                                flag(fields, "has_more")));
    }

    /** Bind the getSegment query using this client's settings. */
    public Query<GetSegmentInput, Segment> getSegment() {
        return new ResourceQuery<>(
                "getSegment",
                "found",
                new Segment("", ""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/segments/" + encodedSegment(input.id),
                fields -> {
                    Segment value = decodeSegment(fields);
                    if (value.id.isEmpty() || value.name.isEmpty())
                        throw new IllegalArgumentException("incomplete Resend resource");
                    return value;
                });
    }

    /** Bind the listSegments query using this client's settings. */
    public Query<ListSegmentsInput, SegmentPage> listSegments() {
        return new ResourceQuery<>(
                "listSegments",
                "listed",
                new SegmentPage(Collections.emptyList(), false),
                input -> {
                    if (input == null) return null;
                    String query = pageQuery(input.limit, input.after, false);
                    return query == null ? null : "/segments" + query;
                },
                fields ->
                        new SegmentPage(
                                page(fields, ResendClient::decodeSegment),
                                flag(fields, "has_more")));
    }

    /** Bind the getTopic query using this client's settings. */
    public Query<GetTopicInput, Topic> getTopic() {
        return new ResourceQuery<>(
                "getTopic",
                "found",
                new Topic("", "", "", "", ""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/topics/" + encodedSegment(input.id),
                fields -> {
                    Topic value = decodeTopic(fields);
                    if (value.id.isEmpty() || value.name.isEmpty())
                        throw new IllegalArgumentException("incomplete Resend resource");
                    return value;
                });
    }

    /** Bind the listTopics query using this client's settings. */
    public Query<ListTopicsInput, TopicPage> listTopics() {
        return new ResourceQuery<>(
                "listTopics",
                "listed",
                new TopicPage(Collections.emptyList(), false),
                input -> {
                    if (input == null) return null;
                    String query = pageQuery(input.limit, input.after, false);
                    return query == null ? null : "/topics" + query;
                },
                fields ->
                        new TopicPage(
                                page(fields, ResendClient::decodeTopic), flag(fields, "has_more")));
    }

    /** Bind the getBroadcast query using this client's settings. */
    public Query<GetBroadcastInput, Broadcast> getBroadcast() {
        return new ResourceQuery<>(
                "getBroadcast",
                "found",
                new Broadcast("", "", "", "", "", "", "", "", "", ""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/broadcasts/" + encodedSegment(input.id),
                fields -> {
                    Broadcast value = decodeBroadcast(fields);
                    if (value.id.isEmpty())
                        throw new IllegalArgumentException("incomplete Resend resource");
                    return value;
                });
    }

    /** Bind the listBroadcasts query using this client's settings. */
    public Query<ListBroadcastsInput, BroadcastPage> listBroadcasts() {
        return new ResourceQuery<>(
                "listBroadcasts",
                "listed",
                new BroadcastPage(Collections.emptyList(), false),
                input -> {
                    if (input == null) return null;
                    String query = pageQuery(input.limit, input.after, false);
                    return query == null ? null : "/broadcasts" + query;
                },
                fields ->
                        new BroadcastPage(
                                page(fields, ResendClient::decodeBroadcast),
                                flag(fields, "has_more")));
    }

    <I, O> Query<I, O> resourceQuery(
            String operation,
            String success,
            O empty,
            Function<I, String> route,
            Function<JsonNode, O> decode) {
        return new ResourceQuery<>(operation, success, empty, route, decode);
    }

    <I, O> Query<I, O> projectedResourceQuery(
            String operation,
            String success,
            O empty,
            Function<I, String> route,
            BiFunction<I, JsonNode, O> decode) {
        return new ResourceQuery<>(operation, success, empty, route, decode);
    }

    static JsonNode untypedJSON(JsonNode value) {
        if (value == null || value.isNull())
            return com.fasterxml.jackson.databind.node.NullNode.getInstance();
        com.fasterxml.jackson.databind.node.JsonNodeFactory json =
                com.fasterxml.jackson.databind.node.JsonNodeFactory.instance;
        if (value.isObject()) {
            com.fasterxml.jackson.databind.node.ObjectNode result = json.objectNode();
            value.fields()
                    .forEachRemaining(
                            entry -> result.set(entry.getKey(), untypedJSON(entry.getValue())));
            return result;
        }
        if (value.isArray()) {
            com.fasterxml.jackson.databind.node.ArrayNode result = json.arrayNode();
            value.forEach(item -> result.add(untypedJSON(item)));
            return result;
        }
        if (!value.isNumber()) return value;
        double number = value.doubleValue();
        if (!Double.isFinite(number)) throw new IllegalArgumentException("Invalid Resend number");
        if (Math.rint(number) == number && Math.abs(number) < 1e21)
            return json.numberNode(java.math.BigDecimal.valueOf(number).toBigIntegerExact());
        return json.numberNode(number);
    }

    static long integer(JsonNode value) {
        if (value == null || value.isNull()) return 0;
        if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("invalid Resend integer");
        return value.longValue();
    }

    static String optionalText(JsonNode value) {
        return value == null || value.isNull() ? null : text(value);
    }

    static JsonNode object(JsonNode value) {
        if (value == null || value.isNull())
            return com.fasterxml.jackson.databind.node.NullNode.getInstance();
        if (!value.isObject()) throw new IllegalArgumentException("invalid Resend record");
        return value;
    }

    static <O> List<O> records(JsonNode rows, boolean required, Function<JsonNode, O> decode) {
        if (!required && (rows == null || rows.isNull())) return Collections.emptyList();
        if (rows == null || !rows.isArray())
            throw new IllegalArgumentException("invalid Resend array");
        List<O> values = new ArrayList<>();
        rows.forEach(row -> values.add(decode.apply(row)));
        return values;
    }

    /** Bind the getTemplate query using this client's settings. */
    public Query<GetTemplateInput, Template> getTemplate() {
        return TemplatesQueries.getTemplate(this);
    }

    /** Bind the listTemplates query using this client's settings. */
    public Query<ListTemplatesInput, TemplatePage> listTemplates() {
        return TemplatesQueries.listTemplates(this);
    }

    /** Bind the getWebhook query using this client's settings. */
    public Query<GetWebhookInput, Webhook> getWebhook() {
        return WebhooksQueries.getWebhook(this);
    }

    /** Bind the listWebhooks query using this client's settings. */
    public Query<ListWebhooksInput, WebhookPage> listWebhooks() {
        return WebhooksQueries.listWebhooks(this);
    }

    /** Bind the getWebhookEvent query using this client's settings. */
    public Query<GetWebhookEventInput, WebhookEvent> getWebhookEvent() {
        return WebhooksQueries.getWebhookEvent(this);
    }

    /** Bind the listWebhookEvents query using this client's settings. */
    public Query<ListWebhookEventsInput, WebhookEventPage> listWebhookEvents() {
        return WebhooksQueries.listWebhookEvents(this);
    }

    /** Bind the listWebhookEventAttempts query using this client's settings. */
    public Query<ListWebhookEventAttemptsInput, WebhookEventAttemptPage>
            listWebhookEventAttempts() {
        return WebhooksQueries.listWebhookEventAttempts(this);
    }

    /** Bind the getInbox query using this client's settings. */
    public Query<GetInboxInput, Inbox> getInbox() {
        return InboxesQueries.getInbox(this);
    }

    /** Bind the listInboxes query using this client's settings. */
    public Query<ListInboxesInput, InboxPage> listInboxes() {
        return InboxesQueries.listInboxes(this);
    }

    /** Bind the getInboxThread query using this client's settings. */
    public Query<GetInboxThreadInput, InboxThreadReference> getInboxThread() {
        return InboxesQueries.getInboxThread(this);
    }

    /** Bind the listInboxLabels query using this client's settings. */
    public Query<ListInboxLabelsInput, InboxLabelList> listInboxLabels() {
        return InboxesQueries.listInboxLabels(this);
    }

    /** Bind the getInboxAgent query using this client's settings. */
    public Query<GetInboxAgentInput, InboxAgentSettings> getInboxAgent() {
        return InboxesQueries.getInboxAgent(this);
    }

    /** Bind the getAutomation query using this client's settings. */
    public Query<GetAutomationInput, Automation> getAutomation() {
        return AutomationsQueries.getAutomation(this);
    }

    /** Bind the listAutomations query using this client's settings. */
    public Query<ListAutomationsInput, AutomationPage> listAutomations() {
        return AutomationsQueries.listAutomations(this);
    }

    /** Bind the getAutomationRun query using this client's settings. */
    public Query<GetAutomationRunInput, AutomationRun> getAutomationRun() {
        return AutomationsQueries.getAutomationRun(this);
    }

    /** Bind the listAutomationRuns query using this client's settings. */
    public Query<ListAutomationRunsInput, AutomationRunPage> listAutomationRuns() {
        return AutomationsQueries.listAutomationRuns(this);
    }

    /** Bind the getContactImport query using this client's settings. */
    public Query<GetContactImportInput, ContactImport> getContactImport() {
        return ContactsQueries.getContactImport(this);
    }

    /** Bind the listContactImports query using this client's settings. */
    public Query<ListContactImportsInput, ContactImportPage> listContactImports() {
        return ContactsQueries.listContactImports(this);
    }

    /** Bind the listContactSegments query using this client's settings. */
    public Query<ListContactSegmentsInput, SegmentPage> listContactSegments() {
        return ContactsQueries.listContactSegments(this);
    }

    /** Bind the listSegmentContacts query using this client's settings. */
    public Query<ListSegmentContactsInput, ContactPage> listSegmentContacts() {
        return ContactsQueries.listSegmentContacts(this);
    }

    /** Bind the getContactTopics query using this client's settings. */
    public Query<GetContactTopicsInput, ContactTopicPage> getContactTopics() {
        return ContactsQueries.getContactTopics(this);
    }

    /** Bind the getSuppression query using this client's settings. */
    public Query<GetSuppressionInput, Suppression> getSuppression() {
        return ContactsQueries.getSuppression(this);
    }

    /** Bind the listSuppressions query using this client's settings. */
    public Query<ListSuppressionsInput, SuppressionPage> listSuppressions() {
        return ContactsQueries.listSuppressions(this);
    }

    /** Bind the getReceivedEmail query using this client's settings. */
    public Query<GetReceivedEmailInput, ReceivedEmail> getReceivedEmail() {
        return EmailReadsQueries.getReceivedEmail(this);
    }

    /** Bind the listReceivedEmails query using this client's settings. */
    public Query<ListReceivedEmailsInput, ReceivedEmailPage> listReceivedEmails() {
        return EmailReadsQueries.listReceivedEmails(this);
    }

    /** Bind the getEmailAttachment query using this client's settings. */
    public Query<GetEmailAttachmentInput, EmailAttachment> getEmailAttachment() {
        return EmailReadsQueries.getEmailAttachment(this);
    }

    /** Bind the listEmailAttachments query using this client's settings. */
    public Query<ListEmailAttachmentsInput, EmailAttachmentPage> listEmailAttachments() {
        return EmailReadsQueries.listEmailAttachments(this);
    }

    /** Bind the getReceivedEmailAttachment query using this client's settings. */
    public Query<GetReceivedEmailAttachmentInput, EmailAttachment> getReceivedEmailAttachment() {
        return EmailReadsQueries.getReceivedEmailAttachment(this);
    }

    /** Bind the listReceivedEmailAttachments query using this client's settings. */
    public Query<ListReceivedEmailAttachmentsInput, EmailAttachmentPage>
            listReceivedEmailAttachments() {
        return EmailReadsQueries.listReceivedEmailAttachments(this);
    }

    /** Bind the getDomainClaim query using this client's settings. */
    public Query<GetDomainClaimInput, DomainClaim> getDomainClaim() {
        return AccountReadsQueries.getDomainClaim(this);
    }

    /** Bind the listInboxThreads Query to this client. */
    public Query<ListInboxThreadsInput, InboxThreadPage> listInboxThreads() {
        return InboxMessageQueries.listInboxThreads(this);
    }

    /** Bind the searchInboxThreads Query to this client. */
    public Query<SearchInboxThreadsInput, InboxThreadPage> searchInboxThreads() {
        return InboxMessageQueries.searchInboxThreads(this);
    }

    /** Bind the listInboxThreadEmails Query to this client. */
    public Query<ListInboxThreadEmailsInput, InboxThreadEmailPage> listInboxThreadEmails() {
        return InboxMessageQueries.listInboxThreadEmails(this);
    }

    /** Bind the getInboxThreadEmail Query to this client. */
    public Query<GetInboxThreadEmailInput, InboxThreadEmail> getInboxThreadEmail() {
        return InboxMessageQueries.getInboxThreadEmail(this);
    }

    /** Bind the listInboxDrafts Query to this client. */
    public Query<ListInboxDraftsInput, InboxDraftPage> listInboxDrafts() {
        return InboxMessageQueries.listInboxDrafts(this);
    }

    /** Bind the getInboxDraft Query to this client. */
    public Query<GetInboxDraftInput, InboxDraft> getInboxDraft() {
        return InboxMessageQueries.getInboxDraft(this);
    }

    /** Bind the listBroadcastRecipients Query to this client. */
    public Query<ListBroadcastRecipientsInput, BroadcastRecipientPage> listBroadcastRecipients() {
        return BroadcastRecipientQueries.listBroadcastRecipients(this);
    }

    /** Bind the getContactProperty Query to this client. */
    public Query<GetContactPropertyInput, ContactProperty> getContactProperty() {
        return ContactPropertyQueries.getContactProperty(this);
    }

    /** Bind the listContactProperties Query to this client. */
    public Query<ListContactPropertiesInput, ContactPropertyPage> listContactProperties() {
        return ContactPropertyQueries.listContactProperties(this);
    }

    /** Bind the getEvent Query to this client. */
    public Query<GetEventInput, Event> getEvent() {
        return EventQueries.getEvent(this);
    }

    /** Bind the listEvents Query to this client. */
    public Query<ListEventsInput, EventPage> listEvents() {
        return EventQueries.listEvents(this);
    }

    /** Bind the getUsage Query to this client. */
    public Query<GetUsageInput, AccountUsage> getUsage() {
        return ReportingQueries.getUsage(this);
    }

    /** Bind the getEmailMetrics Query to this client. */
    public Query<GetEmailMetricsInput, EmailMetrics> getEmailMetrics() {
        return ReportingQueries.getEmailMetrics(this);
    }

    /** Bind the deleteContact mutation to this client. */
    public Mutation<DeleteContactInput, DeletedContact> deleteContact() {
        return new ResourceDeletion<>(
                "deleteContact",
                new DeletedContact("", false),
                input ->
                        input == null || isBlank(input.idOrEmail)
                                ? null
                                : "/contacts/" + escape(input.idOrEmail, false),
                "contact",
                true,
                DeletedContact::new);
    }

    /** Bind the deleteDomain mutation to this client. */
    public Mutation<DeleteDomainInput, DeletedDomain> deleteDomain() {
        return new ResourceDeletion<>(
                "deleteDomain",
                new DeletedDomain("", false),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/domains/" + escape(input.id, false),
                "id",
                true,
                DeletedDomain::new);
    }

    /** Bind the deleteTopic mutation to this client. */
    public Mutation<DeleteTopicInput, DeletedTopic> deleteTopic() {
        return new ResourceDeletion<>(
                "deleteTopic",
                new DeletedTopic("", false),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/topics/" + escape(input.id, false),
                "id",
                true,
                DeletedTopic::new);
    }

    /** Bind the deleteSegment mutation to this client. */
    public Mutation<DeleteSegmentInput, DeletedSegment> deleteSegment() {
        return new ResourceDeletion<>(
                "deleteSegment",
                new DeletedSegment("", false),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/segments/" + escape(input.id, false),
                "id",
                true,
                DeletedSegment::new);
    }

    /** Bind the deleteContactProperty mutation to this client. */
    public Mutation<DeleteContactPropertyInput, DeletedContactProperty> deleteContactProperty() {
        return new ResourceDeletion<>(
                "deleteContactProperty",
                new DeletedContactProperty("", false),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/contact-properties/" + escape(input.id, false),
                "id",
                true,
                DeletedContactProperty::new);
    }

    /** Bind the deleteBroadcast mutation to this client. */
    public Mutation<DeleteBroadcastInput, DeletedBroadcast> deleteBroadcast() {
        return new ResourceDeletion<>(
                "deleteBroadcast",
                new DeletedBroadcast("", false),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/broadcasts/" + escape(input.id, false),
                "id",
                true,
                DeletedBroadcast::new);
    }

    /** Bind the deleteTemplate mutation to this client. */
    public Mutation<DeleteTemplateInput, DeletedTemplate> deleteTemplate() {
        return new ResourceDeletion<>(
                "deleteTemplate",
                new DeletedTemplate("", false),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/templates/" + escape(input.id, false),
                "id",
                true,
                DeletedTemplate::new);
    }

    /** Bind the deleteSuppression mutation to this client. */
    public Mutation<DeleteSuppressionInput, DeletedSuppression> deleteSuppression() {
        return new ResourceDeletion<>(
                "deleteSuppression",
                new DeletedSuppression("", false),
                input ->
                        input == null || isBlank(input.suppression)
                                ? null
                                : "/suppressions/" + escape(input.suppression, false),
                "id",
                true,
                DeletedSuppression::new);
    }

    /** Bind the deleteWebhook mutation to this client. */
    public Mutation<DeleteWebhookInput, DeletedWebhook> deleteWebhook() {
        return new ResourceDeletion<>(
                "deleteWebhook",
                new DeletedWebhook("", false),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/webhooks/" + escape(input.id, false),
                "id",
                true,
                DeletedWebhook::new);
    }

    /** Bind the deleteEvent mutation to this client. */
    public Mutation<DeleteEventInput, DeletedEvent> deleteEvent() {
        return new ResourceDeletion<>(
                "deleteEvent",
                new DeletedEvent("", false),
                input ->
                        input == null || isBlank(input.identifier)
                                ? null
                                : "/events/" + escape(input.identifier, false),
                "id",
                true,
                DeletedEvent::new);
    }

    /** Bind the deleteAutomation mutation to this client. */
    public Mutation<DeleteAutomationInput, DeletedAutomation> deleteAutomation() {
        return new ResourceDeletion<>(
                "deleteAutomation",
                new DeletedAutomation("", false),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/automations/" + escape(input.id, false),
                "id",
                true,
                DeletedAutomation::new);
    }

    /** Bind the deleteInbox mutation to this client. */
    public Mutation<DeleteInboxInput, DeletedInbox> deleteInbox() {
        return new ResourceDeletion<>(
                "deleteInbox",
                new DeletedInbox("", false),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/inboxes/" + escape(input.id, false),
                "id",
                true,
                DeletedInbox::new);
    }

    /** Bind the deleteInboxLabel mutation to this client. */
    public Mutation<DeleteInboxLabelInput, DeletedInboxLabel> deleteInboxLabel() {
        return new ResourceDeletion<>(
                "deleteInboxLabel",
                new DeletedInboxLabel("", false),
                input ->
                        input == null || isBlank(input.inboxId) || isBlank(input.labelId)
                                ? null
                                : "/inboxes/"
                                        + escape(input.inboxId, false)
                                        + "/labels/"
                                        + escape(input.labelId, false),
                "id",
                true,
                DeletedInboxLabel::new);
    }

    /** Bind the deleteInboxThread mutation to this client. */
    public Mutation<DeleteInboxThreadInput, DeletedInboxThread> deleteInboxThread() {
        return new ResourceDeletion<>(
                "deleteInboxThread",
                new DeletedInboxThread("", false),
                input ->
                        input == null || isBlank(input.inboxId) || isBlank(input.threadId)
                                ? null
                                : "/inboxes/"
                                        + escape(input.inboxId, false)
                                        + "/threads/"
                                        + escape(input.threadId, false),
                "id",
                false,
                DeletedInboxThread::new);
    }

    /** Bind the deleteInboxDraft mutation to this client. */
    public Mutation<DeleteInboxDraftInput, DeletedInboxDraft> deleteInboxDraft() {
        return new ResourceDeletion<>(
                "deleteInboxDraft",
                new DeletedInboxDraft("", false),
                input ->
                        input == null || isBlank(input.inboxId) || isBlank(input.draftId)
                                ? null
                                : "/inboxes/"
                                        + escape(input.inboxId, false)
                                        + "/drafts/"
                                        + escape(input.draftId, false),
                "id",
                true,
                DeletedInboxDraft::new);
    }

    /** Bind the getLog query using this client's settings. */
    public Query<GetLogInput, RequestLog> getLog() {
        return AccountReadsQueries.getLog(this);
    }

    /** Bind the listLogs query using this client's settings. */
    public Query<ListLogsInput, RequestLogPage> listLogs() {
        return AccountReadsQueries.listLogs(this);
    }

    /** Bind the listBroadcastClickedLinks query using this client's settings. */
    public Query<ListBroadcastClickedLinksInput, BroadcastClickedLinkPage>
            listBroadcastClickedLinks() {
        return AccountReadsQueries.listBroadcastClickedLinks(this);
    }

    private final class ResourceDeletion<I, O> implements Mutation<I, O> {
        private final String operation;
        private final O empty;
        private final Function<I, String> path;
        private final String identifierField;
        private final boolean requireDeleted;
        private final BiFunction<String, Boolean, O> acknowledgement;

        ResourceDeletion(
                String operation,
                O empty,
                Function<I, String> path,
                String identifierField,
                boolean requireDeleted,
                BiFunction<String, Boolean, O> acknowledgement) {
            this.operation = operation;
            this.empty = empty;
            this.path = path;
            this.identifierField = identifierField;
            this.requireDeleted = requireDeleted;
            this.acknowledgement = acknowledgement;
        }

        public MutationDefinition definition() {
            return DELETIONS.get(operation);
        }

        public String idempotencyKey(CallId id, I input) {
            return id.value();
        }

        public MutationAttempt<O> invoke(Call call, I input) throws InterruptedException {
            String route = path.apply(input);
            if (route == null)
                return failed(
                        "defect", FailureKind.VALIDATION, "invalid Resend resource identifier");
            try (ProviderHttpResponse response =
                    transport.send(resourceRequest(call, "DELETE", route))) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500) {
                    Duration delay =
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now());
                    return status == 429
                            ? retry(
                                    FailureKind.RATE_LIMIT,
                                    "provider rate limited the request",
                                    delay)
                            : retry(
                                    FailureKind.AVAILABILITY,
                                    "provider is temporarily unavailable",
                                    delay);
                }
                if (status < 200 || status > 202) {
                    if ((status == 400
                                    || status == 401
                                    || status == 403
                                    || status == 404
                                    || status == 411
                                    || status == 413
                                    || status == 414
                                    || status == 415
                                    || status == 422)
                            && hasRefusalName(response)) {
                        if (status == 404)
                            return failed(
                                    "notFound",
                                    FailureKind.NOT_FOUND,
                                    "provider resource was not found");
                        return failed(
                                "providerRejected",
                                FailureKind.PROVIDER_REJECTION,
                                "provider rejected the request with HTTP " + status);
                    }
                    return retry(
                            FailureKind.AVAILABILITY,
                            "provider answered HTTP " + status + ", so the outcome is unknown",
                            Duration.ZERO);
                }
                byte[] body = response.readBoundedBody(maxResponseBytes);
                try {
                    JsonNode fields = JSON.readTree(new String(body, StandardCharsets.UTF_8));
                    if (fields == null || !fields.isObject()) throw new IllegalArgumentException();
                    String id = text(field(fields, identifierField));
                    boolean deleted = flag(fields, "deleted");
                    if (id.isEmpty() || (requireDeleted && !deleted))
                        throw new IllegalArgumentException();
                    return MutationAttempt.branch(
                            "deleted", acknowledgement.apply(id, deleted), Receipt.empty());
                } catch (IOException | IllegalArgumentException malformed) {
                    return retry(
                            FailureKind.PROTOCOL,
                            "provider response is incomplete or malformed",
                            Duration.ZERO);
                }
            } catch (ResourceCredentialFailure unavailable) {
                if (unavailable.kind == FailureKind.AUTHENTICATION)
                    return failed("defect", unavailable.kind, unavailable.getMessage());
                return retry(unavailable.kind, unavailable.getMessage(), Duration.ZERO);
            } catch (BodyTooLargeException oversized) {
                return retry(
                        FailureKind.RESPONSE_TOO_LARGE,
                        "provider response exceeded the configured limit",
                        Duration.ZERO);
            } catch (IOException interrupted) {
                return retry(FailureKind.AVAILABILITY, "provider request failed", Duration.ZERO);
            }
        }

        private boolean hasRefusalName(ProviderHttpResponse response) {
            try {
                JsonNode fields =
                        JSON.readTree(
                                new String(
                                        response.readBoundedBody(maxResponseBytes),
                                        StandardCharsets.UTF_8));
                return fields != null
                        && fields.isObject()
                        && !text(field(fields, "name")).isEmpty()
                        && text(field(fields, "id")).isEmpty();
            } catch (IOException | IllegalArgumentException malformed) {
                return false;
            }
        }

        private MutationAttempt<O> failed(String branch, FailureKind kind, String message) {
            return MutationAttempt.branch(
                    branch,
                    empty,
                    Receipt.empty(),
                    new Failure(kind, "resend", operation, message));
        }

        private MutationAttempt<O> retry(FailureKind kind, String message, Duration delay) {
            return MutationAttempt.retry(new Failure(kind, "resend", operation, message), delay);
        }
    }

    private final class ResourceQuery<I, O> implements Query<I, O> {
        private final String operation;
        private final String success;
        private final O empty;
        private final Function<I, String> path;
        private final BiFunction<I, JsonNode, O> decode;

        ResourceQuery(
                String operation,
                String success,
                O empty,
                Function<I, String> path,
                Function<JsonNode, O> decode) {
            this(operation, success, empty, path, (input, fields) -> decode.apply(fields));
        }

        ResourceQuery(
                String operation,
                String success,
                O empty,
                Function<I, String> path,
                BiFunction<I, JsonNode, O> decode) {
            this.operation = operation;
            this.success = success;
            this.empty = empty;
            this.path = path;
            this.decode = decode;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITIONS.get(operation);
        }

        @Override
        public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
            String route = path.apply(input);
            if (route == null)
                return failed("defect", FailureKind.VALIDATION, "invalid Resend query input");
            try (ProviderHttpResponse response =
                    transport.send(resourceRequest(call, "GET", route))) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500) {
                    Duration delay =
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now());
                    return status == 429
                            ? retry(
                                    FailureKind.RATE_LIMIT,
                                    "provider rate limited the request",
                                    delay)
                            : retry(
                                    FailureKind.AVAILABILITY,
                                    "provider is temporarily unavailable",
                                    delay);
                }
                if (status == 404
                        && definition().getBranches().stream()
                                .anyMatch(branch -> branch.getId().equals("notFound")))
                    return failed(
                            "notFound", FailureKind.NOT_FOUND, "provider resource was not found");
                if (status != 200)
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "provider rejected the request with HTTP " + status);
                byte[] body = response.readBoundedBody(maxResponseBytes);
                try {
                    JsonNode fields = JSON.readTree(new String(body, StandardCharsets.UTF_8));
                    if (fields == null || !fields.isObject())
                        throw new IllegalArgumentException("expected Resend object");
                    return QueryAttempt.branch(
                            success, decode.apply(input, fields), Receipt.empty());
                } catch (IOException | IllegalArgumentException malformed) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "provider response is incomplete or malformed");
                }
            } catch (ResourceCredentialFailure unavailable) {
                if (unavailable.kind == FailureKind.AUTHENTICATION)
                    return failed("defect", unavailable.kind, unavailable.getMessage());
                return retry(unavailable.kind, unavailable.getMessage(), Duration.ZERO);
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "provider response exceeded the configured limit");
            } catch (IOException transportError) {
                return retry(FailureKind.AVAILABILITY, "provider request failed", Duration.ZERO);
            }
        }

        private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
            return QueryAttempt.branch(
                    branch,
                    empty,
                    Receipt.empty(),
                    new Failure(kind, "resend", operation, message));
        }

        private QueryAttempt<O> retry(FailureKind kind, String message, Duration delay) {
            return QueryAttempt.retry(new Failure(kind, "resend", operation, message), delay);
        }
    }

    private ProviderHttpRequest resourceRequest(Call call, String method, String route)
            throws ResourceCredentialFailure, InterruptedException {
        SecretString key;
        try {
            key = credentials.resolve(call);
        } catch (IOException | RuntimeException err) {
            if (terminalCredential(err))
                throw new ResourceCredentialFailure(
                        FailureKind.AUTHENTICATION, "connection credentials are invalid");
            throw new ResourceCredentialFailure(
                    FailureKind.AVAILABILITY, "connection credentials are temporarily unavailable");
        }
        if (key == null
                || isBlank(key.reveal())
                || !ProviderHttp.isHeaderSafeCredential(key.reveal())) {
            throw new ResourceCredentialFailure(
                    FailureKind.AUTHENTICATION, "connection credentials are invalid");
        }
        return ProviderHttpRequest.newBuilder(method, baseUrl + route)
                .header("Authorization", "Bearer " + key.reveal())
                .header("Accept", "application/json")
                .header("User-Agent", "superdurable-resend/0.1")
                .build();
    }

    private static final class ResourceCredentialFailure extends Exception {
        private final FailureKind kind;

        ResourceCredentialFailure(FailureKind kind, String message) {
            super(message);
            this.kind = kind;
        }
    }

    private static boolean terminalCredential(Throwable error) {
        Set<Throwable> visited =
                Collections.newSetFromMap(new IdentityHashMap<Throwable, Boolean>());
        for (Throwable cause = error;
                cause != null && visited.add(cause);
                cause = cause.getCause()) {
            if (cause instanceof ReauthorizationRequiredException
                    || cause instanceof ObjectNotFoundException
                    || cause instanceof ConnectionNotSelectedException
                    || cause instanceof CredentialBrokerRejectedException) return true;
            if (cause instanceof IllegalArgumentException
                    && ("project credential decoding failed".equals(cause.getMessage())
                            || "shared project credential decoding failed"
                                    .equals(cause.getMessage()))) return true;
        }
        return false;
    }

    static boolean isBlank(String value) {
        return value == null
                || value.codePoints()
                        .allMatch(c -> c >= 9 && c <= 13 || c == 0x85 || Character.isSpaceChar(c));
    }

    static String encodedSegment(String value) {
        return escape(value, false);
    }

    static String pageQuery(long limit, String after, boolean needsLimit) {
        if (limit < 0 || limit > 100 || needsLimit && limit == 0 && !after.isEmpty()) return null;
        List<String> fields = new ArrayList<>();
        if (!after.isEmpty()) fields.add("after=" + escape(after, true));
        if (limit != 0) fields.add("limit=" + limit);
        return fields.isEmpty() ? "" : "?" + String.join("&", fields);
    }

    static String escape(String value, boolean query) {
        StringBuilder text = new StringBuilder();
        String digits = "0123456789ABCDEF";
        for (byte b : value.getBytes(StandardCharsets.UTF_8)) {
            int c = b & 255;
            if (c >= 'A' && c <= 'Z'
                    || c >= 'a' && c <= 'z'
                    || c >= '0' && c <= '9'
                    || "-_.~".indexOf(c) >= 0
                    || !query && "$&+:=@".indexOf(c) >= 0) text.append((char) c);
            else if (query && c == ' ') text.append('+');
            else text.append('%').append(digits.charAt(c >>> 4)).append(digits.charAt(c & 15));
        }
        return text.toString();
    }

    private static <D> Map<String, D> loadDefinitions(Class<D> type) {
        try (InputStream input =
                ResendClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/resend/operation-definitions.json")) {
            Iterator<Map.Entry<String, JsonNode>> fields =
                    JSON.readTree(Objects.requireNonNull(input)).fields();
            Map<String, D> result = new HashMap<>();
            while (fields.hasNext()) {
                Map.Entry<String, JsonNode> field = fields.next();
                if (field.getValue().has("maxSends") != (type == MutationDefinition.class))
                    continue;
                D definition = JSON.treeToValue(field.getValue(), type);
                if (definition instanceof QueryDefinition)
                    ((QueryDefinition) definition).validate();
                else ((MutationDefinition) definition).validate();
                result.put(field.getKey(), definition);
            }
            return result;
        } catch (IOException e) {
            throw new ExceptionInInitializerError(e);
        }
    }

    static JsonNode field(JsonNode object, String name) {
        JsonNode value = null;
        Iterator<Map.Entry<String, JsonNode>> fields = object.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            if (field.getKey().equalsIgnoreCase(name)) value = field.getValue();
        }
        return value;
    }

    static String text(JsonNode value) {
        if (value == null || value.isNull()) return "";
        if (!value.isTextual()) throw new IllegalArgumentException("invalid Resend text field");
        return value.textValue();
    }

    static boolean flag(JsonNode fields, String name) {
        JsonNode value = field(fields, name);
        if (value == null || value.isNull()) return false;
        if (!value.isBoolean()) throw new IllegalArgumentException("invalid Resend boolean");
        return value.booleanValue();
    }

    private static List<String> recipients(JsonNode fields) {
        return records(field(fields, "to"), false, ResendClient::text);
    }

    static <O> List<O> page(JsonNode fields, Function<JsonNode, O> decoder) {
        return records(field(fields, "data"), true, row -> decoder.apply(object(row)));
    }

    private static Email decodeEmail(JsonNode fields) {
        return new Email(
                text(field(fields, "id")),
                text(field(fields, "from")),
                recipients(fields),
                text(field(fields, "subject")),
                text(field(fields, "created_at")));
    }

    static Contact decodeContact(JsonNode fields) {
        return new Contact(
                text(field(fields, "id")),
                text(field(fields, "email")),
                text(field(fields, "first_name")),
                text(field(fields, "last_name")),
                flag(fields, "unsubscribed"));
    }

    private static Domain decodeDomain(JsonNode fields) {
        return new Domain(
                text(field(fields, "id")),
                text(field(fields, "name")),
                text(field(fields, "status")));
    }

    static Segment decodeSegment(JsonNode fields) {
        return new Segment(text(field(fields, "id")), text(field(fields, "name")));
    }

    private static Topic decodeTopic(JsonNode fields) {
        return new Topic(
                text(field(fields, "id")),
                text(field(fields, "name")),
                text(field(fields, "description")),
                text(field(fields, "default_subscription")),
                text(field(fields, "visibility")));
    }

    private static Broadcast decodeBroadcast(JsonNode fields) {
        return new Broadcast(
                text(field(fields, "id")),
                text(field(fields, "name")),
                text(field(fields, "segment_id")),
                text(field(fields, "from")),
                text(field(fields, "subject")),
                text(field(fields, "status")),
                text(field(fields, "topic_id")),
                text(field(fields, "created_at")),
                text(field(fields, "scheduled_at")),
                text(field(fields, "sent_at")));
    }
}
