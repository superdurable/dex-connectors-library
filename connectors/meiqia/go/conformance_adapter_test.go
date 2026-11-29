// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package meiqia

import (
	"net/http"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = ""
const conformanceFixturePathPrefix = ""

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	config := Config{}
	if scenario.Name == "getConversation-oversized" {
		config.MaxResponseBytes = 16
	}
	token := "private-token"
	if scenario.Name == "getConversation-missing-token" {
		token = ""
	}
	if scenario.Name == "getConversation-bad-token" {
		token = "invalid token"
	}
	credentials := Credentials{AccessToken: sdkgo.NewSecretString(token)}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{testConnection: credentials}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"getConversation": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetConversation(), testConnection),
	}}
}
