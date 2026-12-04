// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package lucid

import (
	"net/http"
	"strings"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = "/v1"
const conformanceFixturePathPrefix = "/v1"

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	reference := sdkgo.ConnectionRef{Provider: "lucid", Name: "lucid"}
	config := Config{BaseURL: endpoint}
	if strings.HasSuffix(scenario.Name, "-smallLimit") {
		config.MaxResponseBytes = 16
	}
	key := "sample-lucid-key"
	if strings.HasSuffix(scenario.Name, "-missingCredential") {
		key = ""
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{
		reference: {APIKey: sdkgo.NewSecretString(key)},
	}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"listDocuments":   newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListDocuments(), reference),
		"getDocument":     newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetDocument(), reference),
		"searchDocuments": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.SearchDocuments(), reference),
	}}
}
