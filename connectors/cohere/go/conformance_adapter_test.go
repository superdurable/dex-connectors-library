// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package cohere

import (
	"net/http"
	"strings"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = ""
const conformanceFixturePathPrefix = ""

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	reference := sdkgo.ConnectionRef{Provider: "cohere", Name: "cohere"}
	config := Config{BaseURL: endpoint}
	if strings.HasSuffix(scenario.Name, "-smallLimit") {
		config.MaxResponseBytes = 16
	}
	apiKey := testAPIKey
	if strings.HasSuffix(scenario.Name, "-invalidKey") {
		apiKey = "invalid\nkey"
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{
		reference: {APIKey: sdkgo.NewSecretString(apiKey)},
	}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"embed":  newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.Embed(), reference),
		"rerank": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.Rerank(), reference),
		"chat":   newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.Chat(), reference),
	}}
}
