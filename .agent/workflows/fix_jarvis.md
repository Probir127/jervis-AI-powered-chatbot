---
description: Critical JARVIS bug fixes
---

## Issues to Fix

1. **Chat Artifacts** - `[/ASS]` appearing in responses
2. **Verbose Chat** - Returning irrelevant content (healthy snacks for "how are you")
3. **Hallucinated Intents** - LLM inventing GET_IDENTITY, GET_INFO, GET_WEB_SEARCH
4. **list_contacts KeyError** - 'phone_number' error
5. **Misclassified Intents** - "what is hr" → GET_TIME instead of WEB_SEARCH
6. **No Web Search** - Factual questions returning "Unknown intent"

## Fix Steps

### 1. Fix ChatHandler artifacts and verbose responses
- Add more artifact patterns to strip
- Improve response truncation at first irrelevant content
- Limit max_tokens to 75 (currently 100)

### 2. Fix IntentDetector hallucinations
- Make prompt EXTREMELY strict about valid intents
- Add validation layer to reject invalid intents
- Default unknown intents to WEB_SEARCH for questions

### 3. Fix contact_manager KeyError
- Handle both 'phone_number' and 'number' keys
- Add safe dict access with .get()

### 4. Fix Intent Classification
- "what is [X]" should ALWAYS be WEB_SEARCH
- Add explicit examples in prompt
