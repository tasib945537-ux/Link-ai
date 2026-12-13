# Coding workspace and sandbox status

The first coding workspace milestone is a model-assisted code drafting/review experience using the configured chat provider. It can explain code, generate files, and suggest diffs, but this repository does **not** execute submitted code yet.

A code execution sandbox is a separate security-sensitive service. Before enabling it, deploy disposable containers with:
- no network access;
- non-root user and dropped Linux capabilities;
- read-only root filesystem and a temporary writable work directory;
- CPU, memory, process-count, output-size, and wall-clock limits;
- no host mounts, Docker socket, credentials, or shared user data;
- container cleanup after each run.

Do not add a public shell endpoint or run user code inside the FastAPI API process. The runner must be threat-modelled and independently tested before being exposed.
