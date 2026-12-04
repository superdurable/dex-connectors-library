// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package tmdb

import (
	"net/http"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = "/3"
const conformanceFixturePathPrefix = ""

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	config := Config{BaseURL: endpoint}
	if scenario.Name == "getMovie-oversized" {
		config.MaxResponseBytes = 16
	}
	token := "test-secret-token"
	if scenario.Name == "searchTV-missing-key" {
		token = ""
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{
		testConnection: {APIKey: sdkgo.NewSecretString(token)},
	}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"searchMovies": newConformanceQueryInvocation(t, scenario.Input, providerTestContext{}, client.SearchMovies(), testConnection),
		"getMovie":     newConformanceQueryInvocation(t, scenario.Input, providerTestContext{}, client.GetMovie(), testConnection),
		"searchTV":     newConformanceQueryInvocation(t, scenario.Input, providerTestContext{}, client.SearchTV(), testConnection),
		"getTV":        newConformanceQueryInvocation(t, scenario.Input, providerTestContext{}, client.GetTV(), testConnection),
		"searchPeople": newConformanceQueryInvocation(t, scenario.Input, providerTestContext{}, client.SearchPeople(), testConnection),
		"getPerson":    newConformanceQueryInvocation(t, scenario.Input, providerTestContext{}, client.GetPerson(), testConnection),
	}}
}
