# Chapter 7 · Containerized shuttle planner

A campus dispatcher needs the minimum number of buses and the number of empty seats. The Flask service rounds up to a whole bus and rejects invalid passenger counts or capacities.

## Run independently

Use Python 3.12 in this directory. Run the commands in a terminal with your virtual environment activated. The example supplies its own data.

```bash
python -m pip install "Flask>=3,<4"
python implementation.py --test
python implementation.py
```

## Sample output (excerpt)

```text
4 shuttle checks passed
```

Open http://127.0.0.1:5000/?riders=83&seats=30 in a browser. Three buses provide 90 seats, leaving seven empty. Try seats=0 for HTTP 400. Stop the local server with Ctrl+C before using Docker.

## Build and run with Docker

Use Bash or Git Bash with Docker running. The heredoc supplies the Dockerfile through standard input so the chapter needs only two files.

```bash
docker build -t shuttle -f - . <<'EOF'
FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir "Flask>=3,<4"
COPY implementation.py .
EXPOSE 5000
CMD ["python", "implementation.py", "--container"]
EOF
docker run --rm shuttle python implementation.py --test
docker run --rm -p 127.0.0.1:5000:5000 shuttle
```

Visit the same URL. The container listens on all internal interfaces and Docker publishes the port only on the host loopback address. This uses Flask’s development server for classroom use. Each request is independent and needs no shared storage.

## How the cookbook examples fit together

| Source files         | Role in [implementation.py](implementation.py)                                                               |
| -------------------- | ----------------------------------------------------------------------------------------------------------- |
| `dockerize.py`     | The Flask root route calculates fleet requirements. The container flag changes the bind address.            |
| `requirements.txt` | The local install command and image build specify Flask 3.                                                  |
| `Dockerfile`       | The inline recipe selects Python, installs Flask, copies the app, exposes port 5000 and starts the service. |

Source material — Packt, [Python Parallel Programming Cookbook, Second Edition · Chapter 7](https://github.com/PacktPublishing/Python-Parallel-Programming-Cookbook-Second-Edition/tree/master/Chapter07). The scenario and test data are original.
