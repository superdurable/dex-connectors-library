// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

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
import io.superdurable.dexconnectors.resend.TemplatesModels.*;
import io.superdurable.dexconnectors.resend.WebhooksModels.*;
import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Resend. */
public final class ResendQueries {
    private ResendQueries() {}

    /** Concrete Dex Step input for the getEmail result. */
    public static final class GetEmailResult extends QueryResult<Email> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetEmailResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Email value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getEmail query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetEmailInput, Email, GetEmailResult> newGetEmailStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetEmailInput, Email> operation,
                    ConnectionRef connection,
                    Function<I, GetEmailInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetEmailResult::new);
    }

    /** Concrete Dex Step input for the listEmails result. */
    public static final class ListEmailsResult extends QueryResult<EmailPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListEmailsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EmailPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listEmails query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListEmailsInput, EmailPage, ListEmailsResult>
                    newListEmailsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListEmailsInput, EmailPage> operation,
                            ConnectionRef connection,
                            Function<I, ListEmailsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListEmailsResult::new);
    }

    /** Concrete Dex Step input for the getContact result. */
    public static final class GetContactResult extends QueryResult<Contact> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetContactResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Contact value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getContact query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetContactInput, Contact, GetContactResult>
                    newGetContactStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetContactInput, Contact> operation,
                            ConnectionRef connection,
                            Function<I, GetContactInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetContactResult::new);
    }

    /** Concrete Dex Step input for the listContacts result. */
    public static final class ListContactsResult extends QueryResult<ContactPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListContactsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContactPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listContacts query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListContactsInput, ContactPage, ListContactsResult>
                    newListContactsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListContactsInput, ContactPage> operation,
                            ConnectionRef connection,
                            Function<I, ListContactsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListContactsResult::new);
    }

    /** Concrete Dex Step input for the getDomain result. */
    public static final class GetDomainResult extends QueryResult<Domain> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetDomainResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Domain value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getDomain query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetDomainInput, Domain, GetDomainResult> newGetDomainStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetDomainInput, Domain> operation,
                    ConnectionRef connection,
                    Function<I, GetDomainInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetDomainResult::new);
    }

    /** Concrete Dex Step input for the listDomains result. */
    public static final class ListDomainsResult extends QueryResult<DomainPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListDomainsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DomainPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listDomains query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListDomainsInput, DomainPage, ListDomainsResult>
                    newListDomainsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListDomainsInput, DomainPage> operation,
                            ConnectionRef connection,
                            Function<I, ListDomainsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListDomainsResult::new);
    }

    /** Concrete Dex Step input for the getSegment result. */
    public static final class GetSegmentResult extends QueryResult<Segment> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetSegmentResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Segment value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getSegment query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetSegmentInput, Segment, GetSegmentResult>
                    newGetSegmentStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetSegmentInput, Segment> operation,
                            ConnectionRef connection,
                            Function<I, GetSegmentInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetSegmentResult::new);
    }

    /** Concrete Dex Step input for the listSegments result. */
    public static final class ListSegmentsResult extends QueryResult<SegmentPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListSegmentsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SegmentPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listSegments query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListSegmentsInput, SegmentPage, ListSegmentsResult>
                    newListSegmentsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListSegmentsInput, SegmentPage> operation,
                            ConnectionRef connection,
                            Function<I, ListSegmentsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListSegmentsResult::new);
    }

    /** Concrete Dex Step input for the getTopic result. */
    public static final class GetTopicResult extends QueryResult<Topic> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetTopicResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Topic value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getTopic query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetTopicInput, Topic, GetTopicResult> newGetTopicStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetTopicInput, Topic> operation,
                    ConnectionRef connection,
                    Function<I, GetTopicInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetTopicResult::new);
    }

    /** Concrete Dex Step input for the listTopics result. */
    public static final class ListTopicsResult extends QueryResult<TopicPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListTopicsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TopicPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listTopics query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListTopicsInput, TopicPage, ListTopicsResult>
                    newListTopicsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListTopicsInput, TopicPage> operation,
                            ConnectionRef connection,
                            Function<I, ListTopicsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListTopicsResult::new);
    }

    /** Concrete Dex Step input for the getBroadcast result. */
    public static final class GetBroadcastResult extends QueryResult<Broadcast> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetBroadcastResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Broadcast value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getBroadcast query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetBroadcastInput, Broadcast, GetBroadcastResult>
                    newGetBroadcastStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetBroadcastInput, Broadcast> operation,
                            ConnectionRef connection,
                            Function<I, GetBroadcastInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetBroadcastResult::new);
    }

    /** Concrete Dex Step input for the listBroadcasts result. */
    public static final class ListBroadcastsResult extends QueryResult<BroadcastPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListBroadcastsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") BroadcastPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listBroadcasts query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListBroadcastsInput, BroadcastPage, ListBroadcastsResult>
                    newListBroadcastsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListBroadcastsInput, BroadcastPage> operation,
                            ConnectionRef connection,
                            Function<I, ListBroadcastsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListBroadcastsResult::new);
    }

    /** Concrete Dex Step input for the getTemplate result. */
    public static final class GetTemplateResult extends QueryResult<Template> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetTemplateResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Template value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getTemplate query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetTemplateInput, Template, GetTemplateResult>
                    newGetTemplateStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetTemplateInput, Template> operation,
                            ConnectionRef connection,
                            Function<I, GetTemplateInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetTemplateResult::new);
    }

    /** Concrete Dex Step input for the listTemplates result. */
    public static final class ListTemplatesResult extends QueryResult<TemplatePage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListTemplatesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TemplatePage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listTemplates query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListTemplatesInput, TemplatePage, ListTemplatesResult>
                    newListTemplatesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListTemplatesInput, TemplatePage> operation,
                            ConnectionRef connection,
                            Function<I, ListTemplatesInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListTemplatesResult::new);
    }

    /** Concrete Dex Step input for the getWebhook result. */
    public static final class GetWebhookResult extends QueryResult<Webhook> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetWebhookResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Webhook value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getWebhook query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetWebhookInput, Webhook, GetWebhookResult>
                    newGetWebhookStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetWebhookInput, Webhook> operation,
                            ConnectionRef connection,
                            Function<I, GetWebhookInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetWebhookResult::new);
    }

    /** Concrete Dex Step input for the listWebhooks result. */
    public static final class ListWebhooksResult extends QueryResult<WebhookPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListWebhooksResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") WebhookPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listWebhooks query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListWebhooksInput, WebhookPage, ListWebhooksResult>
                    newListWebhooksStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListWebhooksInput, WebhookPage> operation,
                            ConnectionRef connection,
                            Function<I, ListWebhooksInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListWebhooksResult::new);
    }

    /** Concrete Dex Step input for the getWebhookEvent result. */
    public static final class GetWebhookEventResult extends QueryResult<WebhookEvent> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetWebhookEventResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") WebhookEvent value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getWebhookEvent query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetWebhookEventInput, WebhookEvent, GetWebhookEventResult>
                    newGetWebhookEventStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetWebhookEventInput, WebhookEvent> operation,
                            ConnectionRef connection,
                            Function<I, GetWebhookEventInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetWebhookEventResult::new);
    }

    /** Concrete Dex Step input for the listWebhookEvents result. */
    public static final class ListWebhookEventsResult extends QueryResult<WebhookEventPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListWebhookEventsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") WebhookEventPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listWebhookEvents query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListWebhookEventsInput, WebhookEventPage, ListWebhookEventsResult>
                    newListWebhookEventsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListWebhookEventsInput, WebhookEventPage> operation,
                            ConnectionRef connection,
                            Function<I, ListWebhookEventsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListWebhookEventsResult::new);
    }

    /** Concrete Dex Step input for the listWebhookEventAttempts result. */
    public static final class ListWebhookEventAttemptsResult
            extends QueryResult<WebhookEventAttemptPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListWebhookEventAttemptsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") WebhookEventAttemptPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the listWebhookEventAttempts query to a named Resend connection and its branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListWebhookEventAttemptsInput,
                            WebhookEventAttemptPage,
                            ListWebhookEventAttemptsResult>
                    newListWebhookEventAttemptsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListWebhookEventAttemptsInput, WebhookEventAttemptPage> operation,
                            ConnectionRef connection,
                            Function<I, ListWebhookEventAttemptsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListWebhookEventAttemptsResult::new);
    }

    /** Concrete Dex Step input for the getInbox result. */
    public static final class GetInboxResult extends QueryResult<Inbox> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetInboxResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Inbox value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getInbox query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetInboxInput, Inbox, GetInboxResult> newGetInboxStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetInboxInput, Inbox> operation,
                    ConnectionRef connection,
                    Function<I, GetInboxInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetInboxResult::new);
    }

    /** Concrete Dex Step input for the listInboxes result. */
    public static final class ListInboxesResult extends QueryResult<InboxPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListInboxesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listInboxes query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListInboxesInput, InboxPage, ListInboxesResult>
                    newListInboxesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListInboxesInput, InboxPage> operation,
                            ConnectionRef connection,
                            Function<I, ListInboxesInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListInboxesResult::new);
    }

    /** Concrete Dex Step input for the getInboxThread result. */
    public static final class GetInboxThreadResult extends QueryResult<InboxThreadReference> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetInboxThreadResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxThreadReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getInboxThread query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, GetInboxThreadInput, InboxThreadReference, GetInboxThreadResult>
                    newGetInboxThreadStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetInboxThreadInput, InboxThreadReference> operation,
                            ConnectionRef connection,
                            Function<I, GetInboxThreadInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetInboxThreadResult::new);
    }

    /** Concrete Dex Step input for the listInboxLabels result. */
    public static final class ListInboxLabelsResult extends QueryResult<InboxLabelList> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListInboxLabelsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxLabelList value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listInboxLabels query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListInboxLabelsInput, InboxLabelList, ListInboxLabelsResult>
                    newListInboxLabelsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListInboxLabelsInput, InboxLabelList> operation,
                            ConnectionRef connection,
                            Function<I, ListInboxLabelsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListInboxLabelsResult::new);
    }

    /** Concrete Dex Step input for the getInboxAgent result. */
    public static final class GetInboxAgentResult extends QueryResult<InboxAgentSettings> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetInboxAgentResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxAgentSettings value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getInboxAgent query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetInboxAgentInput, InboxAgentSettings, GetInboxAgentResult>
                    newGetInboxAgentStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetInboxAgentInput, InboxAgentSettings> operation,
                            ConnectionRef connection,
                            Function<I, GetInboxAgentInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetInboxAgentResult::new);
    }

    /** Concrete Dex Step input for the getAutomation result. */
    public static final class GetAutomationResult extends QueryResult<Automation> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetAutomationResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Automation value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getAutomation query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetAutomationInput, Automation, GetAutomationResult>
                    newGetAutomationStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetAutomationInput, Automation> operation,
                            ConnectionRef connection,
                            Function<I, GetAutomationInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetAutomationResult::new);
    }

    /** Concrete Dex Step input for the listAutomations result. */
    public static final class ListAutomationsResult extends QueryResult<AutomationPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListAutomationsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AutomationPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listAutomations query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListAutomationsInput, AutomationPage, ListAutomationsResult>
                    newListAutomationsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListAutomationsInput, AutomationPage> operation,
                            ConnectionRef connection,
                            Function<I, ListAutomationsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListAutomationsResult::new);
    }

    /** Concrete Dex Step input for the getAutomationRun result. */
    public static final class GetAutomationRunResult extends QueryResult<AutomationRun> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetAutomationRunResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AutomationRun value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getAutomationRun query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetAutomationRunInput, AutomationRun, GetAutomationRunResult>
                    newGetAutomationRunStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetAutomationRunInput, AutomationRun> operation,
                            ConnectionRef connection,
                            Function<I, GetAutomationRunInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetAutomationRunResult::new);
    }

    /** Concrete Dex Step input for the listAutomationRuns result. */
    public static final class ListAutomationRunsResult extends QueryResult<AutomationRunPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListAutomationRunsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AutomationRunPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listAutomationRuns query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListAutomationRunsInput, AutomationRunPage, ListAutomationRunsResult>
                    newListAutomationRunsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListAutomationRunsInput, AutomationRunPage> operation,
                            ConnectionRef connection,
                            Function<I, ListAutomationRunsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListAutomationRunsResult::new);
    }

    /** Concrete Dex Step input for the getContactImport result. */
    public static final class GetContactImportResult extends QueryResult<ContactImport> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetContactImportResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContactImport value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getContactImport query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetContactImportInput, ContactImport, GetContactImportResult>
                    newGetContactImportStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetContactImportInput, ContactImport> operation,
                            ConnectionRef connection,
                            Function<I, GetContactImportInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetContactImportResult::new);
    }

    /** Concrete Dex Step input for the listContactImports result. */
    public static final class ListContactImportsResult extends QueryResult<ContactImportPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListContactImportsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContactImportPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listContactImports query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListContactImportsInput, ContactImportPage, ListContactImportsResult>
                    newListContactImportsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListContactImportsInput, ContactImportPage> operation,
                            ConnectionRef connection,
                            Function<I, ListContactImportsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListContactImportsResult::new);
    }

    /** Concrete Dex Step input for the listContactSegments result. */
    public static final class ListContactSegmentsResult extends QueryResult<SegmentPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListContactSegmentsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SegmentPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listContactSegments query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListContactSegmentsInput, SegmentPage, ListContactSegmentsResult>
                    newListContactSegmentsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListContactSegmentsInput, SegmentPage> operation,
                            ConnectionRef connection,
                            Function<I, ListContactSegmentsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListContactSegmentsResult::new);
    }

    /** Concrete Dex Step input for the listSegmentContacts result. */
    public static final class ListSegmentContactsResult extends QueryResult<ContactPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListSegmentContactsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContactPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listSegmentContacts query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListSegmentContactsInput, ContactPage, ListSegmentContactsResult>
                    newListSegmentContactsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListSegmentContactsInput, ContactPage> operation,
                            ConnectionRef connection,
                            Function<I, ListSegmentContactsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListSegmentContactsResult::new);
    }

    /** Concrete Dex Step input for the getContactTopics result. */
    public static final class GetContactTopicsResult extends QueryResult<ContactTopicPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetContactTopicsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContactTopicPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getContactTopics query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, GetContactTopicsInput, ContactTopicPage, GetContactTopicsResult>
                    newGetContactTopicsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetContactTopicsInput, ContactTopicPage> operation,
                            ConnectionRef connection,
                            Function<I, GetContactTopicsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetContactTopicsResult::new);
    }

    /** Concrete Dex Step input for the getSuppression result. */
    public static final class GetSuppressionResult extends QueryResult<Suppression> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetSuppressionResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Suppression value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getSuppression query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetSuppressionInput, Suppression, GetSuppressionResult>
                    newGetSuppressionStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetSuppressionInput, Suppression> operation,
                            ConnectionRef connection,
                            Function<I, GetSuppressionInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetSuppressionResult::new);
    }

    /** Concrete Dex Step input for the listSuppressions result. */
    public static final class ListSuppressionsResult extends QueryResult<SuppressionPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListSuppressionsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SuppressionPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listSuppressions query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListSuppressionsInput, SuppressionPage, ListSuppressionsResult>
                    newListSuppressionsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListSuppressionsInput, SuppressionPage> operation,
                            ConnectionRef connection,
                            Function<I, ListSuppressionsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListSuppressionsResult::new);
    }

    /** Concrete Dex Step input for the getReceivedEmail result. */
    public static final class GetReceivedEmailResult extends QueryResult<ReceivedEmail> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetReceivedEmailResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ReceivedEmail value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getReceivedEmail query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetReceivedEmailInput, ReceivedEmail, GetReceivedEmailResult>
                    newGetReceivedEmailStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetReceivedEmailInput, ReceivedEmail> operation,
                            ConnectionRef connection,
                            Function<I, GetReceivedEmailInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetReceivedEmailResult::new);
    }

    /** Concrete Dex Step input for the listReceivedEmails result. */
    public static final class ListReceivedEmailsResult extends QueryResult<ReceivedEmailPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListReceivedEmailsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ReceivedEmailPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listReceivedEmails query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListReceivedEmailsInput, ReceivedEmailPage, ListReceivedEmailsResult>
                    newListReceivedEmailsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListReceivedEmailsInput, ReceivedEmailPage> operation,
                            ConnectionRef connection,
                            Function<I, ListReceivedEmailsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListReceivedEmailsResult::new);
    }

    /** Concrete Dex Step input for the getEmailAttachment result. */
    public static final class GetEmailAttachmentResult extends QueryResult<EmailAttachment> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetEmailAttachmentResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EmailAttachment value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getEmailAttachment query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, GetEmailAttachmentInput, EmailAttachment, GetEmailAttachmentResult>
                    newGetEmailAttachmentStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetEmailAttachmentInput, EmailAttachment> operation,
                            ConnectionRef connection,
                            Function<I, GetEmailAttachmentInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetEmailAttachmentResult::new);
    }

    /** Concrete Dex Step input for the listEmailAttachments result. */
    public static final class ListEmailAttachmentsResult extends QueryResult<EmailAttachmentPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListEmailAttachmentsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EmailAttachmentPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listEmailAttachments query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListEmailAttachmentsInput,
                            EmailAttachmentPage,
                            ListEmailAttachmentsResult>
                    newListEmailAttachmentsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListEmailAttachmentsInput, EmailAttachmentPage> operation,
                            ConnectionRef connection,
                            Function<I, ListEmailAttachmentsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListEmailAttachmentsResult::new);
    }

    /** Concrete Dex Step input for the getReceivedEmailAttachment result. */
    public static final class GetReceivedEmailAttachmentResult
            extends QueryResult<EmailAttachment> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetReceivedEmailAttachmentResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EmailAttachment value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the getReceivedEmailAttachment query to a named Resend connection and its branch
     * targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            GetReceivedEmailAttachmentInput,
                            EmailAttachment,
                            GetReceivedEmailAttachmentResult>
                    newGetReceivedEmailAttachmentStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetReceivedEmailAttachmentInput, EmailAttachment> operation,
                            ConnectionRef connection,
                            Function<I, GetReceivedEmailAttachmentInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetReceivedEmailAttachmentResult::new);
    }

    /** Concrete Dex Step input for the listReceivedEmailAttachments result. */
    public static final class ListReceivedEmailAttachmentsResult
            extends QueryResult<EmailAttachmentPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListReceivedEmailAttachmentsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EmailAttachmentPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the listReceivedEmailAttachments query to a named Resend connection and its branch
     * targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListReceivedEmailAttachmentsInput,
                            EmailAttachmentPage,
                            ListReceivedEmailAttachmentsResult>
                    newListReceivedEmailAttachmentsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListReceivedEmailAttachmentsInput, EmailAttachmentPage> operation,
                            ConnectionRef connection,
                            Function<I, ListReceivedEmailAttachmentsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListReceivedEmailAttachmentsResult::new);
    }

    /** Concrete Dex Step input for the getDomainClaim result. */
    public static final class GetDomainClaimResult extends QueryResult<DomainClaim> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetDomainClaimResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DomainClaim value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getDomainClaim query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetDomainClaimInput, DomainClaim, GetDomainClaimResult>
                    newGetDomainClaimStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetDomainClaimInput, DomainClaim> operation,
                            ConnectionRef connection,
                            Function<I, GetDomainClaimInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetDomainClaimResult::new);
    }

    /** Concrete Dex Step input for the listInboxThreads result. */
    public static final class ListInboxThreadsResult extends QueryResult<InboxThreadPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListInboxThreadsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxThreadPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listInboxThreads query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListInboxThreadsInput, InboxThreadPage, ListInboxThreadsResult>
                    newListInboxThreadsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListInboxThreadsInput, InboxThreadPage> operation,
                            ConnectionRef connection,
                            Function<I, ListInboxThreadsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListInboxThreadsResult::new);
    }

    /** Concrete Dex Step input for the searchInboxThreads result. */
    public static final class SearchInboxThreadsResult extends QueryResult<InboxThreadPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public SearchInboxThreadsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxThreadPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the searchInboxThreads query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, SearchInboxThreadsInput, InboxThreadPage, SearchInboxThreadsResult>
                    newSearchInboxThreadsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<SearchInboxThreadsInput, InboxThreadPage> operation,
                            ConnectionRef connection,
                            Function<I, SearchInboxThreadsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SearchInboxThreadsResult::new);
    }

    /** Concrete Dex Step input for the listInboxThreadEmails result. */
    public static final class ListInboxThreadEmailsResult
            extends QueryResult<InboxThreadEmailPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListInboxThreadEmailsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxThreadEmailPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listInboxThreadEmails query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListInboxThreadEmailsInput,
                            InboxThreadEmailPage,
                            ListInboxThreadEmailsResult>
                    newListInboxThreadEmailsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListInboxThreadEmailsInput, InboxThreadEmailPage> operation,
                            ConnectionRef connection,
                            Function<I, ListInboxThreadEmailsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListInboxThreadEmailsResult::new);
    }

    /** Concrete Dex Step input for the getInboxThreadEmail result. */
    public static final class GetInboxThreadEmailResult extends QueryResult<InboxThreadEmail> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetInboxThreadEmailResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxThreadEmail value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getInboxThreadEmail query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            GetInboxThreadEmailInput,
                            InboxThreadEmail,
                            GetInboxThreadEmailResult>
                    newGetInboxThreadEmailStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetInboxThreadEmailInput, InboxThreadEmail> operation,
                            ConnectionRef connection,
                            Function<I, GetInboxThreadEmailInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetInboxThreadEmailResult::new);
    }

    /** Concrete Dex Step input for the listInboxDrafts result. */
    public static final class ListInboxDraftsResult extends QueryResult<InboxDraftPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListInboxDraftsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxDraftPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listInboxDrafts query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListInboxDraftsInput, InboxDraftPage, ListInboxDraftsResult>
                    newListInboxDraftsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListInboxDraftsInput, InboxDraftPage> operation,
                            ConnectionRef connection,
                            Function<I, ListInboxDraftsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListInboxDraftsResult::new);
    }

    /** Concrete Dex Step input for the getInboxDraft result. */
    public static final class GetInboxDraftResult extends QueryResult<InboxDraft> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetInboxDraftResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InboxDraft value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getInboxDraft query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetInboxDraftInput, InboxDraft, GetInboxDraftResult>
                    newGetInboxDraftStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetInboxDraftInput, InboxDraft> operation,
                            ConnectionRef connection,
                            Function<I, GetInboxDraftInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetInboxDraftResult::new);
    }

    /** Concrete Dex Step input for the listBroadcastRecipients result. */
    public static final class ListBroadcastRecipientsResult
            extends QueryResult<BroadcastRecipientPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListBroadcastRecipientsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") BroadcastRecipientPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the listBroadcastRecipients query to a named Resend connection and its branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListBroadcastRecipientsInput,
                            BroadcastRecipientPage,
                            ListBroadcastRecipientsResult>
                    newListBroadcastRecipientsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListBroadcastRecipientsInput, BroadcastRecipientPage> operation,
                            ConnectionRef connection,
                            Function<I, ListBroadcastRecipientsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListBroadcastRecipientsResult::new);
    }

    /** Concrete Dex Step input for the getContactProperty result. */
    public static final class GetContactPropertyResult extends QueryResult<ContactProperty> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetContactPropertyResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContactProperty value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getContactProperty query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, GetContactPropertyInput, ContactProperty, GetContactPropertyResult>
                    newGetContactPropertyStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetContactPropertyInput, ContactProperty> operation,
                            ConnectionRef connection,
                            Function<I, GetContactPropertyInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetContactPropertyResult::new);
    }

    /** Concrete Dex Step input for the listContactProperties result. */
    public static final class ListContactPropertiesResult extends QueryResult<ContactPropertyPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListContactPropertiesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContactPropertyPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listContactProperties query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListContactPropertiesInput,
                            ContactPropertyPage,
                            ListContactPropertiesResult>
                    newListContactPropertiesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListContactPropertiesInput, ContactPropertyPage> operation,
                            ConnectionRef connection,
                            Function<I, ListContactPropertiesInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListContactPropertiesResult::new);
    }

    /** Concrete Dex Step input for the getEvent result. */
    public static final class GetEventResult extends QueryResult<Event> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetEventResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Event value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getEvent query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetEventInput, Event, GetEventResult> newGetEventStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetEventInput, Event> operation,
                    ConnectionRef connection,
                    Function<I, GetEventInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetEventResult::new);
    }

    /** Concrete Dex Step input for the listEvents result. */
    public static final class ListEventsResult extends QueryResult<EventPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListEventsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EventPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listEvents query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListEventsInput, EventPage, ListEventsResult>
                    newListEventsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListEventsInput, EventPage> operation,
                            ConnectionRef connection,
                            Function<I, ListEventsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListEventsResult::new);
    }

    /** Concrete Dex Step input for the getUsage result. */
    public static final class GetUsageResult extends QueryResult<AccountUsage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetUsageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AccountUsage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getUsage query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetUsageInput, AccountUsage, GetUsageResult> newGetUsageStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetUsageInput, AccountUsage> operation,
                    ConnectionRef connection,
                    Function<I, GetUsageInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetUsageResult::new);
    }

    /** Concrete Dex Step input for the getEmailMetrics result. */
    public static final class GetEmailMetricsResult extends QueryResult<EmailMetrics> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetEmailMetricsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EmailMetrics value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getEmailMetrics query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetEmailMetricsInput, EmailMetrics, GetEmailMetricsResult>
                    newGetEmailMetricsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetEmailMetricsInput, EmailMetrics> operation,
                            ConnectionRef connection,
                            Function<I, GetEmailMetricsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetEmailMetricsResult::new);
    }

    /** Concrete Dex Step input for the getLog result. */
    public static final class GetLogResult extends QueryResult<RequestLog> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public GetLogResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") RequestLog value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getLog query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetLogInput, RequestLog, GetLogResult> newGetLogStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetLogInput, RequestLog> operation,
                    ConnectionRef connection,
                    Function<I, GetLogInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetLogResult::new);
    }

    /** Concrete Dex Step input for the listLogs result. */
    public static final class ListLogsResult extends QueryResult<RequestLogPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListLogsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") RequestLogPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the listLogs query to a named Resend connection and its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListLogsInput, RequestLogPage, ListLogsResult>
                    newListLogsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListLogsInput, RequestLogPage> operation,
                            ConnectionRef connection,
                            Function<I, ListLogsInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListLogsResult::new);
    }

    /** Concrete Dex Step input for the listBroadcastClickedLinks result. */
    public static final class ListBroadcastClickedLinksResult
            extends QueryResult<BroadcastClickedLinkPage> {
        /** Restore the selected branch, value, receipt and failure from Dex. */
        @JsonCreator
        public ListBroadcastClickedLinksResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") BroadcastClickedLinkPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the listBroadcastClickedLinks query to a named Resend connection and its branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListBroadcastClickedLinksInput,
                            BroadcastClickedLinkPage,
                            ListBroadcastClickedLinksResult>
                    newListBroadcastClickedLinksStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListBroadcastClickedLinksInput, BroadcastClickedLinkPage>
                                    operation,
                            ConnectionRef connection,
                            Function<I, ListBroadcastClickedLinksInput> mapInput) {
        if (!"resend".equals(connection.getProvider()))
            throw new IllegalArgumentException("Resend connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListBroadcastClickedLinksResult::new);
    }
}
