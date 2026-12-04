// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationResult;
import io.superdurable.dexconnectors.sdk.MutationStep;
import io.superdurable.dexconnectors.sdk.QueryResult;
import io.superdurable.dexconnectors.sdk.QueryStep;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.StepAnnotations;
import java.util.function.Function;

/** Typed Dex Step factories for Zoho CRM. */
public final class ZohoCrmSteps {
    private ZohoCrmSteps() {}

    /**
     * Build a FindRecords Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Zoho CRM query
     * @param connection the Zoho CRM connection used by this Step
     * @param mapInput the mapping from Step input to query input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> QueryStep.ConfigBuilder<Input, FindRecordsInput, FindRecordsOutput, FindRecordsResult>
            newFindRecordsStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<FindRecordsInput, FindRecordsOutput> operation, ConnectionRef connection,
                    Function<Input, FindRecordsInput> mapInput) {
        if (!"zoho".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Zoho CRM connection provider differs");
        }
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                FindRecordsResult::new);
    }

    /** Typed Dex result from FindRecords. */
    public static final class FindRecordsResult extends QueryResult<FindRecordsOutput> {
        /**
         * Reconstruct the recorded query result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the query receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public FindRecordsResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") FindRecordsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Build a GetRecord Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Zoho CRM query
     * @param connection the Zoho CRM connection used by this Step
     * @param mapInput the mapping from Step input to query input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> QueryStep.ConfigBuilder<Input, GetRecordInput, ZohoRecord, GetRecordResult>
            newGetRecordStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<GetRecordInput, ZohoRecord> operation, ConnectionRef connection,
                    Function<Input, GetRecordInput> mapInput) {
        if (!"zoho".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Zoho CRM connection provider differs");
        }
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                GetRecordResult::new);
    }

    /** Typed Dex result from GetRecord. */
    public static final class GetRecordResult extends QueryResult<ZohoRecord> {
        /**
         * Reconstruct the recorded query result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the query receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public GetRecordResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") ZohoRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Build a ListModifiedRecords Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Zoho CRM query
     * @param connection the Zoho CRM connection used by this Step
     * @param mapInput the mapping from Step input to query input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> QueryStep.ConfigBuilder<Input, ListModifiedRecordsInput, ListModifiedRecordsOutput, ListModifiedRecordsResult>
            newListModifiedRecordsStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<ListModifiedRecordsInput, ListModifiedRecordsOutput> operation, ConnectionRef connection,
                    Function<Input, ListModifiedRecordsInput> mapInput) {
        if (!"zoho".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Zoho CRM connection provider differs");
        }
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                ListModifiedRecordsResult::new);
    }

    /** Typed Dex result from ListModifiedRecords. */
    public static final class ListModifiedRecordsResult extends QueryResult<ListModifiedRecordsOutput> {
        /**
         * Reconstruct the recorded query result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the query receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public ListModifiedRecordsResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") ListModifiedRecordsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Build a ListModuleFields Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Zoho CRM query
     * @param connection the Zoho CRM connection used by this Step
     * @param mapInput the mapping from Step input to query input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> QueryStep.ConfigBuilder<Input, ListModuleFieldsInput, ListModuleFieldsOutput, ListModuleFieldsResult>
            newListModuleFieldsStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<ListModuleFieldsInput, ListModuleFieldsOutput> operation, ConnectionRef connection,
                    Function<Input, ListModuleFieldsInput> mapInput) {
        if (!"zoho".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Zoho CRM connection provider differs");
        }
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                ListModuleFieldsResult::new);
    }

    /** Typed Dex result from ListModuleFields. */
    public static final class ListModuleFieldsResult extends QueryResult<ListModuleFieldsOutput> {
        /**
         * Reconstruct the recorded query result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the query receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public ListModuleFieldsResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") ListModuleFieldsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Build a UpsertRecord Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Zoho CRM mutation
     * @param connection the Zoho CRM connection used by this Step
     * @param mapInput the mapping from Step input to mutation input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> MutationStep.ConfigBuilder<Input, UpsertRecordInput, UpsertRecordOutput, UpsertRecordResult>
            newUpsertRecordStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Mutation<UpsertRecordInput, UpsertRecordOutput> operation, ConnectionRef connection,
                    Function<Input, UpsertRecordInput> mapInput) {
        if (!"zoho".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Zoho CRM connection provider differs");
        }
        return MutationStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                UpsertRecordResult::new);
    }

    /** Typed Dex result from UpsertRecord. */
    public static final class UpsertRecordResult extends MutationResult<UpsertRecordOutput> {
        /**
         * Reconstruct the recorded mutation result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the mutation receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public UpsertRecordResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") UpsertRecordOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Build a UpdateRecord Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Zoho CRM mutation
     * @param connection the Zoho CRM connection used by this Step
     * @param mapInput the mapping from Step input to mutation input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> MutationStep.ConfigBuilder<Input, UpdateRecordInput, UpdateRecordOutput, UpdateRecordResult>
            newUpdateRecordStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Mutation<UpdateRecordInput, UpdateRecordOutput> operation, ConnectionRef connection,
                    Function<Input, UpdateRecordInput> mapInput) {
        if (!"zoho".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Zoho CRM connection provider differs");
        }
        return MutationStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                UpdateRecordResult::new);
    }

    /** Typed Dex result from UpdateRecord. */
    public static final class UpdateRecordResult extends MutationResult<UpdateRecordOutput> {
        /**
         * Reconstruct the recorded mutation result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the mutation receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public UpdateRecordResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") UpdateRecordOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }
}
