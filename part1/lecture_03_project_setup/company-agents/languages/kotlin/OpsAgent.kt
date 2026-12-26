package com.example.agent

import com.google.adk.kt.agents.Instruction
import com.google.adk.kt.agents.LlmAgent
import com.google.adk.kt.annotations.Param
import com.google.adk.kt.annotations.Tool
import com.google.adk.kt.models.Gemini

class ShopService {
    /** Returns the current health of one service of the online shop. */
    @Tool
    fun getServiceHealth(
        @Param("The name of the service") service: String
    ): Map<String, Any> =
        if (service == "payments") mapOf("state" to "degraded", "errorRatePercent" to 7.4)
        else mapOf("state" to "healthy", "errorRatePercent" to 0.1)
}

object OpsAgent {
    @JvmField
    val rootAgent = LlmAgent(
        name = "ops_agent",
        model = Gemini(name = "gemini-3.8-flash", apiKey = System.getenv("GOOGLE_API_KEY")),
        description = "Helps the engineer on call to check the services of the shop.",
        instruction = Instruction("Always call getServiceHealth first. Answer in one short sentence."),
        tools = ShopService().generatedTools(),
    )
}
