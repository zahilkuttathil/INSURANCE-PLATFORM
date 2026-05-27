# MCP Guardrails

All LLM-calling tools (`analyze`, `explain`, `qa`, `chat`) route prompts through guardrails before provider invocation.

- Content safety blocks hate, self-harm, violence, and sexual content at configured category thresholds.
- PII detector redacts SSN, MRN, NPI, credit cards, email, and phone numbers before LLM calls.
- Prompt-injection detector blocks classic override attempts such as `ignore previous`, `system:`, jailbreak, and secret-exfiltration prompts.
- Output validator strips control characters and checks citations against retrieved/rule sources.

False positives should fail closed for agent calls and route users to human review.
