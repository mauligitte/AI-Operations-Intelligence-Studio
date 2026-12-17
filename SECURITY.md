# Security and deployment notes

## Defensive upload controls

- Uploads are limited to 5 MB by Streamlit configuration and application-side checks.
- CSV/XLSX data is limited to 10,000 rows and 100 columns.
- Excel archives are checked for excessive entry counts, expansion size, compression ratios, and suspicious internal paths before parsing.
- PDF uploads are limited to 100 pages and reject encrypted or malformed files.
- Uploads are processed in memory; this application does not intentionally persist uploaded source files.
- AI prompts and responses are bounded. User-facing errors are generic; technical details are logged server-side.

## Hosted deployment

This application uses a local Ollama endpoint for Qwen3. A hosted Streamlit instance does not automatically have access to your personal computer's Ollama service. In Streamlit Community Cloud, add this under **App settings → Secrets** to disable local inference:

```toml
LOCAL_AI_ENABLED = "false"
```

The AI Integration Bridge will continue to create copy-ready prompts for ChatGPT and Claude. Do not claim that this is direct API integration.

## Important limitations

These controls reduce common application-level risks; they do not provide global bot detection, DDoS protection, or a guarantee against all attacks. Use hosting-platform controls and monitor resource usage. Do not upload real customer, personal, confidential, or sensitive financial data to a public demo. Use synthetic sample data only.

A public GitHub repository allows anyone to read and copy its source. Visitors cannot change the original repository unless they have been granted write access. Enable GitHub two-factor authentication and grant collaborators only the permissions they need.
