
# Commercial Real Estate Loan Analyzer (Google ADK)

Welcome to Google Cloud Shell, a tool for managing resources hosted on Google Cloud Platform!
The machine comes pre-installed with the Google Cloud SDK and other popular developer tools.

Your 5GB home directory will persist across sessions, but the VM is ephemeral and will be reset
approximately 20 minutes after your session ends. No system-wide change will persist beyond that.

Type "gcloud help" to get help on using Cloud SDK. For more examples, visit
https://cloud.google.com/shell/docs/quickstart and https://cloud.google.com/shell/docs/examples

Type "cloudshell help" to get help on using the "cloudshell" utility.  Common functionality is
aliased to short commands in your shell, for example, you can type "dl <filename>" at Bash prompt to
download a file. Type "cloudshell aliases" to see these commands.

Type "help" to see this message any time. Type "builtin help" to see Bash interpreter help.

This project implements a multi-agent AI system for automated
commercial real estate loan underwriting using Google Vertex AI
and Google ADK.

## Features
- Parallel underwriting agents
- Loop-based data completeness checks
- Bank-grade credit memo generation
- Vertex AI / Gemini compatible

## Usage
1. Set environment variables in `.env`
2. Deploy via Vertex AI Agent Runtime or Cloud Run
3. Invoke `loan_orchestrator` with loan request details


