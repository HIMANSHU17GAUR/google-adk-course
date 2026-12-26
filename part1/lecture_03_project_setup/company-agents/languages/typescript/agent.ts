import {FunctionTool, LlmAgent} from '@google/adk';
import {z} from 'zod';

const SERVICES: Record<string, object> = {
  payments: {state: 'degraded', errorRatePercent: 7.4},
  orders: {state: 'healthy', errorRatePercent: 0.1},
};

const getServiceHealth = new FunctionTool({
  name: 'get_service_health',
  description: 'Returns the current health of one service of the online shop.',
  parameters: z.object({
    service: z.string().describe("The name of the service, for example 'payments'."),
  }),
  execute: ({service}) => SERVICES[service] ?? {status: 'error', known: Object.keys(SERVICES)},
});

export const rootAgent = new LlmAgent({
  name: 'ops_agent',
  model: 'gemini-3.8-flash',
  description: 'Helps the engineer on call to check the services of the shop.',
  instruction: 'Always call get_service_health first. Answer in one short sentence.',
  tools: [getServiceHealth],
});
