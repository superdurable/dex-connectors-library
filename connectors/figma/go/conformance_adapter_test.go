// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package figma

import (
	"net/http"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = "/v1"
const conformanceFixturePathPrefix = ""

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	connection := sdkgo.ConnectionRef{Provider: "figma", Name: "figma"}
	config := Config{BaseURL: endpoint}
	if scenario.Name == "getFileComments-oversized" {
		config.MaxResponseBytes = 16
	}
	token := testAPIKey
	if scenario.Name == "getFile-missing-token" {
		token = ""
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{
		connection: {APIKey: sdkgo.NewSecretString(token)},
	}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"getFile":         newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetFile(), connection),
		"getFileComments": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetFileComments(), connection),
		"getFileNodes":    newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetFileNodes(), connection),
	}}
}
