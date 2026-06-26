# Kiwi TCMS MCP Server

MCP (Model Context Protocol) Server for Kiwi TCMS API integration.

## Installation

Using uv (recommended):

```bash
uv pip install -e .
```

Or using Docker:

```bash
docker build -t kiwi-tcms-mcp-server .
docker run -d -p 3000:3000 kiwi-tcms-mcp-server
```

## Usage

### Run HTTP Server

```bash
kiwi-tcms-mcp-server --port 3000
```

**MCP Endpoint:** `http://127.0.0.1:3000/mcp`

**Security note:** The built-in HTTP server and the `http://127.0.0.1:3000/mcp` examples in this README are meant for local machine or private-network use by default. If you need remote access and security matters, put the service behind a reverse proxy that adds authentication and TLS.

### CLI Options

```bash
kiwi-tcms-mcp-server [OPTIONS]

Options:
  --transport {stdio,http,sse}  Transport mode (default: http)
  --port PORT                   Port for HTTP mode (default: 3000)
  --host HOST                   Host for HTTP mode (default: 127.0.0.1)
```

## Configuration

Configuration can be provided **either** by the server (environment variables) **or** by the MCP client (`configure` tool), or a **combination** of both.

### Option 1: Server-side Configuration (Environment Variables)

Set these on the server before running:

```bash
export KIWI_TCMS_URL=https://tcms.example.com/json-rpc
export KIWI_TCMS_USERNAME=your-username
export KIWI_TCMS_PASSWORD=your-password

kiwi-tcms-mcp-server --port 3000
```

### Option 2: Client-side Configuration (`configure` tool)

If server has no environment variables set, client must provide all:

```json
{
  "url": "https://tcms.example.com",
  "username": "your-username",
  "password": "your-password"
}
```

### Option 3: Mixed Configuration (Recommended for Docker)

**Server** (Docker) - Only URL:
```bash
KIWI_TCMS_URL=https://tcms.example.com kiwi-tcms-mcp-server
```

**Client** - Username & Password:
```json
{
  "username": "your-username",
  "password": "your-password"
}
```

The `configure` tool merges client values with server environment variables (client values take precedence).

## MCP Client Configuration

### OpenCode (`.opencode.json`)

Use the `--allow-http` example below only when the MCP server stays on your local machine or a trusted private network. For security-conscious remote deployments, place this service behind a reverse proxy with authentication and TLS, then connect through that HTTPS endpoint instead.

```json
{
  "mcpServers": {
    "kiwi-tcms": {
      "type": "local",
      "command": [
        "npx",
        "-y",
        "mcp-remote@latest",
        "http://127.0.0.1:3000/mcp",
        "--allow-http"
      ],
      "enabled": true
    }
  }
}
```

### Claude Code (`~/.claude/settings.json`)

**Using mcp-remote (HTTP mode) - 서버는 URL만, 인증은 클라이언트에서:**

Use this `--allow-http` setup only for local machine or private-network access. When exposing the service remotely, the recommended path is a reverse proxy in front of the MCP server that enforces authentication and TLS.

```bash
# 1. 서버 실행 (URL만 환경변수로 설정)
export KIWI_TCMS_URL=https://tcms.example.com/json-rpc
kiwi-tcms-mcp-server --port 3000

# 2. Claude Code 설정 (mcp-remote로 연결)
```

```json
{
  "mcpServers": {
    "kiwi-tcms": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote@latest",
        "http://127.0.0.1:3000/mcp",
        "--allow-http"
      ]
    }
  }
}
```

**3. Claude Code 대화창에서 인증:**
```
User: TCMS에 연결해줘
AI: TCMS 서버에 연결하려면 username과 password가 필요합니다.
User: username은 your-username, password는 your-password야
AI: [configure(username="your-username", password="your-password") 도구 호출]
```

### Codex CLI (`~/.codex/config.toml`)

This `--allow-http` example is for local machine or private-network use by default. If you need remote access, prefer an HTTPS endpoint provided by a reverse proxy with authentication and TLS.

```toml
[mcp_servers.kiwi-tcms]
command = "npx"
args = ["-y", "mcp-remote@latest", "http://127.0.0.1:3000/mcp", "--allow-http"]
enabled = true
```

### Gemini CLI (`~/.gemini/settings.json`)

This `--allow-http` example is also intended for local machine or private-network use. For remote deployments, run the MCP server behind a reverse proxy with authentication and TLS, then point the client at that HTTPS address.

```json
{
  "mcpServers": {
    "kiwi-tcms": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote@latest",
        "http://127.0.0.1:3000/mcp",
        "--allow-http"
      ]
    }
  }
}
```

## Available Tools

### Configuration
- `configure(url, username, password)` - Configure TCMS connection

### TestCase
- `testcase_filter` - Filter test cases
- `testcase_get` - Get a test case by ID
- `testcase_create` - Create a new test case
- `testcase_update` - Update a test case

### TestPlan
- `testplan_filter` - Filter test plans
- `testplan_get` - Get a test plan by ID
- `testplan_create` - Create a new test plan
- `testplan_add_case` - Add a test case to a plan

### TestRun
- `testrun_filter` - Filter test runs
- `testrun_get` - Get a test run by ID
- `testrun_create` - Create a new test run
- `testrun_add_case` - Add a test case to a run
- `testrun_update` - Update a test run

### TestExecution
- `testexecution_filter` - Filter test executions
- `testexecution_get` - Get a test execution by ID
- `testexecution_update` - Update test execution status
- `testexecution_add_comment` - Add comment to test execution

### Product
- `product_filter` - Filter products
- `product_get` - Get a product by ID
- `product_create` - Create a new product

### Version
- `version_filter` - Filter versions
- `version_get` - Get a version by ID
- `version_create` - Create a new version

### Build
- `build_filter` - Filter builds
- `build_get` - Get a build by ID
- `build_create` - Create a new build

### Other
- `category_filter` - Filter categories
- `priority_filter` - Filter priorities
- `testcasestatus_filter` - Filter test case statuses
- `testexecutionstatus_filter` - Filter test execution statuses
- `plantype_filter` - Filter plan types
- `classification_filter` - Filter classifications

## Docker

See [DOCKER.md](DOCKER.md) for Docker deployment instructions.
