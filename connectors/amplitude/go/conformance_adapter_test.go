// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package amplitude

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
	reference := sdkgo.ConnectionRef{Provider: "amplitude", Name: "amplitude"}
	client, err := New(Config{BaseURL: endpoint}, sdkgo.StaticCredentialProvider[Credentials]{
		reference: {APIKey: sdkgo.NewSecretString("sample-amplitude-api-key"), SecretKey: sdkgo.NewSecretString("sample-amplitude-secret-key")},
	}, WithHTTPClient(transport))
	require.NoError(t, err)
	context := &amplitudeConformanceContext{attempt: 1}
	return &conformanceMappedInvoker{t: t, scenario: scenario, before: func(attempt int) {
		context.attempt = int32(attempt)
	}, actions: map[string]conformanceOperationInvocation{
		"searchUsers":         newConformanceQueryInvocation(t, scenario.Input, context, client.SearchUsers(), reference),
		"trackEvent":          newConformanceMutationInvocation(t, scenario.Input, context, client.TrackEvent(), reference, scenario.CallID),
		"identifyUser":        newConformanceMutationInvocation(t, scenario.Input, context, client.IdentifyUser(), reference, scenario.CallID),
		"getUserActivity":     newConformanceQueryInvocation(t, scenario.Input, context, client.GetUserActivity(), reference),
		"unsetUserProperty":   newConformanceMutationInvocation(t, scenario.Input, context, client.UnsetUserProperty(), reference, scenario.CallID),
		"queryChart":          newConformanceQueryInvocation(t, scenario.Input, context, client.QueryChart(), reference),
		"getActiveUserCounts": newConformanceQueryInvocation(t, scenario.Input, context, client.GetActiveUserCounts(), reference),
	}}
}

type amplitudeConformanceContext struct {
	queryContext
	attempt int32
}

func (context *amplitudeConformanceContext) Attempt() int32 { return context.attempt }
