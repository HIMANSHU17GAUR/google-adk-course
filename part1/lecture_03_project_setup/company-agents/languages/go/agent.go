package main

import (
	"context"
	"log"
	"os"

	"google.golang.org/adk/v2/agent"
	"google.golang.org/adk/v2/agent/llmagent"
	"google.golang.org/adk/v2/cmd/launcher"
	"google.golang.org/adk/v2/cmd/launcher/full"
	"google.golang.org/adk/v2/model/gemini"
	"google.golang.org/adk/v2/tool"
	"google.golang.org/adk/v2/tool/functiontool"
	"google.golang.org/genai"
)

type healthInput struct {
	Service string `json:"service"`
}

type healthOutput struct {
	State     string  `json:"state"`
	ErrorRate float64 `json:"error_rate_percent"`
}

func getServiceHealth(_ agent.Context, in healthInput) (healthOutput, error) {
	if in.Service == "payments" {
		return healthOutput{State: "degraded", ErrorRate: 7.4}, nil
	}
	return healthOutput{State: "healthy", ErrorRate: 0.1}, nil
}

func main() {
	ctx := context.Background()

	model, err := gemini.NewModel(ctx, "gemini-3.8-flash", &genai.ClientConfig{})
	if err != nil {
		log.Fatal(err)
	}

	health, err := functiontool.New(functiontool.Config{
		Name:        "get_service_health",
		Description: "Returns the current health of one service of the online shop.",
	}, getServiceHealth)
	if err != nil {
		log.Fatal(err)
	}

	opsAgent, err := llmagent.New(llmagent.Config{
		Name:        "ops_agent",
		Model:       model,
		Description: "Helps the engineer on call to check the services of the shop.",
		Instruction: "Always call get_service_health first. Answer in one short sentence.",
		Tools:       []tool.Tool{health},
	})
	if err != nil {
		log.Fatal(err)
	}

	config := &launcher.Config{AgentLoader: agent.NewSingleLoader(opsAgent)}
	l := full.NewLauncher()
	if err = l.Execute(ctx, config, os.Args[1:]); err != nil {
		log.Fatalf("%v\n\n%s", err, l.CommandLineSyntax())
	}
}
