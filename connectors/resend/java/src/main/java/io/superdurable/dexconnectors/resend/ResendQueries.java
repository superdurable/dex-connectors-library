// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.resend.ResendModels.*;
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
}
