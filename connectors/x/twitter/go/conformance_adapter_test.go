// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package x

import (
	"net/http"
	"strings"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = "/2"
const conformanceFixturePathPrefix = "/2"

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	reference := sdkgo.ConnectionRef{Provider: "x-twitter", Name: "x"}
	config := Config{BaseURL: endpoint}
	token := "sample-x-access-token"
	if strings.HasSuffix(scenario.Name, "-oversized") {
		config.MaxResponseBytes = 4
	}
	if strings.HasSuffix(scenario.Name, "-bad-token") {
		token = "invalid token"
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{
		reference: {AccessToken: sdkgo.NewSecretString(token)},
	}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"getPost":           newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetPost(), reference),
		"searchRecentPosts": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.SearchRecentPosts(), reference),
		"getUser":           newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetUser(), reference),
	}}
}
