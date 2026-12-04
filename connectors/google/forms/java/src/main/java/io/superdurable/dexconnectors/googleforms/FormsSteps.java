// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleforms;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.googleforms.FormsModels.*;
import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Query Step factories for Google Forms. */
public final class FormsSteps {
    private FormsSteps() {}

    /** Typed Form result with its selected branch, receipt and failure. */
    public static final class FormResult extends QueryResult<Form> {
        /** Restore the persisted Google Forms result. */
        @JsonCreator
        public FormResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Form value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Configure the getForm Query Step with its Google connection, input mapper and branch targets.
     */
    public static <I> QueryStep.ConfigBuilder<I, GetFormInput, Form, FormResult> newGetFormStep(
            String stepType,
            Class<I> inputType,
            StepAnnotations annotations,
            Query<GetFormInput, Form> operation,
            ConnectionRef connection,
            Function<I, GetFormInput> mapInput) {
        if (!"google".equals(connection.getProvider()))
            throw new IllegalArgumentException("Google Forms requires a Google connection");
        return QueryStep.newConfig(
                stepType, inputType, annotations, operation, connection, mapInput, FormResult::new);
    }

    /** Typed FormResponse result with its selected branch, receipt and failure. */
    public static final class FormResponseResult extends QueryResult<FormResponse> {
        /** Restore the persisted Google Forms result. */
        @JsonCreator
        public FormResponseResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") FormResponse value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Configure the getResponse Query Step with its Google connection, input mapper and branch
     * targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, GetResponseInput, FormResponse, FormResponseResult>
                    newGetResponseStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetResponseInput, FormResponse> operation,
                            ConnectionRef connection,
                            Function<I, GetResponseInput> mapInput) {
        if (!"google".equals(connection.getProvider()))
            throw new IllegalArgumentException("Google Forms requires a Google connection");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                FormResponseResult::new);
    }

    /** Typed ResponsePage result with its selected branch, receipt and failure. */
    public static final class ResponsePageResult extends QueryResult<ResponsePage> {
        /** Restore the persisted Google Forms result. */
        @JsonCreator
        public ResponsePageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ResponsePage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Configure the listResponses Query Step with its Google connection, input mapper and branch
     * targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, ListResponsesInput, ResponsePage, ResponsePageResult>
                    newListResponsesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListResponsesInput, ResponsePage> operation,
                            ConnectionRef connection,
                            Function<I, ListResponsesInput> mapInput) {
        if (!"google".equals(connection.getProvider()))
            throw new IllegalArgumentException("Google Forms requires a Google connection");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ResponsePageResult::new);
    }
}
