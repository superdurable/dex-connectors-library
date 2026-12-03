// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package github_test

import (
	"encoding/json"
	"io"
	"math"
	"net/http"
	"net/http/httptest"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/connectors/github/go"
	"github.com/superdurable/dex-connectors-library/connectors/github/go/internal/testsupport"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"github.com/superdurable/dex/sdk-go/dex"
)

const (
	testProjectID  = "PVT_kwDOAbCdEs4AAAAB"
	testItemID     = "PVTI_lADOAbCdEs4AAAABzgAAAAE"
	testIssueID    = "I_kwDOAbCdEs6rdmCq"
	projectsScopes = "project, repo"
)

func TestAddProjectItemResolvesTheIssueURLAndAddsItOnce(t *testing.T) {
	provider := newProjectProvider(t,
		graphQLData(map[string]any{
			"repositoryOwner": map[string]any{"projectV2": map[string]any{"id": testProjectID}},
			"resource":        map[string]any{"__typename": "Issue", "id": testIssueID},
		}),
		graphQLData(map[string]any{"addProjectV2ItemById": map[string]any{"item": map[string]any{"id": testItemID}}}),
	)
	client := newIssueClient(t, provider.server.URL, github.ProjectsAuthMethodID)

	result, err := sdkgo.RunMutation(testsupport.NewDexContext("projects-flow", "add"), client.AddProjectItem(), githubConnection, github.AddProjectItemInput{
		Owner: " octo-org ", ProjectNumber: 7, ContentURL: " https://github.com/octocat/hello-world/issues/42 ",
	})
	require.NoError(t, err)
	require.Equal(t, github.AddProjectItemBranchAdded, result.Branch, result.Failure)
	require.Equal(t, github.AddedProjectItem{ProjectID: testProjectID, ItemID: testItemID, ContentNodeID: testIssueID}, result.Value)
	require.Equal(t, testItemID, result.Receipt.ProviderObjectID)
	requests := provider.recordedRequests()
	require.Len(t, requests, 2)
	require.Equal(t, "/graphql", requests[0].path)
	require.Equal(t, map[string]any{"owner": "octo-org", "number": float64(7), "url": "https://github.com/octocat/hello-world/issues/42"}, requests[0].variables)
	require.Contains(t, requests[0].query, "resource(url: $url)")
	require.Equal(t, map[string]any{"projectId": testProjectID, "contentId": testIssueID}, requests[1].variables)
	require.Contains(t, requests[1].query, "addProjectV2ItemById")
	require.Equal(t, "Bearer repository-token", requests[1].authorization)
	requireRedacted(t, result)
}

func TestAddProjectItemAcceptsANodeIDAndAnEnterpriseBaseURL(t *testing.T) {
	provider := newProjectProvider(t,
		graphQLData(map[string]any{
			"repositoryOwner": map[string]any{"projectV2": map[string]any{"id": testProjectID}},
			"node":            map[string]any{"__typename": "PullRequest", "id": "PR_kwDOAbCdEs5abcde"},
		}),
		graphQLData(map[string]any{"addProjectV2ItemById": map[string]any{"item": map[string]any{"id": testItemID}}}),
	)
	client := newProjectClient(t, provider.server.URL+"/api/v3")

	result, err := sdkgo.RunMutation(testsupport.NewDexContext("projects-flow", "add-node"), client.AddProjectItem(), githubConnection, github.AddProjectItemInput{
		Owner: "octocat", ProjectNumber: 1, ContentNodeID: "PR_kwDOAbCdEs5abcde",
	})
	require.NoError(t, err)
	require.Equal(t, github.AddProjectItemBranchAdded, result.Branch, result.Failure)
	requests := provider.recordedRequests()
	require.Equal(t, "/api/graphql", requests[0].path, "GitHub Enterprise Server serves GraphQL beside /api/v3")
	require.Equal(t, "PR_kwDOAbCdEs5abcde", requests[0].variables["contentId"])
	require.Contains(t, requests[0].query, "node(id: $contentId)")

	provider = newProjectProvider(t,
		graphQLData(map[string]any{
			"repositoryOwner": map[string]any{"projectV2": map[string]any{"id": testProjectID}},
			"node":            map[string]any{"__typename": "Issue", "id": testIssueID},
		}),
		graphQLData(map[string]any{"addProjectV2ItemById": map[string]any{"item": map[string]any{"id": testItemID}}}),
	)
	client = newIssueClient(t, provider.server.URL, github.ProjectsAuthMethodID)
	result, err = sdkgo.RunMutation(testsupport.NewDexContext("projects-flow", "add-node-blank-url"), client.AddProjectItem(), githubConnection, github.AddProjectItemInput{
		Owner: "octocat", ProjectNumber: 1, ContentURL: "  ", ContentNodeID: testIssueID,
	})
	require.NoError(t, err)
	require.Equal(t, github.AddProjectItemBranchAdded, result.Branch, "a blank URL leaves the node ID as the only content")
}

func TestAddProjectItemSelectsNotFoundForAMissingProjectOrContent(t *testing.T) {
	for name, answer := range map[string]projectAnswer{
		"project number": graphQLDataWithErrors(map[string]any{"repositoryOwner": map[string]any{"projectV2": nil}, "resource": nil}, "NOT_FOUND"),
		"owner":          graphQLData(map[string]any{"repositoryOwner": nil, "resource": map[string]any{"__typename": "Issue", "id": testIssueID}}),
		"issue":          graphQLData(map[string]any{"repositoryOwner": map[string]any{"projectV2": map[string]any{"id": testProjectID}}, "resource": nil}),
		"repository URL": graphQLData(map[string]any{"repositoryOwner": map[string]any{"projectV2": map[string]any{"id": testProjectID}}, "resource": map[string]any{"__typename": "Repository", "id": "R_1"}}),
	} {
		t.Run(name, func(t *testing.T) {
			provider := newProjectProvider(t, answer)
			client := newIssueClient(t, provider.server.URL, github.ProjectsAuthMethodID)
			result, err := sdkgo.RunMutation(testsupport.NewDexContext("projects-flow", "add-missing"), client.AddProjectItem(), githubConnection, github.AddProjectItemInput{
				Owner: "octocat", ProjectNumber: 99, ContentURL: "https://github.com/octocat/hello-world/issues/42",
			})
			require.NoError(t, err)
			require.Equal(t, github.AddProjectItemBranchNotFound, result.Branch)
			require.Len(t, provider.recordedRequests(), 1, "nothing is added")
		})
	}
}

func TestAddProjectItemRejectsInvalidInputAndOtherMethodsBeforeCallingGitHub(t *testing.T) {
	for name, input := range map[string]github.AddProjectItemInput{
		"no content":     {Owner: "octocat", ProjectNumber: 1},
		"both contents":  {Owner: "octocat", ProjectNumber: 1, ContentURL: "https://github.com/octocat/hello-world/issues/1", ContentNodeID: testIssueID},
		"project number": {Owner: "octocat", ContentNodeID: testIssueID},
		"owner":          {Owner: "octo cat", ProjectNumber: 1, ContentNodeID: testIssueID},
		"node ID":        {Owner: "octocat", ProjectNumber: 1, ContentNodeID: "I_kw/../x"},
		"URL":            {Owner: "octocat", ProjectNumber: 1, ContentURL: "octocat/hello-world#1"},
	} {
		t.Run(name, func(t *testing.T) {
			provider := newProjectProvider(t)
			client := newIssueClient(t, provider.server.URL, github.ProjectsAuthMethodID)
			result, err := sdkgo.RunMutation(testsupport.NewDexContext("projects-flow", "add-invalid"), client.AddProjectItem(), githubConnection, input)
			require.NoError(t, err)
			require.Equal(t, github.AddProjectItemBranchDefect, result.Branch)
			require.Equal(t, sdkgo.FailureValidation, result.Failure.Kind)
			require.Empty(t, provider.recordedRequests())
		})
	}
	for _, authMethodID := range []string{github.PublicAuthMethodID, github.RepositoryAuthMethodID} {
		provider := newProjectProvider(t)
		client := newIssueClient(t, provider.server.URL, authMethodID)
		result, err := sdkgo.RunMutation(testsupport.NewDexContext("projects-flow", "add-method"), client.AddProjectItem(), githubConnection, github.AddProjectItemInput{
			Owner: "octocat", ProjectNumber: 1, ContentNodeID: testIssueID,
		})
		require.NoError(t, err)
		require.Equal(t, github.AddProjectItemBranchInsufficientScope, result.Branch, authMethodID)
		require.Empty(t, provider.recordedRequests())
	}
}

func TestAddProjectItemSelectsInsufficientScopeForAGrantWithoutProjectBeforeWriting(t *testing.T) {
	provider := newProjectProvider(t, projectAnswer{status: http.StatusOK, scopes: "repo", body: map[string]any{"data": map[string]any{}}})
	client := newIssueClient(t, provider.server.URL, github.ProjectsAuthMethodID)
	result, err := sdkgo.RunMutation(testsupport.NewDexContext("projects-flow", "add-scope"), client.AddProjectItem(), githubConnection, github.AddProjectItemInput{
		Owner: "octocat", ProjectNumber: 1, ContentNodeID: testIssueID,
	})
	require.NoError(t, err)
	require.Equal(t, github.AddProjectItemBranchInsufficientScope, result.Branch)
	require.Len(t, provider.recordedRequests(), 1)

	provider = newProjectProvider(t, graphQLDataWithErrors(nil, "INSUFFICIENT_SCOPES"))
	client = newIssueClient(t, provider.server.URL, github.ProjectsAuthMethodID)
	result, err = sdkgo.RunMutation(testsupport.NewDexContext("projects-flow", "add-scope-error"), client.AddProjectItem(), githubConnection, github.AddProjectItemInput{
		Owner: "octocat", ProjectNumber: 1, ContentNodeID: testIssueID,
	})
	require.NoError(t, err)
	require.Equal(t, github.AddProjectItemBranchInsufficientScope, result.Branch)
}

func TestAddProjectItemRetriesUnknownOutcomesAndSelectsDefiniteRefusals(t *testing.T) {
	lookup := graphQLData(map[string]any{
		"repositoryOwner": map[string]any{"projectV2": map[string]any{"id": testProjectID}},
		"node":            map[string]any{"__typename": "Issue", "id": testIssueID},
	})
	rateLimited := graphQLDataWithErrors(nil, "RATE_LIMITED")
	rateLimited.headers = map[string]string{"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "1772877660"}
	for name, testCase := range map[string]struct {
		answer     projectAnswer
		branch     sdkgo.BranchID
		retryAfter time.Duration
	}{
		"GraphQL rate limit":    {answer: rateLimited, retryAfter: time.Minute},
		"secondary rate limit":  {answer: projectAnswer{status: http.StatusForbidden, headers: map[string]string{"Retry-After": "3"}, body: map[string]any{"message": "secondary rate limit"}}, retryAfter: 3 * time.Second},
		"502":                   {answer: projectAnswer{status: http.StatusBadGateway}},
		"410":                   {answer: projectAnswer{status: http.StatusGone}},
		"untyped GraphQL error": {answer: graphQLDataWithErrors(nil, "")},
		"null item":             {answer: graphQLData(map[string]any{"addProjectV2ItemById": nil})},
		"unparseable answer":    {answer: projectAnswer{status: http.StatusOK, rawBody: "{"}},
		"validation":            {answer: graphQLDataWithErrors(map[string]any{"addProjectV2ItemById": nil}, "VALIDATION"), branch: github.AddProjectItemBranchProviderRejected},
		"401":                   {answer: projectAnswer{status: http.StatusUnauthorized}, branch: github.AddProjectItemBranchAuthorizationRevoked},
		"403":                   {answer: projectAnswer{status: http.StatusForbidden, body: map[string]any{"message": "Resource not accessible by integration"}}, branch: github.AddProjectItemBranchInsufficientScope},
		"FORBIDDEN":             {answer: graphQLDataWithErrors(nil, "FORBIDDEN"), branch: github.AddProjectItemBranchInsufficientScope},
		"422":                   {answer: projectAnswer{status: http.StatusUnprocessableEntity}, branch: github.AddProjectItemBranchProviderRejected},
	} {
		t.Run(name, func(t *testing.T) {
			provider := newProjectProvider(t, lookup, testCase.answer)
			client := newIssueClient(t, provider.server.URL, github.ProjectsAuthMethodID)
			result, err := sdkgo.RunMutation(testsupport.NewDexContext("projects-flow", "add-retry"), client.AddProjectItem(), githubConnection, github.AddProjectItemInput{
				Owner: "octocat", ProjectNumber: 1, ContentNodeID: testIssueID,
			})
			if testCase.branch != "" {
				require.NoError(t, err)
				require.Equal(t, testCase.branch, result.Branch)
				return
			}
			if testCase.retryAfter > 0 {
				var retryAfter *dex.RetryAfterError
				require.ErrorAs(t, err, &retryAfter)
				require.Equal(t, testCase.retryAfter, retryAfter.After)
				return
			}
			var retry *sdkgo.RetryError
			require.ErrorAs(t, err, &retry)
		})
	}
}

func TestSetProjectItemFieldResolvesTheFieldAndOptionByName(t *testing.T) {
	text, number := "Needs a design review", 3.5
	for name, testCase := range map[string]struct {
		input        github.SetProjectItemFieldInput
		wantDocument string
		wantValue    any
		want         github.UpdatedProjectItemField
	}{
		"single select": {
			input:     github.SetProjectItemFieldInput{FieldName: " Status ", SingleSelectOptionName: " In progress "},
			wantValue: map[string]any{"singleSelectOptionId": "47fc9ee4"},
			want: github.UpdatedProjectItemField{FieldName: "Status", FieldID: "PVTSSF_status", FieldKind: github.ProjectFieldKindSingleSelect,
				SingleSelectOptionID: "47fc9ee4"},
		},
		"text": {
			input: github.SetProjectItemFieldInput{FieldName: "Notes", Text: &text}, wantValue: map[string]any{"text": text},
			want: github.UpdatedProjectItemField{FieldName: "Notes", FieldID: "PVTF_notes", FieldKind: github.ProjectFieldKindText},
		},
		"number": {
			input: github.SetProjectItemFieldInput{FieldName: "Estimate", Number: &number}, wantValue: map[string]any{"number": number},
			want: github.UpdatedProjectItemField{FieldName: "Estimate", FieldID: "PVTF_estimate", FieldKind: github.ProjectFieldKindNumber},
		},
		"date": {
			input: github.SetProjectItemFieldInput{FieldName: "Target date", Date: "2026-04-30"}, wantValue: map[string]any{"date": "2026-04-30"},
			want: github.UpdatedProjectItemField{FieldName: "Target date", FieldID: "PVTF_target", FieldKind: github.ProjectFieldKindDate},
		},
		"clear iteration": {
			input: github.SetProjectItemFieldInput{FieldName: "Iteration", Clear: true}, wantDocument: "clearProjectV2ItemFieldValue",
			want: github.UpdatedProjectItemField{FieldName: "Iteration", FieldID: "PVTIF_iteration", FieldKind: github.ProjectFieldKindIteration, Cleared: true},
		},
	} {
		t.Run(name, func(t *testing.T) {
			mutationResult := "updateProjectV2ItemFieldValue"
			if testCase.input.Clear {
				mutationResult = "clearProjectV2ItemFieldValue"
			}
			provider := newProjectProvider(t, projectFieldsAnswer(testProjectID),
				graphQLData(map[string]any{mutationResult: map[string]any{"projectV2Item": map[string]any{"id": testItemID}}}))
			client := newIssueClient(t, provider.server.URL, github.ProjectsAuthMethodID)
			input := testCase.input
			input.Owner, input.ProjectNumber, input.ItemID = "octo-org", 7, " "+testItemID+" "
			result, err := sdkgo.RunMutation(testsupport.NewDexContext("projects-flow", "set-field"), client.SetProjectItemField(), githubConnection, input)
			require.NoError(t, err)
			require.Equal(t, github.SetProjectItemFieldBranchUpdated, result.Branch, result.Failure)
			want := testCase.want
			want.ItemID, want.ProjectID = testItemID, testProjectID
			require.Equal(t, want, result.Value)
			requests := provider.recordedRequests()
			require.Len(t, requests, 2)
			require.Equal(t, map[string]any{"owner": "octo-org", "number": float64(7), "itemId": testItemID}, requests[0].variables)
			if testCase.wantDocument != "" {
				require.Contains(t, requests[1].query, testCase.wantDocument)
				require.NotContains(t, requests[1].variables, "value")
			} else {
				require.Contains(t, requests[1].query, "updateProjectV2ItemFieldValue")
				require.Equal(t, testCase.wantValue, requests[1].variables["value"])
			}
			require.Equal(t, want.FieldID, requests[1].variables["fieldId"])
		})
	}
}

func TestSetProjectItemFieldSelectsAClearOutcomeForAnUnknownFieldOptionOrKind(t *testing.T) {
	text := "three"
	for name, testCase := range map[string]struct {
		input  github.SetProjectItemFieldInput
		branch sdkgo.BranchID
	}{
		"unknown field":            {github.SetProjectItemFieldInput{FieldName: "Stage", Text: &text}, github.SetProjectItemFieldBranchFieldNotFound},
		"field name case":          {github.SetProjectItemFieldInput{FieldName: "status", SingleSelectOptionName: "Done"}, github.SetProjectItemFieldBranchFieldNotFound},
		"unknown option":           {github.SetProjectItemFieldInput{FieldName: "Status", SingleSelectOptionName: "Blocked"}, github.SetProjectItemFieldBranchOptionNotFound},
		"text for a number":        {github.SetProjectItemFieldInput{FieldName: "Estimate", Text: &text}, github.SetProjectItemFieldBranchFieldTypeMismatch},
		"option for a date":        {github.SetProjectItemFieldInput{FieldName: "Target date", SingleSelectOptionName: "Done"}, github.SetProjectItemFieldBranchFieldTypeMismatch},
		"value for an iteration":   {github.SetProjectItemFieldInput{FieldName: "Iteration", Date: "2026-03-02"}, github.SetProjectItemFieldBranchFieldTypeMismatch},
		"text for the Title field": {github.SetProjectItemFieldInput{FieldName: "Title", Text: &text}, github.SetProjectItemFieldBranchFieldTypeMismatch},
		"clear the Labels field":   {github.SetProjectItemFieldInput{FieldName: "Labels", Clear: true}, github.SetProjectItemFieldBranchFieldTypeMismatch},
	} {
		t.Run(name, func(t *testing.T) {
			provider := newProjectProvider(t, projectFieldsAnswer(testProjectID))
			client := newIssueClient(t, provider.server.URL, github.ProjectsAuthMethodID)
			input := testCase.input
			input.Owner, input.ProjectNumber, input.ItemID = "octocat", 1, testItemID
			result, err := sdkgo.RunMutation(testsupport.NewDexContext("projects-flow", "set-field-refused"), client.SetProjectItemField(), githubConnection, input)
			require.NoError(t, err)
			require.Equal(t, testCase.branch, result.Branch)
			require.Equal(t, github.UpdatedProjectItemField{ItemID: testItemID, FieldName: strings.TrimSpace(input.FieldName)}, result.Value)
			require.Len(t, provider.recordedRequests(), 1, "nothing is written")
		})
	}
}

func TestSetProjectItemFieldSelectsNotFoundForAnItemOfAnotherProject(t *testing.T) {
	answer := projectFieldsAnswer(testProjectID)
	answer.body.(map[string]any)["data"].(map[string]any)["node"] = map[string]any{"id": testItemID, "project": map[string]any{"id": "PVT_other"}}
	provider := newProjectProvider(t, answer)
	client := newIssueClient(t, provider.server.URL, github.ProjectsAuthMethodID)
	result, err := sdkgo.RunMutation(testsupport.NewDexContext("projects-flow", "set-field-other"), client.SetProjectItemField(), githubConnection, github.SetProjectItemFieldInput{
		Owner: "octocat", ProjectNumber: 1, ItemID: testItemID, FieldName: "Status", Clear: true,
	})
	require.NoError(t, err)
	require.Equal(t, github.SetProjectItemFieldBranchNotFound, result.Branch)
	require.Len(t, provider.recordedRequests(), 1)
}

func TestSetProjectItemFieldRejectsInvalidValuesBeforeCallingGitHub(t *testing.T) {
	text, notANumber := "x", math.NaN()
	for name, input := range map[string]github.SetProjectItemFieldInput{
		"no value":       {FieldName: "Status"},
		"two values":     {FieldName: "Status", Text: &text, Clear: true},
		"date":           {FieldName: "Target date", Date: "2026-02-30"},
		"date format":    {FieldName: "Target date", Date: "2026-2-3"},
		"number":         {FieldName: "Estimate", Number: &notANumber},
		"blank option":   {FieldName: "Status", SingleSelectOptionName: "  "},
		"blank field":    {FieldName: " ", Clear: true},
		"item ID":        {FieldName: "Status", Clear: true, ItemID: "not an id"},
		"project number": {FieldName: "Status", Clear: true, ProjectNumber: -1},
	} {
		t.Run(name, func(t *testing.T) {
			provider := newProjectProvider(t)
			client := newIssueClient(t, provider.server.URL, github.ProjectsAuthMethodID)
			input.Owner = "octocat"
			if input.ProjectNumber == 0 {
				input.ProjectNumber = 1
			}
			if input.ItemID == "" {
				input.ItemID = testItemID
			}
			result, err := sdkgo.RunMutation(testsupport.NewDexContext("projects-flow", "set-field-invalid"), client.SetProjectItemField(), githubConnection, input)
			require.NoError(t, err)
			require.Equal(t, github.SetProjectItemFieldBranchDefect, result.Branch)
			require.Empty(t, provider.recordedRequests())
		})
	}
}

func TestListProjectItemsReadsContentAndFieldValuesByName(t *testing.T) {
	provider := newProjectProvider(t, projectItemsAnswer("Y3Vyc29yOjI=", true))
	client := newIssueClient(t, provider.server.URL, github.ProjectsAuthMethodID)

	result, err := sdkgo.RunQuery(testsupport.NewDexContext("projects-flow", "list"), client.ListProjectItems(), githubConnection, github.ListProjectItemsInput{
		Owner: "octo-org", ProjectNumber: 7, PageSize: 2, Cursor: "Y3Vyc29yOjA=",
	})
	require.NoError(t, err)
	require.Equal(t, github.ListProjectItemsBranchListed, result.Branch, result.Failure)
	estimate := 3.0
	require.Equal(t, github.ProjectItemPage{ProjectID: testProjectID, NextCursor: "Y3Vyc29yOjI=", Items: []github.ProjectItem{
		{
			ItemID: testItemID, ContentType: github.ProjectItemContentTypeIssue, UpdatedAt: time.Date(2026, 3, 6, 11, 30, 0, 0, time.UTC),
			ContentNodeID: testIssueID, Number: 42, URL: "https://github.com/octocat/hello-world/issues/42", Title: "Crash when saving an empty draft",
			State: "open", Repository: "octocat/hello-world", FieldValues: []github.ProjectItemFieldValue{
				{FieldID: "PVTF_title", FieldName: "Title", Kind: github.ProjectFieldKindText, Text: "Crash when saving an empty draft"},
				{FieldID: "PVTSSF_status", FieldName: "Status", Kind: github.ProjectFieldKindSingleSelect, SingleSelectOptionName: "In progress", SingleSelectOptionID: "47fc9ee4"},
				{FieldID: "PVTF_estimate", FieldName: "Estimate", Kind: github.ProjectFieldKindNumber, Number: &estimate},
				{FieldID: "PVTF_target", FieldName: "Target date", Kind: github.ProjectFieldKindDate, Date: "2026-04-30"},
				{FieldID: "PVTIF_iteration", FieldName: "Iteration", Kind: github.ProjectFieldKindIteration, IterationTitle: "Iteration 3", IterationID: "5c1a2b3d", IterationStartDate: "2026-03-02"},
			},
		},
		{
			ItemID: "PVTI_draft", ContentType: github.ProjectItemContentTypeDraftIssue, IsArchived: true, UpdatedAt: time.Date(2026, 3, 4, 16, 0, 0, 0, time.UTC),
			ContentNodeID: "DI_draft", Title: "Plan the export format", FieldValues: []github.ProjectItemFieldValue{}, FieldValuesTruncated: true,
		},
	}}, result.Value)
	requests := provider.recordedRequests()
	require.Equal(t, map[string]any{"owner": "octo-org", "number": float64(7), "first": float64(2), "after": "Y3Vyc29yOjA="}, requests[0].variables)
}

func TestListProjectItemsSelectsBranchesForTheProjectAndThePage(t *testing.T) {
	for name, testCase := range map[string]struct {
		answer projectAnswer
		input  github.ListProjectItemsInput
		branch sdkgo.BranchID
	}{
		"last page":             {answer: projectItemsAnswer("ignored", false), branch: github.ListProjectItemsBranchListed},
		"missing project":       {answer: graphQLDataWithErrors(map[string]any{"repositoryOwner": map[string]any{"projectV2": nil}}, "NOT_FOUND"), branch: github.ListProjectItemsBranchNotFound},
		"missing owner":         {answer: graphQLData(map[string]any{"repositoryOwner": nil}), branch: github.ListProjectItemsBranchNotFound},
		"stuck cursor":          {answer: projectItemsAnswer("Y3Vyc29yOjA=", true), input: github.ListProjectItemsInput{Cursor: "Y3Vyc29yOjA="}, branch: github.ListProjectItemsBranchInvalidResponse},
		"too many items":        {answer: projectItemsAnswer("", false), input: github.ListProjectItemsInput{PageSize: 1}, branch: github.ListProjectItemsBranchInvalidResponse},
		"unparseable":           {answer: projectAnswer{status: http.StatusOK, rawBody: "[]"}, branch: github.ListProjectItemsBranchInvalidResponse},
		"expired cursor":        {answer: graphQLDataWithErrors(nil, ""), branch: ""},
		"argument error":        {answer: projectAnswer{status: http.StatusOK, body: map[string]any{"errors": []any{map[string]any{"extensions": map[string]any{"code": "argumentLiteralsIncompatible"}}}}}, branch: github.ListProjectItemsBranchProviderRejected},
		"401":                   {answer: projectAnswer{status: http.StatusUnauthorized}, branch: github.ListProjectItemsBranchAuthorizationRevoked},
		"grant without project": {answer: projectAnswer{status: http.StatusOK, scopes: "repo", body: map[string]any{"data": map[string]any{}}}, branch: github.ListProjectItemsBranchInsufficientScope},
	} {
		t.Run(name, func(t *testing.T) {
			provider := newProjectProvider(t, testCase.answer)
			client := newIssueClient(t, provider.server.URL, github.ProjectsAuthMethodID)
			input := testCase.input
			input.Owner, input.ProjectNumber = "octocat", 1
			result, err := sdkgo.RunQuery(testsupport.NewDexContext("projects-flow", "list-branch"), client.ListProjectItems(), githubConnection, input)
			if testCase.branch == "" {
				var retry *sdkgo.RetryError
				require.ErrorAs(t, err, &retry, "an untyped GraphQL error is an unknown outcome")
				return
			}
			require.NoError(t, err)
			require.Equal(t, testCase.branch, result.Branch, result.Failure)
		})
	}
	provider := newProjectProvider(t)
	client := newIssueClient(t, provider.server.URL, github.RepositoryAuthMethodID)
	result, err := sdkgo.RunQuery(testsupport.NewDexContext("projects-flow", "list-method"), client.ListProjectItems(), githubConnection, github.ListProjectItemsInput{Owner: "octocat", ProjectNumber: 1})
	require.NoError(t, err)
	require.Equal(t, github.ListProjectItemsBranchInsufficientScope, result.Branch)
	require.Empty(t, provider.recordedRequests())
}

func TestIssueOperationsRunOnAProjectsConnection(t *testing.T) {
	provider := newIssueLabelsProvider(t)
	client := newIssueClient(t, provider.server.URL, github.ProjectsAuthMethodID)
	result, err := sdkgo.RunMutation(testsupport.NewDexContext("issues-flow", "relabel-projects"), client.ReplaceIssueLabels(), githubConnection, github.ReplaceIssueLabelsInput{
		Owner: "octocat", Repository: "hello-world", IssueNumber: 7, Labels: []string{"bug"},
	})
	require.NoError(t, err)
	require.Equal(t, github.ReplaceIssueLabelsBranchReplaced, result.Branch, result.Failure)
}

// projectAnswer is one scripted GraphQL answer. scopes defaults to the projects method's grant.
type projectAnswer struct {
	status  int
	scopes  string
	headers map[string]string
	body    any
	rawBody string
}

type recordedGraphQLRequest struct {
	path          string
	authorization string
	query         string
	variables     map[string]any
}

// projectProvider answers each GraphQL request with the next scripted answer and records the request.
type projectProvider struct {
	server   *httptest.Server
	mutex    sync.Mutex
	answers  []projectAnswer
	requests []recordedGraphQLRequest
}

func newProjectProvider(t *testing.T, answers ...projectAnswer) *projectProvider {
	t.Helper()
	provider := &projectProvider{answers: answers}
	provider.server = httptest.NewServer(http.HandlerFunc(func(response http.ResponseWriter, request *http.Request) {
		payload, err := io.ReadAll(request.Body)
		require.NoError(t, err)
		var body struct {
			Query     string         `json:"query"`
			Variables map[string]any `json:"variables"`
		}
		require.NoError(t, json.Unmarshal(payload, &body))
		require.Equal(t, http.MethodPost, request.Method)
		provider.mutex.Lock()
		provider.requests = append(provider.requests, recordedGraphQLRequest{
			path: request.URL.Path, authorization: request.Header.Get("Authorization"), query: body.Query, variables: body.Variables,
		})
		require.NotEmpty(t, provider.answers, "unexpected GraphQL request")
		answer := provider.answers[0]
		provider.answers = provider.answers[1:]
		provider.mutex.Unlock()
		scopes := answer.scopes
		if scopes == "" {
			scopes = projectsScopes
		}
		response.Header().Set("X-OAuth-Scopes", scopes)
		for name, value := range answer.headers {
			response.Header().Set(name, value)
		}
		response.Header().Set("Content-Type", "application/json")
		response.WriteHeader(answer.status)
		if answer.rawBody != "" {
			_, _ = io.WriteString(response, answer.rawBody)
			return
		}
		if answer.body != nil {
			require.NoError(t, json.NewEncoder(response).Encode(answer.body))
		}
	}))
	t.Cleanup(provider.server.Close)
	return provider
}

func (provider *projectProvider) recordedRequests() []recordedGraphQLRequest {
	provider.mutex.Lock()
	defer provider.mutex.Unlock()
	return append([]recordedGraphQLRequest(nil), provider.requests...)
}

func newProjectClient(t *testing.T, baseURL string) *github.Client {
	t.Helper()
	client, err := github.New(github.Config{BaseURL: baseURL}, sdkgo.StaticCredentialProvider[github.Credentials]{githubConnection: {
		AuthMethodID: github.ProjectsAuthMethodID, AccessToken: sdkgo.NewSecretString("repository-token"),
	}})
	require.NoError(t, err)
	return client
}

func graphQLData(data map[string]any) projectAnswer {
	return projectAnswer{status: http.StatusOK, body: map[string]any{"data": data}}
}

func graphQLDataWithErrors(data map[string]any, errorType string) projectAnswer {
	graphQLError := map[string]any{"message": "provider detail " + providerBodySentinel}
	if errorType != "" {
		graphQLError["type"] = errorType
	}
	body := map[string]any{"errors": []any{graphQLError}}
	if data != nil {
		body["data"] = data
	}
	return projectAnswer{status: http.StatusOK, body: body}
}

func projectFieldsAnswer(projectID string) projectAnswer {
	return graphQLData(map[string]any{
		"repositoryOwner": map[string]any{"projectV2": map[string]any{"id": projectID, "fields": map[string]any{"nodes": []any{
			map[string]any{"id": "PVTF_title", "name": "Title", "dataType": "TITLE"},
			map[string]any{"id": "PVTF_labels", "name": "Labels", "dataType": "LABELS"},
			map[string]any{"id": "PVTSSF_status", "name": "Status", "dataType": "SINGLE_SELECT", "options": []any{
				map[string]any{"id": "f75ad846", "name": "Todo"}, map[string]any{"id": "47fc9ee4", "name": "In progress"}, map[string]any{"id": "98236657", "name": "Done"},
			}},
			map[string]any{"id": "PVTF_notes", "name": "Notes", "dataType": "TEXT"},
			map[string]any{"id": "PVTF_estimate", "name": "Estimate", "dataType": "NUMBER"},
			map[string]any{"id": "PVTF_target", "name": "Target date", "dataType": "DATE"},
			map[string]any{"id": "PVTIF_iteration", "name": "Iteration", "dataType": "ITERATION"},
		}}}},
		"node": map[string]any{"id": testItemID, "project": map[string]any{"id": projectID}},
	})
}

func projectItemsAnswer(endCursor string, hasNextPage bool) projectAnswer {
	field := func(id string, name string) map[string]any { return map[string]any{"id": id, "name": name} }
	return graphQLData(map[string]any{"repositoryOwner": map[string]any{"projectV2": map[string]any{"id": testProjectID, "items": map[string]any{
		"pageInfo": map[string]any{"hasNextPage": hasNextPage, "endCursor": endCursor},
		"nodes": []any{
			map[string]any{
				"id": testItemID, "type": "ISSUE", "isArchived": false, "updatedAt": "2026-03-06T11:30:00Z",
				"content": map[string]any{"__typename": "Issue", "id": testIssueID, "number": 42, "url": "https://github.com/octocat/hello-world/issues/42",
					"title": "Crash when saving an empty draft", "state": "OPEN", "repository": map[string]any{"nameWithOwner": "octocat/hello-world"}},
				"fieldValues": map[string]any{"pageInfo": map[string]any{"hasNextPage": false}, "nodes": []any{
					map[string]any{"__typename": "ProjectV2ItemFieldRepositoryValue"},
					map[string]any{"__typename": "ProjectV2ItemFieldTextValue", "text": "Crash when saving an empty draft", "field": field("PVTF_title", "Title")},
					map[string]any{"__typename": "ProjectV2ItemFieldSingleSelectValue", "name": "In progress", "optionId": "47fc9ee4", "field": field("PVTSSF_status", "Status")},
					map[string]any{"__typename": "ProjectV2ItemFieldNumberValue", "number": 3.0, "field": field("PVTF_estimate", "Estimate")},
					map[string]any{"__typename": "ProjectV2ItemFieldDateValue", "date": "2026-04-30", "field": field("PVTF_target", "Target date")},
					map[string]any{"__typename": "ProjectV2ItemFieldIterationValue", "title": "Iteration 3", "iterationId": "5c1a2b3d", "startDate": "2026-03-02", "field": field("PVTIF_iteration", "Iteration")},
				}},
			},
			map[string]any{
				"id": "PVTI_draft", "type": "DRAFT_ISSUE", "isArchived": true, "updatedAt": "2026-03-04T16:00:00Z",
				"content":     map[string]any{"__typename": "DraftIssue", "id": "DI_draft", "title": "Plan the export format"},
				"fieldValues": map[string]any{"pageInfo": map[string]any{"hasNextPage": true}, "nodes": []any{}},
			},
		},
	}}}})
}
