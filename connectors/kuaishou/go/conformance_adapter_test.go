// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package kuaishou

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
	credentials := Credentials{AppID: "app123", AccessToken: sdkgo.NewSecretString("token456")}
	config := Config{BaseURL: endpoint}
	if strings.Contains(scenario.Name, "-oversize") {
		config.MaxResponseBytes = 16
	}
	switch scenario.Name {
	case "listUserVideos-missing-credentials":
		credentials.AccessToken = sdkgo.NewSecretString("")
	case "listUserVideos-invalid-app-id":
		credentials.AppID = "invalid app"
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{testConnection: credentials}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"listUserVideos": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListUserVideos(), testConnection),
	}}
}
