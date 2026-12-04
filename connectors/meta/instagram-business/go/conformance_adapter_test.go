// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package instagrambusiness

import (
	"net/http"
	"strings"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = "/v25.0"
const conformanceFixturePathPrefix = "/v25.0"

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	reference := sdkgo.ConnectionRef{Provider: "instagram-business", Name: "instagram-business"}
	config := Config{BaseURL: endpoint}
	if strings.HasSuffix(scenario.Name, "-oversize") || strings.HasSuffix(scenario.Name, "-oversize-throttle") {
		config.MaxResponseBytes = 64
	}
	token := "test-instagram-token"
	if strings.HasSuffix(scenario.Name, "-missing-credential") {
		token = ""
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{reference: {UserAccessToken: sdkgo.NewSecretString(token)}}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"getAccount": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetAccount(), reference),
		"getMedia":   newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetMedia(), reference),
		"listMedia":  newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListMedia(), reference),
	}}
}
