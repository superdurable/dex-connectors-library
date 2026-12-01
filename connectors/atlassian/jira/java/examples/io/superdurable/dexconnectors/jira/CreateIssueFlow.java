// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.List;

/** Create a Jira issue and confirm any earlier send using its Call ID property. */
public final class CreateIssueFlow implements Flow<CreateIssueFlow.IssueRequest> {
    private static final String CONNECTION_NAME = "jira";
    private final Mutation<CreateIssueInput, CreateIssueOutput> operation;

    /** Bind this Flow to the example's static Jira connection. */
    public CreateIssueFlow(Mutation<CreateIssueInput, CreateIssueOutput> operation) {
        this.operation = operation;
    }

    @Override public String getFlowType() {
        return "JavaJiraCreateIssue";
    }

    @Override public StepList<IssueRequest> getSteps() {
        return StepList.startStep(new WriteIssue(operation));
    }

    @Override public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input for the Jira lookup example. */
    public static final class IssueRequest {
        /** Project key when projectId is blank. */
        public String projectKey;

        /** Project ID when projectKey is blank. */
        public String projectId;

        /** Issue type name when issueTypeId is blank. */
        public String issueTypeName;

        /** Issue type ID when issueTypeName is blank. */
        public String issueTypeId;

        /** One-line title of up to 255 characters. */
        public String summary;

        /** Optional plain-text description. */
        public String description;

        /** Optional labels without whitespace. */
        public List<String> labels;

        /** Optional Atlassian account ID for the assignee. */
        public String assigneeAccountId;

        /** Create an input for the Dex JSON decoder. */
        public IssueRequest() {}
    }

    // dex:group group-id:jira-issues group-label:"Jira issues"
    // dex:explanation text:"Create a Jira issue and confirm any earlier send using its Call ID property."
    public static final class WriteIssue implements Step<IssueRequest> {
        private final Mutation<CreateIssueInput, CreateIssueOutput> operation;

        WriteIssue(Mutation<CreateIssueInput, CreateIssueOutput> operation) {
            this.operation = operation;
        }

        @Override public Class<IssueRequest> getInputType() { return IssueRequest.class; }

        @Override public StepOptions getStepOptions() {
            return JiraExampleSteps.stepOptions(operation.definition().getStepDefaults());
        }

        @Override public StepDecision execute(Context context, IssueRequest input) {
            Call call = Call.forStep(context, new ConnectionRef("atlassian", CONNECTION_NAME),
                    operation.definition().getOperation(), operation.definition().getMaxSends());
            CreateIssueInput request = new CreateIssueInput(input.projectKey, input.projectId, input.issueTypeName,
                    input.issueTypeId, input.summary, input.description, input.labels, input.assigneeAccountId);
            MutationResult<CreateIssueOutput> result = JiraExampleSteps.run(operation, call, request);
            if (!"created".equals(result.getBranch())) {
                return StepDecision.forceFail("Jira selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
