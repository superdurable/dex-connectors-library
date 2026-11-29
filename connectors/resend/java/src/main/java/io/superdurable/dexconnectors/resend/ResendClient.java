// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.databind.*;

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
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;
import java.util.function.BiFunction;
import java.util.function.Function;

/** Bind Resend operations to per-attempt credentials and a bounded transport. */
public final class ResendClient {
    private static final String ORIGIN = "https://api.resend.com";
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final Map<String, QueryDefinition> DEFINITIONS =
            loadDefinitions(QueryDefinition.class);
    private static final Map<String, MutationDefinition> MUTATIONS =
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

    static JsonNode encodeFields(Object value) {
        return JSON.valueToTree(value);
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
        return new ResourceMutation<>(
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
        return new ResourceMutation<>(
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
        return new ResourceMutation<>(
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
        return new ResourceMutation<>(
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
        return new ResourceMutation<>(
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
        return new ResourceMutation<>(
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
        return new ResourceMutation<>(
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
        return new ResourceMutation<>(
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
        return new ResourceMutation<>(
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
        return new ResourceMutation<>(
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
        return new ResourceMutation<>(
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
        return new ResourceMutation<>(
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
        return new ResourceMutation<>(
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
        return new ResourceMutation<>(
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
        return new ResourceMutation<>(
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

    /** Bind the stopAutomation mutation to this client. */
    public Mutation<StopAutomationInput, AutomationStatus> stopAutomation() {
        return new ResourceMutation<>(
                "stopAutomation",
                new AutomationStatus("", ""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/automations/" + escape(input.id, false) + "/stop",
                "POST",
                "stopped",
                fields -> {
                    String status = text(field(fields, "status"));
                    if (!"disabled".equals(status)) throw new IllegalArgumentException();
                    return new AutomationStatus(requiredResourceId(fields, "id"), status);
                });
    }

    /** Bind the publishTemplate mutation to this client. */
    public Mutation<PublishTemplateInput, TemplateReference> publishTemplate() {
        return new ResourceMutation<>(
                "publishTemplate",
                new TemplateReference(""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/templates/" + escape(input.id, false) + "/publish",
                "POST",
                "published",
                fields -> new TemplateReference(requiredResourceId(fields, "id")));
    }

    /** Bind the cancelBroadcast mutation to this client. */
    public Mutation<CancelBroadcastInput, BroadcastReference> cancelBroadcast() {
        return new ResourceMutation<>(
                "cancelBroadcast",
                new BroadcastReference(""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/broadcasts/" + escape(input.id, false) + "/cancel",
                "POST",
                "cancelled",
                fields -> new BroadcastReference(requiredResourceId(fields, "id")));
    }

    /** Bind the verifyDomain mutation to this client. */
    public Mutation<VerifyDomainInput, DomainReference> verifyDomain() {
        return new ResourceMutation<>(
                "verifyDomain",
                new DomainReference(""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/domains/" + escape(input.id, false) + "/verify",
                "POST",
                "verificationStarted",
                fields -> new DomainReference(requiredResourceId(fields, "id")));
    }

    /** Bind the cancelScheduledEmail mutation to this client. */
    public Mutation<CancelScheduledEmailInput, EmailReference> cancelScheduledEmail() {
        return new ResourceMutation<>(
                "cancelScheduledEmail",
                new EmailReference(""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/emails/" + escape(input.id, false) + "/cancel",
                "POST",
                "cancelled",
                fields -> new EmailReference(requiredResourceId(fields, "id")));
    }

    /** Bind the verifyDomainClaim mutation to this client. */
    public Mutation<VerifyDomainClaimInput, DomainClaim> verifyDomainClaim() {
        return new ResourceMutation<>(
                "verifyDomainClaim",
                new DomainClaim("", "", "", "", "", new DomainClaimRecord("", "", "", "")),
                input ->
                        input == null || isBlank(input.domainId)
                                ? null
                                : "/domains/" + escape(input.domainId, false) + "/claim/verify",
                "POST",
                "verificationStarted",
                ResendClient::decodeCreatedClaim);
    }

    /** Bind the addContactToSegment mutation to this client. */
    public Mutation<ContactSegmentInput, ContactSegmentReference> addContactToSegment() {
        return new ResourceMutation<>(
                "addContactToSegment",
                new ContactSegmentReference("", ""),
                ResendClient::contactSegmentPath,
                "POST",
                "added",
                fields ->
                        new ContactSegmentReference(
                                requiredResourceId(fields, "contact_id"),
                                requiredResourceId(fields, "segment_id")));
    }

    /** Bind the removeContactFromSegment mutation to this client. */
    public Mutation<ContactSegmentInput, RemovedContactSegment> removeContactFromSegment() {
        return new ResourceMutation<>(
                "removeContactFromSegment",
                new RemovedContactSegment("", "", false),
                ResendClient::contactSegmentPath,
                "DELETE",
                "removed",
                fields -> {
                    if (!flag(fields, "deleted"))
                        throw new IllegalArgumentException(
                                "segment membership removal was not acknowledged");
                    return new RemovedContactSegment(
                            requiredResourceId(fields, "contact_id"),
                            requiredResourceId(fields, "segment_id"),
                            true);
                });
    }

    /** Bind the updateContact mutation to this client. */
    public Mutation<UpdateContactInput, ContactReference> updateContact() {
        return new ResourceMutation<>(
                "updateContact",
                new ContactReference(""),
                input ->
                        input == null || isBlank(input.idOrEmail)
                                ? null
                                : "/contacts/" + escape(input.idOrEmail, false),
                "PATCH",
                "updated",
                fields -> new ContactReference(requiredResourceId(fields, "id")),
                ResourceUpdateFields::contact);
    }

    /** Bind the updateDomain mutation to this client. */
    public Mutation<UpdateDomainInput, DomainReference> updateDomain() {
        return new ResourceMutation<>(
                "updateDomain",
                new DomainReference(""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/domains/" + escape(input.id, false),
                "PATCH",
                "updated",
                fields -> new DomainReference(requiredResourceId(fields, "id")),
                ResourceUpdateFields::domain);
    }

    /** Bind the updateSegment mutation to this client. */
    public Mutation<UpdateSegmentInput, SegmentReference> updateSegment() {
        return new ResourceMutation<>(
                "updateSegment",
                new SegmentReference(""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/segments/" + escape(input.id, false),
                "PATCH",
                "updated",
                fields -> new SegmentReference(requiredResourceId(fields, "id")),
                ResourceUpdateFields::segment);
    }

    /** Bind the updateTopic mutation to this client. */
    public Mutation<UpdateTopicInput, TopicReference> updateTopic() {
        return new ResourceMutation<>(
                "updateTopic",
                new TopicReference(""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/topics/" + escape(input.id, false),
                "PATCH",
                "updated",
                fields -> new TopicReference(requiredResourceId(fields, "id")),
                ResourceUpdateFields::topic);
    }

    /** Bind the updateInboxLabel mutation to this client. */
    public Mutation<UpdateInboxLabelInput, InboxLabelReference> updateInboxLabel() {
        return new ResourceMutation<>(
                "updateInboxLabel",
                new InboxLabelReference(""),
                input ->
                        input == null || isBlank(input.inboxId) || isBlank(input.labelId)
                                ? null
                                : "/inboxes/"
                                        + escape(input.inboxId, false)
                                        + "/labels/"
                                        + escape(input.labelId, false),
                "PATCH",
                "updated",
                fields -> new InboxLabelReference(requiredResourceId(fields, "id")),
                ResourceUpdateFields::inboxLabel);
    }

    /** Bind the updateInbox mutation to this client. */
    public Mutation<UpdateInboxInput, InboxReference> updateInbox() {
        return new ResourceMutation<>(
                "updateInbox",
                new InboxReference(""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/inboxes/" + escape(input.id, false),
                "PATCH",
                "updated",
                fields -> new InboxReference(requiredResourceId(fields, "id")),
                ResourceUpdateFields::inbox);
    }

    /** Bind the updateInboxThread mutation to this client. */
    public Mutation<UpdateInboxThreadInput, InboxThreadReference> updateInboxThread() {
        return new ResourceMutation<>(
                "updateInboxThread",
                new InboxThreadReference("", "", false),
                input -> input == null ? null : input.path(),
                "PATCH",
                "updated",
                fields -> {
                    InboxThreadReference thread = InboxesQueries.decodeInboxThreadReference(fields);
                    if (thread.id.isEmpty())
                        throw new IllegalArgumentException("missing updated thread identifier");
                    return thread;
                },
                UpdateInboxThreadInput::fields);
    }

    /** Bind the addInboxThreadLabels mutation to this client. */
    public Mutation<ChangeInboxThreadLabelsInput, InboxThreadLabelList> addInboxThreadLabels() {
        return new ResourceMutation<>(
                "addInboxThreadLabels",
                new InboxThreadLabelList(Collections.emptyList()),
                input -> input == null ? null : input.path(),
                "POST",
                "updated",
                fields ->
                        new InboxThreadLabelList(InboxesQueries.decodeInboxLabelList(fields).data),
                input -> input.fields(1, 10));
    }

    /** Bind the setInboxThreadLabels mutation to this client. */
    public Mutation<ChangeInboxThreadLabelsInput, InboxThreadLabelList> setInboxThreadLabels() {
        return new ResourceMutation<>(
                "setInboxThreadLabels",
                new InboxThreadLabelList(Collections.emptyList()),
                input -> input == null ? null : input.path(),
                "PUT",
                "updated",
                fields ->
                        new InboxThreadLabelList(InboxesQueries.decodeInboxLabelList(fields).data),
                input -> input.fields(0, 100));
    }

    /** Bind the removeInboxThreadLabel mutation to this client. */
    public Mutation<RemoveInboxThreadLabelInput, InboxThreadLabelList> removeInboxThreadLabel() {
        return new ResourceMutation<>(
                "removeInboxThreadLabel",
                new InboxThreadLabelList(Collections.emptyList()),
                input -> input == null ? null : input.path(),
                "DELETE",
                "updated",
                fields ->
                        new InboxThreadLabelList(InboxesQueries.decodeInboxLabelList(fields).data));
    }

    /** Bind the updateInboxAgent mutation to this client. */
    public Mutation<UpdateInboxAgentInput, InboxAgentReference> updateInboxAgent() {
        return new ResourceMutation<>(
                "updateInboxAgent",
                new InboxAgentReference(""),
                input ->
                        input == null || isBlank(input.inboxId)
                                ? null
                                : "/inboxes/" + escape(input.inboxId, false) + "/agent",
                "PATCH",
                "updated",
                fields -> new InboxAgentReference(requiredResourceId(fields, "id")),
                ResourceUpdateFields::inboxAgent);
    }

    /** Bind the updateBroadcast mutation to this client. */
    public Mutation<UpdateBroadcastInput, BroadcastReference> updateBroadcast() {
        return new ResourceMutation<>(
                "updateBroadcast",
                new BroadcastReference(""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/broadcasts/" + escape(input.id, false),
                "PATCH",
                "updated",
                fields -> new BroadcastReference(requiredResourceId(fields, "id")),
                ResourceUpdateFields::broadcast);
    }

    /** Bind the updateWebhook mutation to this client. */
    public Mutation<UpdateWebhookInput, WebhookReference> updateWebhook() {
        return new ResourceMutation<>(
                "updateWebhook",
                new WebhookReference(""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/webhooks/" + escape(input.id, false),
                "PATCH",
                "updated",
                fields -> new WebhookReference(requiredResourceId(fields, "id")),
                ResourceUpdateFields::webhook);
    }

    /** Bind the updateInboxDraft mutation to this client. */
    public Mutation<UpdateInboxDraftInput, InboxDraftReference> updateInboxDraft() {
        return new ResourceMutation<>(
                "updateInboxDraft",
                new InboxDraftReference(""),
                input ->
                        input == null || isBlank(input.inboxId) || isBlank(input.draftId)
                                ? null
                                : "/inboxes/"
                                        + escape(input.inboxId, false)
                                        + "/drafts/"
                                        + escape(input.draftId, false),
                "PATCH",
                "updated",
                fields -> new InboxDraftReference(requiredResourceId(fields, "id")),
                ResourceUpdateFields::inboxDraft);
    }

    /** Bind the updateEvent mutation to this client. */
    public Mutation<UpdateEventInput, EventReference> updateEvent() {
        return new ResourceMutation<>(
                "updateEvent",
                new EventReference(""),
                input ->
                        input == null || isBlank(input.identifier)
                                ? null
                                : "/events/" + escape(input.identifier, false),
                "PATCH",
                "updated",
                fields -> new EventReference(requiredResourceId(fields, "id")),
                ResourceUpdateFields::event);
    }

    /** Bind the updateScheduledEmail mutation to this client. */
    public Mutation<UpdateScheduledEmailInput, EmailReference> updateScheduledEmail() {
        return new ResourceMutation<>(
                "updateScheduledEmail",
                new EmailReference(""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/emails/" + escape(input.id, false),
                "PATCH",
                "updated",
                fields -> new EmailReference(requiredResourceId(fields, "id")),
                ResourceUpdateFields::scheduledEmail);
    }

    /** Bind the updateContactProperty mutation to this client. */
    public Mutation<UpdateContactPropertyInput, ContactPropertyReference> updateContactProperty() {
        return new ResourceMutation<>(
                "updateContactProperty",
                new ContactPropertyReference(""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/contact-properties/" + escape(input.id, false),
                "PATCH",
                "updated",
                fields -> new ContactPropertyReference(requiredResourceId(fields, "id")),
                ResourceUpdateFields::contactProperty);
    }

    /** Bind the updateContactTopics mutation to this client. */
    public Mutation<UpdateContactTopicsInput, UpdatedContactTopics> updateContactTopics() {
        return new ResourceMutation<>(
                "updateContactTopics",
                new UpdatedContactTopics("", Collections.emptyList()),
                input ->
                        input == null || isBlank(input.contactId)
                                ? null
                                : "/contacts/" + escape(input.contactId, false) + "/topics",
                "PATCH",
                "updated",
                fields ->
                        new UpdatedContactTopics(
                                requiredResourceId(fields, "contact_id"),
                                records(
                                        field(fields, "topics"),
                                        true,
                                        entry -> {
                                            JsonNode row = object(entry);
                                            return new ContactTopicSubscription(
                                                    text(field(row, "id")),
                                                    text(field(row, "subscription")));
                                        })),
                ResourceUpdateFields::contactTopics);
    }

    /** Bind updateTemplate to this client. */
    public Mutation<UpdateTemplateInput, TemplateReference> updateTemplate() {
        return new ResourceMutation<>(
                "updateTemplate",
                new TemplateReference(""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/templates/" + escape(input.id, false),
                "PATCH",
                "updated",
                fields -> new TemplateReference(requiredResourceId(fields, "id")),
                ResourceUpdateFields::updateTemplate);
    }

    /** Bind updateAutomation to this client. */
    public Mutation<UpdateAutomationInput, AutomationReference> updateAutomation() {
        return new ResourceMutation<>(
                "updateAutomation",
                new AutomationReference(""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/automations/" + escape(input.id, false),
                "PATCH",
                "updated",
                fields -> new AutomationReference(requiredResourceId(fields, "id")),
                ResourceUpdateFields::updateAutomation);
    }

    /** Bind batchRemoveSuppressions to this client. */
    public Mutation<BatchRemoveSuppressionsInput, RemovedSuppressionBatch>
            batchRemoveSuppressions() {
        return new ResourceMutation<>(
                "batchRemoveSuppressions",
                new RemovedSuppressionBatch(Collections.emptyList()),
                input -> input == null ? null : "/suppressions/batch/remove",
                "POST",
                "removed",
                fields -> {
                    JsonNode rows = field(fields, "data");
                    if (rows == null || !rows.isArray() || rows.isEmpty())
                        throw new IllegalArgumentException("missing removal acknowledgements");
                    List<DeletedSuppression> confirmed = new ArrayList<>();
                    for (JsonNode row : rows) {
                        String id = requiredResourceId(object(row), "id");
                        if (!flag(row, "deleted"))
                            throw new IllegalArgumentException("unconfirmed suppression removal");
                        confirmed.add(new DeletedSuppression(id, true));
                    }
                    return new RemovedSuppressionBatch(confirmed);
                },
                ResourceUpdateFields::batchRemoveSuppressions);
    }

    /** Bind duplicateTemplate with a durable cap on possible provider sends. */
    public Mutation<DuplicateTemplateInput, TemplateReference> duplicateTemplate() {
        return new ResourceMutation<>(
                "duplicateTemplate",
                new TemplateReference(""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/templates/" + escape(input.id, false) + "/duplicate",
                "POST",
                "duplicated",
                fields -> new TemplateReference(requiredResourceId(fields, "id")),
                null);
    }

    /** Bind duplicateAutomation with a durable cap on possible provider sends. */
    public Mutation<DuplicateAutomationInput, AutomationReference> duplicateAutomation() {
        return new ResourceMutation<>(
                "duplicateAutomation",
                new AutomationReference(""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/automations/" + escape(input.id, false) + "/duplicate",
                "POST",
                "duplicated",
                fields -> new AutomationReference(requiredResourceId(fields, "id")),
                null);
    }

    /** Bind duplicateBroadcast with a durable cap on possible provider sends. */
    public Mutation<DuplicateBroadcastInput, BroadcastReference> duplicateBroadcast() {
        return new ResourceMutation<>(
                "duplicateBroadcast",
                new BroadcastReference(""),
                input ->
                        input == null || isBlank(input.id)
                                ? null
                                : "/broadcasts/" + escape(input.id, false) + "/duplicate",
                "POST",
                "duplicated",
                fields -> new BroadcastReference(requiredResourceId(fields, "id")),
                null);
    }

    /** Bind replayWebhookEvent with a durable cap on possible provider sends. */
    public Mutation<ReplayWebhookEventInput, WebhookEvent> replayWebhookEvent() {
        return new ResourceMutation<>(
                "replayWebhookEvent",
                new WebhookEvent("", "", "", "", ""),
                input ->
                        input == null || isBlank(input.webhookId) || isBlank(input.eventId)
                                ? null
                                : "/webhooks/"
                                        + escape(input.webhookId, false)
                                        + "/events/"
                                        + escape(input.eventId, false)
                                        + "/replay",
                "POST",
                "replayed",
                fields -> {
                    requiredResourceId(fields, "id");
                    return WebhooksQueries.decodeWebhookEvent(fields);
                },
                null);
    }

    /** Bind sendEvent with a durable cap on possible provider sends. */
    public Mutation<SendEventInput, EventSendReference> sendEvent() {
        return new ResourceMutation<>(
                "sendEvent",
                new EventSendReference(""),
                input ->
                        input == null
                                        || isBlank(input.event)
                                        || input.contactId.isEmpty() == input.email.isEmpty()
                                ? null
                                : "/events/send",
                "POST",
                "sent",
                fields -> new EventSendReference(requiredResourceId(fields, "event")),
                input -> {
                    com.fasterxml.jackson.databind.node.ObjectNode fields = JSON.createObjectNode();
                    fields.put("event", input.event);
                    if (input.contactId.isEmpty()) fields.put("email", input.email);
                    else fields.put("contact_id", input.contactId);
                    if (input.payload != null)
                        fields.set("payload", JSON.valueToTree(input.payload));
                    return fields;
                });
    }

    /** Bind createDomain with collection read-back and bounded retries. */
    public Mutation<CreateDomainInput, DomainReference> createDomain() {
        return new ResourceMutation<>(
                "createDomain",
                new DomainReference(""),
                input -> input == null ? null : "/domains",
                "POST",
                "created",
                (input, fields) -> new DomainReference(requiredResourceId(fields, "id")),
                input -> ResourceCreationFields.domainName(input.name),
                false,
                this::lookupCreateDomain);
    }

    /** Bind createDomainClaim with collection read-back and bounded retries. */
    public Mutation<CreateDomainClaimInput, DomainClaim> createDomainClaim() {
        return new ResourceMutation<>(
                "createDomainClaim",
                new DomainClaim("", "", "", "", "", new DomainClaimRecord("", "", "", "")),
                input -> input == null ? null : "/domains/claim",
                "POST",
                "created",
                (input, fields) -> decodeCreatedClaim(fields),
                ResourceCreationFields::claim,
                false,
                this::lookupCreateDomainClaim);
    }

    /** Bind createInboxLabel with collection read-back and bounded retries. */
    public Mutation<CreateInboxLabelInput, InboxLabelReference> createInboxLabel() {
        return new ResourceMutation<>(
                "createInboxLabel",
                new InboxLabelReference(""),
                input ->
                        input == null || isBlank(input.inboxId)
                                ? null
                                : "/inboxes/" + encodedSegment(input.inboxId) + "/labels",
                "POST",
                "created",
                (input, fields) -> new InboxLabelReference(requiredResourceId(fields, "id")),
                ResourceCreationFields::label,
                false,
                this::lookupCreateInboxLabel);
    }

    /** Bind createSegment with collection read-back and bounded retries. */
    public Mutation<CreateSegmentInput, SegmentReference> createSegment() {
        return new ResourceMutation<>(
                "createSegment",
                new SegmentReference(""),
                input -> input == null || isBlank(input.name) ? null : "/segments",
                "POST",
                "created",
                (input, fields) -> new SegmentReference(requiredResourceId(fields, "id")),
                input -> JSON.createObjectNode().put("name", input.name),
                false,
                this::lookupCreateSegment);
    }

    /** Bind createTopic with collection read-back and bounded retries. */
    public Mutation<CreateTopicInput, TopicReference> createTopic() {
        return new ResourceMutation<>(
                "createTopic",
                new TopicReference(""),
                input -> input == null ? null : "/topics",
                "POST",
                "created",
                (input, fields) -> new TopicReference(requiredResourceId(fields, "id")),
                ResourceCreationFields::topic,
                false,
                this::lookupCreateTopic);
    }

    /** Bind createContactProperty with collection read-back and bounded retries. */
    public Mutation<CreateContactPropertyInput, ContactPropertyReference> createContactProperty() {
        return new ResourceMutation<>(
                "createContactProperty",
                new ContactPropertyReference(""),
                input -> input == null ? null : "/contact-properties",
                "POST",
                "created",
                (input, fields) -> new ContactPropertyReference(requiredResourceId(fields, "id")),
                ResourceCreationFields::property,
                false,
                this::lookupCreateContactProperty);
    }

    /** Bind createWebhook with collection read-back and a bounded resend policy. */
    public Mutation<CreateWebhookInput, WebhookReference> createWebhook() {
        return new ResourceMutation<>(
                "createWebhook",
                new WebhookReference(""),
                input -> input == null ? null : "/webhooks",
                "POST",
                "created",
                (input, fields) -> new WebhookReference(requiredResourceId(fields, "id")),
                ResourceCreationFields::webhook,
                false,
                this::lookupCreateWebhook);
    }

    /** Bind createEvent with paginated schema verification and bounded resends. */
    public Mutation<CreateEventInput, EventReference> createEvent() {
        return new ResourceMutation<>(
                "createEvent",
                new EventReference(""),
                input -> input == null ? null : "/events",
                "POST",
                "created",
                (input, fields) -> new EventReference(requiredResourceId(fields, "id")),
                ResourceCreationFields::event,
                false,
                this::lookupCreateEvent);
    }

    /** Bind createBroadcast with provider detail lookups and bounded resends. */
    public Mutation<CreateBroadcastInput, BroadcastReference> createBroadcast() {
        return new ResourceMutation<>(
                "createBroadcast",
                new BroadcastReference(""),
                input -> input == null ? null : "/broadcasts",
                "POST",
                "created",
                (input, fields) -> new BroadcastReference(requiredResourceId(fields, "id")),
                ResourceCreationFields::broadcast,
                false,
                this::lookupCreateBroadcast);
    }

    /** Bind createTemplate with provider detail lookups and bounded resends. */
    public Mutation<CreateTemplateInput, TemplateReference> createTemplate() {
        return new ResourceMutation<>(
                "createTemplate",
                new TemplateReference(""),
                input -> input == null ? null : "/templates",
                "POST",
                "created",
                (input, fields) -> new TemplateReference(requiredResourceId(fields, "id")),
                ResourceCreationFields::template,
                false,
                this::lookupCreateTemplate);
    }

    /** Bind createAutomation with provider detail lookups and bounded resends. */
    public Mutation<CreateAutomationInput, AutomationReference> createAutomation() {
        return new ResourceMutation<>(
                "createAutomation",
                new AutomationReference(""),
                input -> input == null ? null : "/automations",
                "POST",
                "created",
                (input, fields) -> new AutomationReference(requiredResourceId(fields, "id")),
                ResourceCreationFields::automation,
                false,
                this::lookupCreateAutomation);
    }

    /** Bind createContact with provider read-back and bounded retries. */
    public Mutation<CreateContactInput, ContactReference> createContact() {
        return new ResourceMutation<>(
                "createContact",
                new ContactReference(""),
                x -> x != null && x.email.contains("@") ? "/contacts" : null,
                "POST",
                "created",
                (x, fields) -> new ContactReference(requiredResourceId(fields, "id")),
                x ->
                        JSON.createObjectNode()
                                .put("email", x.email)
                                .put("first_name", x.firstName)
                                .put("last_name", x.lastName)
                                .put("unsubscribed", x.unsubscribed),
                false,
                this::lookupCreateContact);
    }

    /** Bind createInbox with provider read-back and bounded retries. */
    public Mutation<CreateInboxInput, InboxReference> createInbox() {
        return new ResourceMutation<>(
                "createInbox",
                new InboxReference(""),
                x -> x != null && x.emailAddress.contains("@") ? "/inboxes" : null,
                "POST",
                "created",
                (x, fields) -> new InboxReference(requiredResourceId(fields, "id")),
                x -> {
                    com.fasterxml.jackson.databind.node.ObjectNode fields =
                            JSON.createObjectNode()
                                    .put("email_address", x.emailAddress)
                                    .put("forwarding", x.forwarding);
                    if (!x.name.isEmpty()) fields.put("name", x.name);
                    if (!x.fromName.isEmpty()) fields.put("from_name", x.fromName);
                    return fields;
                },
                false,
                this::lookupCreateInbox);
    }

    /** Bind createSuppression with provider read-back and bounded retries. */
    public Mutation<CreateSuppressionInput, SuppressionReference> createSuppression() {
        return new ResourceMutation<>(
                "createSuppression",
                new SuppressionReference(""),
                x -> x != null && !isBlank(x.email) ? "/suppressions" : null,
                "POST",
                "created",
                (x, fields) -> new SuppressionReference(requiredResourceId(fields, "id")),
                x -> JSON.createObjectNode().put("email", x.email),
                false,
                this::lookupCreateSuppression);
    }

    /** Bind batchAddSuppressions with provider read-back and bounded retries. */
    public Mutation<BatchAddSuppressionsInput, SuppressionBatch> batchAddSuppressions() {
        return new ResourceMutation<>(
                "batchAddSuppressions",
                new SuppressionBatch(Collections.emptyList()),
                x ->
                        x != null
                                        && !x.emails.isEmpty()
                                        && x.emails.size() <= 100
                                        && x.emails.stream().noneMatch(ResendClient::isBlank)
                                ? "/suppressions/batch/add"
                                : null,
                "POST",
                "added",
                (x, fields) -> {
                    List<SuppressionReference> items =
                            records(
                                    field(fields, "data"),
                                    true,
                                    row ->
                                            new SuppressionReference(
                                                    requiredResourceId(object(row), "id")));
                    if (items.isEmpty())
                        throw new IllegalArgumentException("missing suppression acknowledgements");
                    return new SuppressionBatch(items);
                },
                x -> JSON.createObjectNode().set("emails", JSON.valueToTree(x.emails)),
                false,
                this::lookupBatchAddSuppressions);
    }

    /** Bind sendBroadcast with provider read-back and bounded retries. */
    public Mutation<SendBroadcastInput, BroadcastReference> sendBroadcast() {
        return new ResourceMutation<>(
                "sendBroadcast",
                new BroadcastReference(""),
                x ->
                        x != null && !isBlank(x.id)
                                ? "/broadcasts/" + escape(x.id, false) + "/send"
                                : null,
                "POST",
                "sent",
                (x, fields) -> {
                    String id = requiredResourceId(fields, "id");
                    if (!id.equals(x.id))
                        throw new IllegalArgumentException("wrong broadcast acknowledgement");
                    return new BroadcastReference(id);
                },
                x ->
                        x.scheduledAt.isEmpty()
                                ? null
                                : ResourceUpdateFields.scheduleFields(x.scheduledAt),
                false,
                this::lookupSendBroadcast);
    }

    /** Bind replyInboxThreadEmail using the stable Dex call ID for provider deduplication. */
    public Mutation<ReplyInboxThreadEmailInput, SentInboxThreadEmail> replyInboxThreadEmail() {
        return new ResourceMutation<>(
                "replyInboxThreadEmail",
                new SentInboxThreadEmail(""),
                input ->
                        input == null
                                        || isBlank(input.inboxId)
                                        || isBlank(input.threadId)
                                        || isBlank(input.emailId)
                                ? null
                                : "/inboxes/"
                                        + escape(input.inboxId, false)
                                        + "/threads/"
                                        + escape(input.threadId, false)
                                        + "/emails/"
                                        + escape(input.emailId, false)
                                        + "/reply",
                "POST",
                "sent",
                (input, fields) -> new SentInboxThreadEmail(requiredResourceId(fields, "id")),
                InboxMessageWriteFields::reply,
                true);
    }

    /** Bind forwardInboxThreadEmail using the stable Dex call ID for provider deduplication. */
    public Mutation<ForwardInboxThreadEmailInput, SentInboxThreadEmail> forwardInboxThreadEmail() {
        return new ResourceMutation<>(
                "forwardInboxThreadEmail",
                new SentInboxThreadEmail(""),
                input ->
                        input == null
                                        || isBlank(input.inboxId)
                                        || isBlank(input.threadId)
                                        || isBlank(input.emailId)
                                ? null
                                : "/inboxes/"
                                        + escape(input.inboxId, false)
                                        + "/threads/"
                                        + escape(input.threadId, false)
                                        + "/emails/"
                                        + escape(input.emailId, false)
                                        + "/forward",
                "POST",
                "sent",
                (input, fields) -> new SentInboxThreadEmail(requiredResourceId(fields, "id")),
                InboxMessageWriteFields::forward,
                true);
    }

    /** Bind createInboxDraft using the stable Dex call ID for provider deduplication. */
    public Mutation<CreateInboxDraftInput, InboxDraftReference> createInboxDraft() {
        return new ResourceMutation<>(
                "createInboxDraft",
                new InboxDraftReference(""),
                input ->
                        input == null || isBlank(input.inboxId)
                                ? null
                                : "/inboxes/" + escape(input.inboxId, false) + "/drafts",
                "POST",
                "created",
                (input, fields) -> new InboxDraftReference(requiredResourceId(fields, "id")),
                InboxMessageWriteFields::draft,
                true);
    }

    /** Bind sendInboxDraft using the stable Dex call ID for provider deduplication. */
    public Mutation<SendInboxDraftInput, SentInboxDraft> sendInboxDraft() {
        return new ResourceMutation<>(
                "sendInboxDraft",
                new SentInboxDraft(""),
                input ->
                        input == null || isBlank(input.inboxId) || isBlank(input.draftId)
                                ? null
                                : "/inboxes/"
                                        + escape(input.inboxId, false)
                                        + "/drafts/"
                                        + escape(input.draftId, false)
                                        + "/send",
                "POST",
                "sent",
                (input, fields) -> new SentInboxDraft(requiredResourceId(fields, "id")),
                null,
                true);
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

    private static String contactSegmentPath(ContactSegmentInput input) {
        if (input == null || isBlank(input.contactId) || isBlank(input.segmentId)) return null;
        return "/contacts/"
                + escape(input.contactId, false)
                + "/segments/"
                + escape(input.segmentId, false);
    }

    private static String requiredResourceId(JsonNode fields, String key) {
        String id = text(field(fields, key));
        if (id.isEmpty()) throw new IllegalArgumentException("missing Resend resource identifier");
        return id;
    }

    /** Deliver one message under a stable provider key across Dex retries. */
    public Mutation<SendEmailInput, SentEmail> sendEmail() {
        return new ResourceMutation<>(
                "sendEmail",
                new SentEmail(""),
                input -> input != null && input.valid(false) ? "/emails" : null,
                "POST",
                "sent",
                (input, fields) -> new SentEmail(requiredResourceId(fields, "id")),
                JSON::valueToTree,
                true);
    }

    /** Deliver an ordered batch under a stable provider key across Dex retries. */
    public Mutation<SendBatchEmailsInput, SentEmailPage> sendBatchEmails() {
        return new ResourceMutation<>(
                "sendBatchEmails",
                new SentEmailPage(Collections.emptyList()),
                input -> input != null && input.valid() ? "/emails/batch" : null,
                "POST",
                "sent",
                (input, fields) -> {
                    JsonNode data = field(fields, "data");
                    if (data == null || !data.isArray() || data.size() != input.emails.size())
                        throw new IllegalArgumentException();
                    List<SentEmail> ids = new ArrayList<>();
                    for (JsonNode row : data)
                        ids.add(new SentEmail(requiredResourceId(object(row), "id")));
                    return new SentEmailPage(ids);
                },
                input -> JSON.valueToTree(input.emails),
                true);
    }

    @FunctionalInterface
    private interface ReadBack<I> {
        void run(Call call, I input)
                throws IOException, InterruptedException, ResourceCredentialFailure;
    }

    private JsonNode lookupResource(Call call, String path)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        return lookupResource(call, path, false);
    }

    private JsonNode lookupDetail(Call call, String collection, String id)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        JsonNode detail = lookupResource(call, collection + "/" + encodedSegment(id), true);
        if (detail == null) throw new IOException("resource detail unavailable");
        return detail;
    }

    private JsonNode lookupResource(Call call, String path, boolean allowNullDetail)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        try (ProviderHttpResponse response =
                transport.send(resourceRequest(call, "GET", path, null, null))) {
            if (response.getStatusCode() == 404) return null;
            if (response.getStatusCode() != 200)
                throw new IOException("provider read-back unavailable");
            JsonNode fields =
                    JSON.readTree(
                            new String(
                                    response.readBoundedBody(maxResponseBytes),
                                    StandardCharsets.UTF_8));
            if (allowNullDetail && fields != null && fields.isNull())
                return JSON.createObjectNode();
            if (fields == null || !fields.isObject())
                throw new IOException("invalid provider read-back");
            return fields;
        }
    }

    private static DomainClaim decodeCreatedClaim(JsonNode fields) {
        DomainClaim claim = AccountReadsQueries.decodeDomainClaim(fields);
        if (claim.id.isEmpty() || claim.name.isEmpty())
            throw new IllegalArgumentException("missing domain claim identity");
        return claim;
    }

    private <T> void scanCollection(
            Call call,
            String path,
            Function<JsonNode, T> decoder,
            Function<T, String> identifier,
            java.util.function.Predicate<T> matches)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        scanCollection(call, path, decoder, identifier, matches::test, false);
    }

    @FunctionalInterface
    private interface CandidateMatch<T> {
        boolean test(T candidate)
                throws IOException, InterruptedException, ResourceCredentialFailure;
    }

    private <T> void scanCollection(
            Call call,
            String path,
            Function<JsonNode, T> decoder,
            Function<T, String> identifier,
            CandidateMatch<T> matches,
            boolean requireUnique)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        boolean hasIdentifiedMatch = false;
        String after = "";
        for (int pageNumber = 0; pageNumber < 100; pageNumber++) {
            JsonNode fields = lookupResource(call, path + pageQuery(100, after, false));
            if (fields == null) throw new IOException("resource collection unavailable");
            List<T> rows = page(fields, decoder);
            boolean more = flag(fields, "has_more");
            for (T row : rows) {
                if (matches.test(row)) {
                    if (!requireUnique || hasIdentifiedMatch) return;
                    hasIdentifiedMatch = !identifier.apply(row).isEmpty();
                }
            }
            if (!more) return;
            if (rows.isEmpty()) throw new IOException("empty page with continuation");
            String next = identifier.apply(rows.get(rows.size() - 1));
            if (next.equals(after)) throw new IOException("collection cursor did not advance");
            after = next;
        }
        throw new IOException("collection exceeded read-back page limit");
    }

    private void lookupCreateEvent(Call call, CreateEventInput input)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        scanCollection(
                call,
                "/events",
                row -> {
                    Event event = EventQueries.decodeEvent(row);
                    JsonNode schema = field(row, "schema");
                    boolean matchesSchema =
                            (schema == null || schema.isNull())
                                    ? input.schema == null
                                    : event.schema.equals(input.schema);
                    return new EventCandidate(
                            event.id, event.name.equals(input.name) && matchesSchema);
                },
                candidate -> candidate.id,
                candidate -> candidate.matches,
                true);
    }

    private static final class EventCandidate {
        final String id;
        final boolean matches;

        EventCandidate(String id, boolean matches) {
            this.id = id;
            this.matches = matches;
        }
    }

    private void lookupCreateBroadcast(Call call, CreateBroadcastInput input)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        scanCollection(
                call,
                "/broadcasts",
                ResendClient::decodeBroadcast,
                row -> row.id,
                row -> {
                    if (!row.name.equals(input.name)) return false;
                    JsonNode detail = lookupDetail(call, "/broadcasts", row.id);
                    decodeBroadcast(detail);
                    text(field(detail, "html"));
                    text(field(detail, "text"));
                    text(field(detail, "preview_text"));
                    records(field(detail, "reply_to"), false, ResendClient::text);
                    return true;
                },
                false);
    }

    private void lookupCreateTemplate(Call call, CreateTemplateInput input)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        scanCollection(
                call,
                "/templates",
                TemplatesQueries::decodeTemplate,
                row -> row.id,
                row ->
                        row.name.equals(input.name)
                                && (input.alias.isEmpty() || row.alias.equals(input.alias))
                                && ResourceCreationDetails.matchesTemplate(
                                        lookupDetail(call, "/templates", row.id), input),
                true);
    }

    private void lookupCreateAutomation(Call call, CreateAutomationInput input)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        String expectedStatus = input.status.isEmpty() ? "disabled" : input.status;
        scanCollection(
                call,
                "/automations",
                AutomationsQueries::decodeAutomation,
                row -> row.id,
                row ->
                        row.name.equals(input.name)
                                && row.status.equals(expectedStatus)
                                && ResourceCreationDetails.matchesAutomation(
                                        lookupDetail(call, "/automations", row.id), input),
                true);
    }

    private void lookupCreateWebhook(Call call, CreateWebhookInput input)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        scanCollection(
                call,
                "/webhooks",
                WebhooksQueries::decodeWebhook,
                row -> row.id,
                row -> input.endpoint.equals(row.endpoint) && input.events.equals(row.events),
                true);
    }

    private void lookupCreateSegment(Call call, CreateSegmentInput input)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        scanCollection(
                call,
                "/segments",
                ResendClient::decodeSegment,
                row -> row.id,
                row -> sameFoldedText(row.name, input.name));
    }

    private void lookupCreateTopic(Call call, CreateTopicInput input)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        scanCollection(
                call,
                "/topics",
                ResendClient::decodeTopic,
                row -> row.id,
                row -> sameFoldedText(row.name, input.name));
    }

    private void lookupCreateContactProperty(Call call, CreateContactPropertyInput input)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        scanCollection(
                call,
                "/contact-properties",
                ContactPropertyQueries::decodeContactProperty,
                row -> row.id,
                row -> row.key.equals(input.key));
    }

    private void lookupCreateInboxLabel(Call call, CreateInboxLabelInput input)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        JsonNode fields =
                lookupResource(call, "/inboxes/" + encodedSegment(input.inboxId) + "/labels");
        if (fields != null) InboxesQueries.decodeInboxLabelList(fields);
    }

    private void lookupCreateDomain(Call call, CreateDomainInput input)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        JsonNode fields = lookupResource(call, "/domains");
        if (fields == null) return;
        List<Domain> domains = page(fields, ResendClient::decodeDomain);
        if (flag(fields, "has_more")
                && domains.stream()
                        .noneMatch(domain ->
                                !domain.id.isEmpty() && sameFoldedText(domain.name, input.name)))
            throw new IOException("domain lookup is incomplete");
    }

    private void lookupCreateDomainClaim(Call call, CreateDomainClaimInput input)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        JsonNode fields = lookupResource(call, "/domains");
        if (fields == null) return;
        boolean more = flag(fields, "has_more");
        for (Domain domain : page(fields, ResendClient::decodeDomain)) {
            if (sameFoldedText(domain.name, input.name)) {
                if (isBlank(domain.id)) throw new IOException("domain identifier is missing");
                JsonNode claim =
                        lookupResource(call, "/domains/" + encodedSegment(domain.id) + "/claim");
                if (claim != null) decodeCreatedClaim(claim);
                return;
            }
        }
        if (more) throw new IOException("domain lookup is incomplete");
    }

    private void lookupCreateContact(Call call, CreateContactInput input)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        JsonNode fields = lookupResource(call, "/contacts/" + escape(input.email, false));
        if (fields != null) {
            Contact value = decodeContact(fields);
            if (value.id.isEmpty() || value.email.isEmpty())
                throw new IOException("missing contact identity");
        }
    }

    private void lookupCreateInbox(Call call, CreateInboxInput input)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        JsonNode fields = lookupResource(call, "/inboxes/" + escape(input.emailAddress, false));
        if (fields != null) {
            Inbox value = InboxesQueries.decodeInbox(fields);
            if (value.id.isEmpty() || value.emailAddress.isEmpty())
                throw new IOException("missing inbox identity");
        }
    }

    private Suppression lookupSuppression(Call call, String email)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        JsonNode fields = lookupResource(call, "/suppressions/" + escape(email, false));
        if (fields == null) return null;
        Suppression result = ContactsQueries.decodeSuppression(fields);
        if (result.id.isEmpty() || result.email.isEmpty())
            throw new IOException("missing suppression identity");
        return result;
    }

    private void lookupCreateSuppression(Call call, CreateSuppressionInput input)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        lookupSuppression(call, input.email);
    }

    private void lookupBatchAddSuppressions(Call call, BatchAddSuppressionsInput input)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        for (String email : input.emails) {
            Suppression result = lookupSuppression(call, email);
            if (result == null || !sameFoldedText(result.email, email)) return;
        }
    }

    private static boolean sameFoldedText(String left, String right) {
        return Arrays.equals(
                left.codePoints().map(EmailCaseFold::foldCharacter).toArray(),
                right.codePoints().map(EmailCaseFold::foldCharacter).toArray());
    }

    private static final class EmailCaseFold {
        private static final Map<Integer, Integer> CHARACTERS = loadCharacters();

        private static Map<Integer, Integer> loadCharacters() {
            Map<Integer, Integer> characters = new HashMap<>();
            try (InputStream input =
                    ResendClient.class.getResourceAsStream(
                            "/META-INF/dex-connectors/resend/unicode-simple-fold.json")) {
                String[] classes = JSON.readValue(input, String[].class);
                for (String group : classes)
                    group.codePoints()
                            .forEach(member -> characters.put(member, group.codePointAt(0)));
            } catch (IOException error) {
                throw new ExceptionInInitializerError(error);
            }
            return characters;
        }

        private static int foldCharacter(int character) {
            return CHARACTERS.getOrDefault(character, character);
        }
    }

    private void lookupSendBroadcast(Call call, SendBroadcastInput input)
            throws IOException, InterruptedException, ResourceCredentialFailure {
        JsonNode fields = lookupResource(call, "/broadcasts/" + escape(input.id, false));
        if (fields != null && !decodeBroadcast(fields).id.equals(input.id))
            throw new IOException("wrong broadcast identifier");
    }

    private final class ResourceMutation<I, O> implements Mutation<I, O> {
        private final String operation;
        private final O empty;
        private final Function<I, String> path;
        private final String method;
        private final String successBranch;
        private final BiFunction<I, JsonNode, O> decode;
        private final boolean usesProviderKey;
        private final Function<I, JsonNode> requestFields;

        private final ReadBack<I> readBack;

        ResourceMutation(
                String operation,
                O empty,
                Function<I, String> path,
                String identifierField,
                boolean requireDeleted,
                BiFunction<String, Boolean, O> acknowledgement) {
            this(
                    operation,
                    empty,
                    path,
                    "DELETE",
                    "deleted",
                    fields -> {
                        String id = requiredResourceId(fields, identifierField);
                        boolean deleted = flag(fields, "deleted");
                        if (requireDeleted && !deleted) throw new IllegalArgumentException();
                        return acknowledgement.apply(id, deleted);
                    });
        }

        ResourceMutation(
                String operation,
                O empty,
                Function<I, String> path,
                String method,
                String successBranch,
                Function<JsonNode, O> decode) {
            this(operation, empty, path, method, successBranch, decode, null);
        }

        ResourceMutation(
                String operation,
                O empty,
                Function<I, String> path,
                String method,
                String successBranch,
                Function<JsonNode, O> decode,
                Function<I, JsonNode> requestFields) {
            this(
                    operation,
                    empty,
                    path,
                    method,
                    successBranch,
                    (input, fields) -> decode.apply(fields),
                    requestFields,
                    false);
        }

        ResourceMutation(
                String operation,
                O empty,
                Function<I, String> path,
                String method,
                String successBranch,
                BiFunction<I, JsonNode, O> decode,
                Function<I, JsonNode> requestFields,
                boolean usesProviderKey) {
            this(
                    operation,
                    empty,
                    path,
                    method,
                    successBranch,
                    decode,
                    requestFields,
                    usesProviderKey,
                    null);
        }

        ResourceMutation(
                String operation,
                O empty,
                Function<I, String> path,
                String method,
                String successBranch,
                BiFunction<I, JsonNode, O> decode,
                Function<I, JsonNode> requestFields,
                boolean usesProviderKey,
                ReadBack<I> readBack) {
            this.readBack = readBack;
            this.usesProviderKey = usesProviderKey;
            this.requestFields = requestFields;
            this.operation = operation;
            this.empty = empty;
            this.path = path;
            this.method = method;
            this.successBranch = successBranch;
            this.decode = decode;
        }

        public MutationDefinition definition() {
            return MUTATIONS.get(operation);
        }

        public String idempotencyKey(CallId id, I input) {
            return id.value();
        }

        public MutationAttempt<O> invoke(Call call, I input) throws InterruptedException {
            String route = path.apply(input);
            if (route == null)
                return failed(
                        "defect", FailureKind.VALIDATION, "invalid Resend resource identifier");
            String key = usesProviderKey ? call.getIdempotencyKey() : null;
            if (usesProviderKey
                    && (key == null
                            || key.isEmpty()
                            || key.getBytes(StandardCharsets.UTF_8).length > 256))
                return failed("defect", FailureKind.VALIDATION, "invalid provider idempotency key");
            byte[] bodyBytes = null;
            if (requestFields != null) {
                try {
                    JsonNode fields = requestFields.apply(input);
                    if (fields != null) bodyBytes = JSON.writeValueAsBytes(fields);
                } catch (IOException | IllegalArgumentException invalid) {
                    return failed("defect", FailureKind.VALIDATION, "invalid Resend update fields");
                }
            }
            if (definition().getRepeatOnUnknown() == RepeatOnUnknown.LIMITED)
                return invokeLimited(call, input, route, bodyBytes);
            try (ProviderHttpResponse response =
                    transport.send(resourceRequest(call, method, route, bodyBytes, key))) {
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
                    if (definiteRefusal(status) && hasRefusalName(response)) {
                        if (status == 404
                                && definition().getBranches().stream()
                                        .anyMatch(branch -> "notFound".equals(branch.getId())))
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
                    return MutationAttempt.branch(
                            successBranch, decode.apply(input, fields), Receipt.empty());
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

        private MutationAttempt<O> invokeLimited(Call call, I input, String route, byte[] body)
                throws InterruptedException {
            Fence fence;
            try {
                fence =
                        new Fence(
                                call,
                                definition().getStepDefaults().getExecuteMethodTimeout(),
                                Fence.DEFAULT_WRITE_WINDOW_FRACTION,
                                call.getMaxSends());
            } catch (IllegalArgumentException failure) {
                return failed("defect", FailureKind.LOCAL_DEFECT, "dispatch fence is unavailable");
            }
            try {
                if (call.getContext().hasLastHeartbeatValue()) {
                    JsonNode prior = call.getContext().getLastHeartbeatValue(JsonNode.class);
                    if (prior != null && !prior.isNull() && !prior.isObject()) {
                        return retry(
                                FailureKind.AVAILABILITY,
                                "create checkpoint cannot be read",
                                Duration.ZERO);
                    }
                }
            } catch (RuntimeException failure) {
                return retry(
                        FailureKind.AVAILABILITY,
                        "create checkpoint cannot be read",
                        Duration.ZERO);
            }
            DispatchDecision decision = fence.decide();
            if (decision.getKind() == DecisionKind.FAIL_CLOSED)
                return retry(
                        FailureKind.AVAILABILITY,
                        "create checkpoint cannot be trusted",
                        Duration.ZERO);
            if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED
                    || decision.getKind() == DecisionKind.READ_BACK_THEN_RESEND_ALLOWED) {
                if (!canFinishLookup(call, input))
                    return retry(
                            FailureKind.AVAILABILITY,
                            "provider read-back is temporarily unavailable",
                            Duration.ZERO);
                if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED) return uncertain();
            }
            ProviderHttpRequest request;
            try {
                request = resourceRequest(call, "POST", route, body, null);
            } catch (ResourceCredentialFailure | IllegalArgumentException error) {
                if (decision.getMaximumPriorSends() > 0) {
                    return retry(
                            FailureKind.AVAILABILITY,
                            "connection unavailable after a possible create",
                            Duration.ZERO);
                }
                try {
                    fence.recordNotSent();
                } catch (CheckpointException | DispatchNotAllowedException failure) {
                    return retry(
                            FailureKind.AVAILABILITY,
                            "no-send checkpoint unavailable",
                            Duration.ZERO);
                }
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "connection credentials or request are invalid");
            }
            LimitedResponse response;
            try {
                response = fence.dispatch(deadline -> readLimitedResponse(request));
            } catch (CheckpointException
                    | DispatchNotAllowedException
                    | InsufficientAttemptTimeException failure) {
                return retry(
                        FailureKind.AVAILABILITY, "create dispatch did not start", Duration.ZERO);
            } catch (WriteWindowTimeoutException timeout) {
                response =
                        new LimitedResponse(
                                timeout.getObservedStatus() == null
                                        ? 0
                                        : timeout.getObservedStatus(),
                                Duration.ZERO,
                                null);
            } catch (IOException unknown) {
                response = new LimitedResponse(0, Duration.ZERO, null);
            }
            int status = response.status;
            if (status == 429 || status == 503) {
                try {
                    fence.recordCanResend();
                } catch (CheckpointException | DispatchNotAllowedException failure) {
                    return retry(
                            FailureKind.AVAILABILITY,
                            "retry checkpoint unavailable",
                            Duration.ZERO);
                }
                FailureKind kind =
                        status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY;
                return retry(kind, "provider did not process create", response.retryAfter);
            }
            if (response.content != null) {
                try {
                    JsonNode fields =
                            JSON.readTree(new String(response.content, StandardCharsets.UTF_8));
                    if (fields != null && fields.isObject()) {
                        if (status >= 200 && status <= 202)
                            return MutationAttempt.branch(
                                    successBranch, decode.apply(input, fields), Receipt.empty());
                        if (decision.getMaximumPriorSends() == 0
                                && definiteRefusal(status)
                                && !text(field(fields, "name")).isEmpty()
                                && text(field(fields, "id")).isEmpty()) {
                            try {
                                fence.recordCanResend();
                            } catch (CheckpointException | DispatchNotAllowedException failure) {
                                return retry(
                                        FailureKind.AVAILABILITY,
                                        "refusal checkpoint unavailable",
                                        Duration.ZERO);
                            }
                            if (status == 404
                                    && definition().getBranches().stream()
                                            .anyMatch(branch -> "notFound".equals(branch.getId())))
                                return failed(
                                        "notFound",
                                        FailureKind.NOT_FOUND,
                                        "provider resource was not found");
                            return failed(
                                    "providerRejected",
                                    FailureKind.PROVIDER_REJECTION,
                                    "provider rejected the request with HTTP " + status);
                        }
                    }
                } catch (IOException | IllegalArgumentException malformed) {
                    // The provider may have processed the unconfirmed request.
                }
            }

            Duration delay =
                    status == 408 || status >= 500 || response.content == null
                            ? response.retryAfter
                            : Duration.ZERO;
            if (decision.getMaximumPriorSends() + 1 >= call.getMaxSends()) {
                return canFinishLookup(call, input)
                        ? uncertain()
                        : retry(
                                FailureKind.AVAILABILITY,
                                "provider read-back is unavailable",
                                delay);
            }
            return retry(FailureKind.AVAILABILITY, "create outcome is unknown", delay);
        }

        private boolean canFinishLookup(Call call, I input) throws InterruptedException {
            if (readBack == null) return true;
            try {
                readBack.run(call, input);
                return true;
            } catch (IOException
                    | IllegalArgumentException
                    | ResourceCredentialFailure unavailable) {
                return false;
            }
        }

        private MutationAttempt<O> uncertain() {
            return MutationAttempt.uncertain(
                    empty,
                    new Failure(
                            FailureKind.TRANSPORT,
                            "resend",
                            operation,
                            "send cap reached without a request-unique confirmation"),
                    Receipt.empty());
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
                    transport.send(resourceRequest(call, "GET", route, null, null))) {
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

    private static boolean definiteRefusal(int status) {
        return status == 400
                || status == 401
                || status == 403
                || status == 404
                || status == 411
                || status == 413
                || status == 414
                || status == 415
                || status == 422;
    }

    private LimitedResponse readLimitedResponse(ProviderHttpRequest request) throws IOException {
        try (ProviderHttpResponse response = transport.send(request)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            byte[] content;
            try {
                content = response.readBoundedBody(maxResponseBytes);
            } catch (IOException interruptedBody) {
                content = null;
            }
            return new LimitedResponse(status, delay, content);
        }
    }

    private static final class LimitedResponse {
        final int status;
        final Duration retryAfter;
        final byte[] content;

        LimitedResponse(int status, Duration retryAfter, byte[] content) {
            this.status = status;
            this.retryAfter = retryAfter;
            this.content = content;
        }
    }

    private ProviderHttpRequest resourceRequest(
            Call call, String method, String route, byte[] body, String keyHeader)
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
        ProviderHttpRequest.Builder request =
                ProviderHttpRequest.newBuilder(method, baseUrl + route)
                        .header("Authorization", "Bearer " + key.reveal())
                        .header("Accept", "application/json")
                        .header("User-Agent", "superdurable-resend/0.1");
        if (keyHeader != null) request.header("Idempotency-Key", keyHeader);
        if (body != null) request.header("Content-Type", "application/json").body(body);
        return request.build();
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
