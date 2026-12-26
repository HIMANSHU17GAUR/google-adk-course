package com.example.agent;

import com.google.adk.agents.BaseAgent;
import com.google.adk.agents.LlmAgent;
import com.google.adk.tools.Annotations.Schema;
import com.google.adk.tools.FunctionTool;
import java.util.Map;

public class OpsAgent {

  public static BaseAgent ROOT_AGENT =
      LlmAgent.builder()
          .name("ops_agent")
          .model("gemini-3.8-flash")
          .description("Helps the engineer on call to check the services of the shop.")
          .instruction("Always call getServiceHealth first. Answer in one short sentence.")
          .tools(FunctionTool.create(OpsAgent.class, "getServiceHealth"))
          .build();

  @Schema(description = "Returns the current health of one service of the online shop.")
  public static Map<String, Object> getServiceHealth(
      @Schema(name = "service", description = "The name of the service") String service) {
    if (service.equals("payments")) {
      return Map.of("state", "degraded", "errorRatePercent", 7.4);
    }
    return Map.of("state", "healthy", "errorRatePercent", 0.1);
  }
}
