// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package github

import (
	"context"
	"encoding/json"
	"net/http"
	"strings"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/connectors/github/go/internal/testsupport"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"github.com/superdurable/dex-connectors-library/sdkgo/singledispatchtest"
)

const conformanceEndpointPath = ""
const conformanceFixturePathPrefix = ""

type conformanceRejectedCredentialSource struct{ authMethodID string }

func (source *conformanceRejectedCredentialSource) Resolve(sdkgo.Call) (Credentials, error) {
	return Credentials{AuthMethodID: source.authMethodID, AccessToken: sdkgo.NewSecretString("rejected-token")}, nil
}

func (source *conformanceRejectedCredentialSource) ResolveWithRefresh(_ context.Context, call sdkgo.Call, _ sdkgo.CredentialRefreshDriver[Credentials]) (Credentials, error) {
	return source.Resolve(call)
}

func (source *conformanceRejectedCredentialSource) ResolveAfterRejection(context.Context, sdkgo.Call, sdkgo.CredentialRefreshDriver[Credentials]) (Credentials, error) {
	return Credentials{AuthMethodID: source.authMethodID, AccessToken: sdkgo.NewSecretString("replacement-token")}, nil
}

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	connection := sdkgo.ConnectionRef{Provider: "github", Name: "github"}
	isIssueWrite := scenario.Operation == "createIssue" || scenario.Operation == "setIssueState" ||
		scenario.Operation == "replaceIssueLabels" || scenario.Operation == "createIssueComment"
	isProjectOperation := scenario.Operation == "addProjectItem" || scenario.Operation == "setProjectItemField" ||
		scenario.Operation == "listProjectItems"
	authMethodID := PublicAuthMethodID
	switch {
	case strings.HasSuffix(scenario.Name, "-public-method"):
	case strings.HasSuffix(scenario.Name, "-repository-method"):
		authMethodID = RepositoryAuthMethodID
	case strings.HasSuffix(scenario.Name, "-projects-method"), isProjectOperation:
		authMethodID = ProjectsAuthMethodID
	case isIssueWrite:
		authMethodID = RepositoryAuthMethodID
	}
	credentials := sdkgo.StaticCredentialProvider[Credentials]{
		connection: {AuthMethodID: authMethodID, AccessToken: sdkgo.NewSecretString("manifest-access-token")},
	}
	if scenario.Operation == "getAuthenticatedProfile" && strings.HasSuffix(scenario.Name, "-defect") {
		credentials[connection] = Credentials{}
	}
	var credentialSource CredentialSource = credentials
	if strings.HasSuffix(scenario.Name, "-refresh-after-rejection") {
		credentialSource = &conformanceRejectedCredentialSource{authMethodID: authMethodID}
	}
	config := Config{BaseURL: endpoint}
	if strings.Contains(scenario.Name, "-oversized") {
		config.MaxResponseBytes = 100
	}
	client, err := New(config, credentialSource, WithHTTPClient(transport), WithClock(func() time.Time { return time.Date(2026, 1, 2, 3, 4, 5, 0, time.UTC) }))
	require.NoError(t, err)
	context := testsupport.NewDexContext("conformance", "github-step")
	// The createIssue and createIssueComment fences read and write heartbeats across the scenario's attempts.
	fenceContext := singledispatchtest.NewContext("conformance", "github-step")
	priorAttempt := conformancePriorAttempt(t, scenario.PriorHeartbeat, func(marker []byte) {
		require.NoError(t, fenceContext.SetPersistedCheckpoint(json.RawMessage(marker)))
	})
	for range priorAttempt {
		fenceContext.AdvanceAttempt()
	}
	currentAttempt := priorAttempt + 1
	return &conformanceMappedInvoker{t: t, scenario: scenario, before: func(attempt int) {
		for currentAttempt < priorAttempt+int32(attempt) {
			fenceContext.AdvanceAttempt()
			currentAttempt++
		}
	}, actions: map[string]conformanceOperationInvocation{
		"getAuthenticatedProfile": newConformanceQueryInvocation(t, scenario.Input, context, client.GetAuthenticatedProfile(), connection),
		"listPublicRepositories":  newConformanceQueryInvocation(t, scenario.Input, context, client.ListPublicRepositories(), connection),
		"listMergedPullRequests":  newConformanceQueryInvocation(t, scenario.Input, context, client.ListMergedPullRequests(), connection),
		"listPullRequestFiles":    newConformanceQueryInvocation(t, scenario.Input, context, client.ListPullRequestFiles(), connection),
		"listReleases":            newConformanceQueryInvocation(t, scenario.Input, context, client.ListReleases(), connection),
		"listCommits":             newConformanceQueryInvocation(t, scenario.Input, context, client.ListCommits(), connection),
		"listIssues":              newConformanceQueryInvocation(t, scenario.Input, context, client.ListIssues(), connection),
		"createIssue":             newConformanceMutationInvocation(t, scenario.Input, fenceContext, client.CreateIssue(), connection, scenario.CallID),
		"setIssueState":           newConformanceMutationInvocation(t, scenario.Input, context, client.SetIssueState(), connection, scenario.CallID),
		"replaceIssueLabels":      newConformanceMutationInvocation(t, scenario.Input, context, client.ReplaceIssueLabels(), connection, scenario.CallID),
		"createIssueComment":      newConformanceMutationInvocation(t, scenario.Input, fenceContext, client.CreateIssueComment(), connection, scenario.CallID),
		"addProjectItem":          newConformanceMutationInvocation(t, scenario.Input, context, client.AddProjectItem(), connection, scenario.CallID),
		"setProjectItemField":     newConformanceMutationInvocation(t, scenario.Input, context, client.SetProjectItemField(), connection, scenario.CallID),
		"listProjectItems":        newConformanceQueryInvocation(t, scenario.Input, context, client.ListProjectItems(), connection),
	}}
}
