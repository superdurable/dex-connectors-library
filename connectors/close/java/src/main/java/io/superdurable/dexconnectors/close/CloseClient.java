// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Close CRM record queries, creations, draft sends, updates and deletions. */
public final class CloseClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String BASE_URL = "https://api.close.com/api/v1";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final int byteLimit;

    /** Use the public API, a 30-second request timeout, and a 4 MiB response limit. */
    public CloseClient(CredentialProvider<SecretString> credentials) {
        this(
                credentials,
                BASE_URL,
                new ProviderHttpClient(Duration.ofSeconds(30), AddressPolicy.PUBLIC_HTTPS),
                4 << 20);
    }

    /**
     * Bind a configured API root, a caller-owned transport, and a positive response limit in bytes.
     */
    public CloseClient(
            CredentialProvider<SecretString> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl).replaceAll("/+$", "");
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Close endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static CloseClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "close".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Close connection is missing"));
        if (!"close".equals(selected.getProvider()))
            throw new IllegalArgumentException("Close connection provider differs");
        long timeout = 30000000000L;
        String baseUrl = BASE_URL;
        int limit = 4194304;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Close base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Close timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Close response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Close configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("close", connectionName),
                        material -> {
                            JsonNode token = material.get("api_key");
                            if (material.size() != 1
                                    || token == null
                                    || !token.isTextual()
                                    || token.textValue().isEmpty())
                                throw new IllegalArgumentException("Invalid Close credentials");
                            return new SecretString(token.textValue());
                        },
                        null);
        return new CloseClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** List one page of leads. */
    public Query<ListLeadsInput, LeadPage> listLeads() {
        return new RecordQuery<>(
                this,
                "listLeads",
                "listed",
                new LeadPage(null, false),
                i -> ReadPaths.page("/lead/", null, i.skip, i.limit, 100),
                node -> RecordResponses.page(node, RecordResponses::lead, LeadPage::new));
    }

    /** Read one Close lead by ID. */
    public Query<GetLeadInput, Lead> getLead() {
        return new RecordQuery<>(
                this,
                "getLead",
                "found",
                new Lead(null, null),
                i -> ReadPaths.detail("/lead/", i.leadId, "lead_"),
                RecordResponses::leadDetail);
    }

    /** List one page of contacts. */
    public Query<ListContactsInput, ContactPage> listContacts() {
        return new RecordQuery<>(
                this,
                "listContacts",
                "listed",
                new ContactPage(null, false),
                i -> ReadPaths.page("/contact/", i.leadId, i.skip, i.limit, 100),
                node -> RecordResponses.page(node, RecordResponses::contact, ContactPage::new));
    }

    /** Read one Close contact by ID. */
    public Query<GetContactInput, Contact> getContact() {
        return new RecordQuery<>(
                this,
                "getContact",
                "found",
                new Contact(null, null, null),
                i -> ReadPaths.detail("/contact/", i.contactId, "cont_"),
                RecordResponses::contact);
    }

    /** List one page of opportunities. */
    public Query<ListOpportunitiesInput, OpportunityPage> listOpportunities() {
        return new RecordQuery<>(
                this,
                "listOpportunities",
                "listed",
                new OpportunityPage(null, false),
                i -> ReadPaths.page("/opportunity/", i.leadId, i.skip, i.limit, 250),
                node ->
                        RecordResponses.page(
                                node, RecordResponses::opportunity, OpportunityPage::new));
    }

    /** Read one Close opportunity by ID. */
    public Query<GetOpportunityInput, Opportunity> getOpportunity() {
        return new RecordQuery<>(
                this,
                "getOpportunity",
                "found",
                new Opportunity(null, null, null, null),
                i -> ReadPaths.detail("/opportunity/", i.opportunityId, "oppo_"),
                RecordResponses::opportunity);
    }

    /** List one page of tasks. */
    public Query<ListTasksInput, TaskPage> listTasks() {
        return new RecordQuery<>(
                this,
                "listTasks",
                "listed",
                new TaskPage(null, false),
                i -> ReadPaths.page("/task/", i.leadId, i.skip, i.limit, 1000),
                node -> RecordResponses.page(node, RecordResponses::task, TaskPage::new));
    }

    /** Read one Close task by ID. */
    public Query<GetTaskInput, Task> getTask() {
        return new RecordQuery<>(
                this,
                "getTask",
                "found",
                new Task(null, null, null, false),
                i -> ReadPaths.detail("/task/", i.taskId, "task_"),
                RecordResponses::task);
    }

    /** List one page of notes. */
    public Query<ListNotesInput, NotePage> listNotes() {
        return new RecordQuery<>(
                this,
                "listNotes",
                "listed",
                new NotePage(null, false),
                i -> ReadPaths.page("/activity/note/", i.leadId, i.skip, i.limit, 100),
                node -> RecordResponses.page(node, RecordResponses::note, NotePage::new));
    }

    /** Read one Close note by ID. */
    public Query<GetNoteInput, Note> getNote() {
        return new RecordQuery<>(
                this,
                "getNote",
                "found",
                new Note(null, null, null, null, false),
                i -> ReadPaths.detail("/activity/note/", i.noteId, "acti_"),
                RecordResponses::note);
    }

    /** List one page of call activities. */
    public Query<ListCallsInput, CallPage> listCalls() {
        return new RecordQuery<>(
                this,
                "listCalls",
                "listed",
                new CallPage(null, false),
                i -> ReadPaths.page("/activity/call/", i.leadId, i.skip, i.limit, 100),
                node -> RecordResponses.page(node, RecordResponses::callActivity, CallPage::new));
    }

    /** Read one Close call activity by ID. */
    public Query<GetCallInput, CallActivity> getCall() {
        return new RecordQuery<>(
                this,
                "getCall",
                "found",
                new CallActivity(null, null, null, null, null, null),
                i -> ReadPaths.detail("/activity/call/", i.callId, "acti_"),
                RecordResponses::callActivity);
    }

    /** List one page of email activities. */
    public Query<ListEmailsInput, EmailPage> listEmails() {
        return new RecordQuery<>(
                this,
                "listEmails",
                "listed",
                new EmailPage(null, false),
                i -> ReadPaths.page("/activity/email/", i.leadId, i.skip, i.limit, 100),
                node -> RecordResponses.page(node, RecordResponses::emailActivity, EmailPage::new));
    }

    /** Read one Close email activity by ID. */
    public Query<GetEmailInput, EmailActivity> getEmail() {
        return new RecordQuery<>(
                this,
                "getEmail",
                "found",
                new EmailActivity(null, null, null, null, null, null, null),
                i -> ReadPaths.detail("/activity/email/", i.emailId, "acti_"),
                RecordResponses::emailActivity);
    }

    /** List one page of SMS activities. */
    public Query<ListSMSInput, SMSPage> listSMS() {
        return new RecordQuery<>(
                this,
                "listSMS",
                "listed",
                new SMSPage(null, false),
                i -> ReadPaths.page("/activity/sms/", i.leadId, i.skip, i.limit, 100),
                node -> RecordResponses.page(node, RecordResponses::sMSActivity, SMSPage::new));
    }

    /** Read one Close SMS activity by ID. */
    public Query<GetSMSInput, SMSActivity> getSMS() {
        return new RecordQuery<>(
                this,
                "getSMS",
                "found",
                new SMSActivity(null, null, null, null, null, null),
                i -> ReadPaths.detail("/activity/sms/", i.smsId, "acti_"),
                RecordResponses::sMSActivity);
    }

    /** List one page of meeting activities. */
    public Query<ListMeetingsInput, MeetingPage> listMeetings() {
        return new RecordQuery<>(
                this,
                "listMeetings",
                "listed",
                new MeetingPage(null, false),
                i -> ReadPaths.page("/activity/meeting/", i.leadId, i.skip, i.limit, 100),
                node ->
                        RecordResponses.page(
                                node, RecordResponses::meetingActivity, MeetingPage::new));
    }

    /** Read one Close meeting activity by ID. */
    public Query<GetMeetingInput, MeetingActivity> getMeeting() {
        return new RecordQuery<>(
                this,
                "getMeeting",
                "found",
                new MeetingActivity(null, null, null, null, null, null, null),
                i -> ReadPaths.detail("/activity/meeting/", i.meetingId, "acti_"),
                RecordResponses::meetingActivity);
    }

    /** Delete the selected Close lead. */
    public Mutation<DeleteLeadInput, DeletedLead> deleteLead() {
        return new RecordDeletion<>(
                this,
                "deleteLead",
                "/lead/",
                "lead_",
                "leadId must be a Close lead ID",
                input -> input.leadId,
                DeletedLead::new);
    }

    /** Delete the selected Close contact. */
    public Mutation<DeleteContactInput, DeletedContact> deleteContact() {
        return new RecordDeletion<>(
                this,
                "deleteContact",
                "/contact/",
                "cont_",
                "contactId must be a Close contact ID",
                input -> input.contactId,
                DeletedContact::new);
    }

    /** Delete the selected Close opportunity. */
    public Mutation<DeleteOpportunityInput, DeletedOpportunity> deleteOpportunity() {
        return new RecordDeletion<>(
                this,
                "deleteOpportunity",
                "/opportunity/",
                "oppo_",
                "opportunityId is invalid",
                input -> input.opportunityId,
                DeletedOpportunity::new);
    }

    /** Delete the selected Close task. */
    public Mutation<DeleteTaskInput, DeletedTask> deleteTask() {
        return new RecordDeletion<>(
                this,
                "deleteTask",
                "/task/",
                "task_",
                "taskId is invalid",
                input -> input.taskId,
                DeletedTask::new);
    }

    /** Delete the selected Close note. */
    public Mutation<DeleteNoteInput, DeletedNote> deleteNote() {
        return new RecordDeletion<>(
                this,
                "deleteNote",
                "/activity/note/",
                "acti_",
                "noteId is invalid",
                input -> input.noteId,
                DeletedNote::new);
    }

    /** Delete the selected Close call. */
    public Mutation<DeleteCallInput, DeletedCall> deleteCall() {
        return new RecordDeletion<>(
                this,
                "deleteCall",
                "/activity/call/",
                "acti_",
                "callId is invalid",
                input -> input.callId,
                DeletedCall::new);
    }

    /** Delete the selected Close email. */
    public Mutation<DeleteEmailInput, DeletedEmail> deleteEmail() {
        return new RecordDeletion<>(
                this,
                "deleteEmail",
                "/activity/email/",
                "acti_",
                "emailId is invalid",
                input -> input.emailId,
                DeletedEmail::new);
    }

    /** Delete the selected Close SMS. */
    public Mutation<DeleteSMSInput, DeletedSMS> deleteSMS() {
        return new RecordDeletion<>(
                this,
                "deleteSMS",
                "/activity/sms/",
                "acti_",
                "smsId is invalid",
                input -> input.smsId,
                DeletedSMS::new);
    }

    /** Delete the selected Close meeting. */
    public Mutation<DeleteMeetingInput, DeletedMeeting> deleteMeeting() {
        return new RecordDeletion<>(
                this,
                "deleteMeeting",
                "/activity/meeting/",
                "acti_",
                "meetingId is invalid",
                input -> input.meetingId,
                DeletedMeeting::new);
    }

    /** Replace supplied fields on the selected Close lead. */
    public Mutation<UpdateLeadInput, Lead> updateLead() {
        return new RecordReplacement<>(
                this,
                "updateLead",
                "/lead/",
                "lead_",
                "leadId and at least one valid replacement field are required",
                input -> input.leadId,
                RecordFields::forLead,
                RecordResponses::leadDetail,
                new Lead(null, null));
    }

    /** Replace supplied fields on the selected Close contact. */
    public Mutation<UpdateContactInput, Contact> updateContact() {
        return new RecordReplacement<>(
                this,
                "updateContact",
                "/contact/",
                "cont_",
                "contactId and at least one valid replacement field are required",
                input -> input.contactId,
                RecordFields::forContact,
                RecordResponses::contact,
                new Contact(null, null, null));
    }

    /** Replace supplied fields on the selected Close opportunity. */
    public Mutation<UpdateOpportunityInput, Opportunity> updateOpportunity() {
        return new RecordReplacement<>(
                this,
                "updateOpportunity",
                "/opportunity/",
                "oppo_",
                "opportunityId and at least one valid field are required",
                input -> input.opportunityId,
                RecordFields::forOpportunity,
                RecordResponses::opportunity,
                new Opportunity(null, null, null, null));
    }

    /** Replace supplied fields on the selected Close task. */
    public Mutation<UpdateTaskInput, Task> updateTask() {
        return new RecordReplacement<>(
                this,
                "updateTask",
                "/task/",
                "task_",
                "taskId and at least one valid field are required",
                input -> input.taskId,
                RecordFields::forTask,
                RecordResponses::task,
                new Task(null, null, null, false));
    }

    /** Replace supplied fields on the selected Close note. */
    public Mutation<UpdateNoteInput, Note> updateNote() {
        return new RecordReplacement<>(
                this,
                "updateNote",
                "/activity/note/",
                "acti_",
                "noteId and at least one valid field are required",
                input -> input.noteId,
                RecordFields::forNote,
                RecordResponses::note,
                new Note(null, null, null, null, false));
    }

    /** Replace supplied fields on the selected Close call. */
    public Mutation<UpdateCallInput, CallActivity> updateCall() {
        return new RecordReplacement<>(
                this,
                "updateCall",
                "/activity/call/",
                "acti_",
                "callId and at least one valid field are required",
                input -> input.callId,
                RecordFields::forCall,
                RecordResponses::callActivity,
                new CallActivity(null, null, null, null, null, null));
    }

    /** Replace supplied fields on the selected Close email draft. */
    public Mutation<UpdateEmailDraftInput, EmailActivity> updateEmailDraft() {
        return new RecordReplacement<>(
                this,
                "updateEmailDraft",
                "/activity/email/",
                "acti_",
                "emailId and at least one valid content field are required",
                input -> input.emailId,
                RecordFields::forEmail,
                RecordResponses::emailActivity,
                new EmailActivity(null, null, null, null, null, null, null));
    }

    /** Replace supplied fields on the selected Close sms draft. */
    public Mutation<UpdateSMSDraftInput, SMSActivity> updateSMSDraft() {
        return new RecordReplacement<>(
                this,
                "updateSMSDraft",
                "/activity/sms/",
                "acti_",
                "smsId or text is invalid",
                input -> input.smsId,
                RecordFields::forSMS,
                RecordResponses::sMSActivity,
                new SMSActivity(null, null, null, null, null, null));
    }

    /** Replace supplied fields on the selected Close meeting. */
    public Mutation<UpdateMeetingInput, MeetingActivity> updateMeeting() {
        return new RecordReplacement<>(
                this,
                "updateMeeting",
                "/activity/meeting/",
                "acti_",
                "meetingId and at least one valid field are required",
                input -> input.meetingId,
                RecordFields::forMeeting,
                RecordResponses::meetingActivity,
                new MeetingActivity(null, null, null, null, null, null, null));
    }

    /** Create a Close lead. */
    public Mutation<CreateLeadInput, Lead> createLead() {
        return LimitedRecordWrite.create(
                this,
                "createLead",
                "/lead/",
                "lead_",
                "created",
                CreationFields::createLead,
                RecordResponses::leadDetail,
                value -> value.id,
                new Lead(null, null));
    }

    /** Create a Close contact. */
    public Mutation<CreateContactInput, Contact> createContact() {
        return LimitedRecordWrite.create(
                this,
                "createContact",
                "/contact/",
                "cont_",
                "created",
                CreationFields::createContact,
                RecordResponses::contact,
                value -> value.id,
                new Contact(null, null, null));
    }

    /** Create a Close opportunity. */
    public Mutation<CreateOpportunityInput, Opportunity> createOpportunity() {
        return LimitedRecordWrite.create(
                this,
                "createOpportunity",
                "/opportunity/",
                "oppo_",
                "created",
                CreationFields::createOpportunity,
                RecordResponses::opportunity,
                value -> value.id,
                new Opportunity(null, null, null, null));
    }

    /** Create a Close task. */
    public Mutation<CreateTaskInput, Task> createTask() {
        return LimitedRecordWrite.create(
                this,
                "createTask",
                "/task/",
                "task_",
                "created",
                CreationFields::createTask,
                RecordResponses::task,
                value -> value.id,
                new Task(null, null, null, false));
    }

    /** Create a Close note. */
    public Mutation<CreateNoteInput, Note> createNote() {
        return LimitedRecordWrite.create(
                this,
                "createNote",
                "/activity/note/",
                "acti_",
                "created",
                CreationFields::createNote,
                RecordResponses::note,
                value -> value.id,
                new Note(null, null, null, null, false));
    }

    /** Log a Close call. */
    public Mutation<LogCallInput, CallActivity> logCall() {
        return LimitedRecordWrite.create(
                this,
                "logCall",
                "/activity/call/",
                "acti_",
                "logged",
                CreationFields::logCall,
                RecordResponses::callActivity,
                value -> value.id,
                new CallActivity(null, null, null, null, null, null));
    }

    /** Create a Close email. */
    public Mutation<CreateEmailInput, EmailActivity> createEmail() {
        return LimitedRecordWrite.create(
                this,
                "createEmail",
                "/activity/email/",
                "acti_",
                "created",
                CreationFields::createEmail,
                RecordResponses::emailActivity,
                value -> value.id,
                new EmailActivity(null, null, null, null, null, null, null));
    }

    /** Send the selected Close Email draft. */
    public Mutation<SendEmailDraftInput, EmailActivity> sendEmailDraft() {
        return LimitedRecordWrite.sendDraft(
                this,
                "sendEmailDraft",
                "/activity/email/",
                input -> input.emailId,
                RecordResponses::emailActivity,
                value -> value.status,
                new EmailActivity(null, null, null, null, null, null, null));
    }

    /** Create a Close sms. */
    public Mutation<CreateSMSInput, SMSActivity> createSMS() {
        return LimitedRecordWrite.create(
                this,
                "createSMS",
                "/activity/sms/",
                "acti_",
                "created",
                CreationFields::createSMS,
                RecordResponses::sMSActivity,
                value -> value.id,
                new SMSActivity(null, null, null, null, null, null));
    }

    /** Send the selected Close SMS draft. */
    public Mutation<SendSMSDraftInput, SMSActivity> sendSMSDraft() {
        return LimitedRecordWrite.sendDraft(
                this,
                "sendSMSDraft",
                "/activity/sms/",
                input -> input.smsId,
                RecordResponses::sMSActivity,
                value -> value.status,
                new SMSActivity(null, null, null, null, null, null));
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Close operation definition", error);
        }
    }

    ProviderHttpResponse send(Call call, String method, String path, byte[] body)
            throws IOException, InterruptedException {
        return send(resolveKey(call), method, path, body);
    }

    SecretString resolveKey(Call call) throws CredentialFailure, InterruptedException {
        SecretString key;
        try {
            key = credentials.resolve(call);
        } catch (IOException | RuntimeException error) {
            throw new CredentialFailure();
        }
        if (key == null || !ProviderHttp.isHeaderSafeCredential(key.reveal()))
            throw new CredentialFailure();
        return key;
    }

    ProviderHttpResponse send(SecretString key, String method, String path, byte[] body)
            throws IOException {
        ProviderHttpRequest.Builder request =
                ProviderHttpRequest.newBuilder(method, baseUrl + path)
                        .header("Accept", "application/json")
                        .header(
                                "Authorization",
                                "Basic "
                                        + Base64.getEncoder()
                                                .encodeToString(
                                                        (key.reveal() + ":")
                                                                .getBytes(
                                                                        java.nio.charset
                                                                                .StandardCharsets
                                                                                .UTF_8)));
        if (body != null) request.header("Content-Type", "application/json").body(body);
        return transport.send(request.build());
    }

    static final class CredentialFailure extends IOException {}

    static Duration retryDelay(ProviderHttpResponse response) {
        return ProviderHttp.parseRetryAfter(
                response.getHeaders().first("Retry-After"), Instant.now());
    }

    int byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                CloseClient.class.getResourceAsStream("/META-INF/dex-connectors/close/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Close resource", e);
        }
    }
}
