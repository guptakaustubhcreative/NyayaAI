# NyayaAI cloud — bundled legal dataset
No Indian Kanoon account or API is required. The bundled dataset contains 55 original legal summaries converted to ingestible records. These are NOT verified statutes; source URLs are general India Code references. Original transition rules are excluded from retrieval because they need legal review.

1. Create MongoDB Atlas cluster and restricted database user; allow Render outbound IP ranges in Atlas. Copy MONGO_URI.
2. Create a Groq API key at https://console.groq.com/keys. Confirm model availability.
3. Push folder contents to a private GitHub repository. Do not commit secrets.
4. Create a Render Docker web service from the repository (or use render.yaml Blueprint). Standard plan is paid; check memory and pricing. Health path /health.
5. Set MONGO_URI, GROQ_API_KEY, GROQ_MODEL, CLOUD_MODE=1, SECURE_COOKIE=1, SAVE_HISTORY=0 and temporarily ALLOW_REGISTRATION=1 in Render environment. Register a demo account then disable registration and redeploy.
6. Open the assigned HTTPS URL. Sign in and submit fictional or redacted queries. No ingestion command needed; chunks are bundled and embeddings built on first query.

Cloud uploads are disabled for privacy; local OCR remains available. Queries and retrieved summaries go to Groq. Five requests per account per UTC day. Not ready for unrestricted public use. Local mode supports Ollama and local MongoDB. Syntax and dataset checks only; live deployment and legal accuracy not verified.
