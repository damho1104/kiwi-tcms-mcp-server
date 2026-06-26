# Kiwi TCMS MCP Server - Docker

## Build

```bash
docker build -t kiwi-tcms-mcp-server .
```

## Run

### Using Docker

```bash
docker run -d \
  -p 3000:3000 \
  -e KIWI_TCMS_URL=https://tcms.example.com/xml-rpc/ \
  -e KIWI_TCMS_USERNAME=admin \
  -e KIWI_TCMS_PASSWORD=secret \
  --name kiwi-tcms-mcp \
  kiwi-tcms-mcp-server
```

### Using Docker Compose

1. Create `.env` file:

```env
KIWI_TCMS_URL=https://tcms.example.com/xml-rpc/
KIWI_TCMS_USERNAME=admin
KIWI_TCMS_PASSWORD=secret
```

2. Run:

```bash
docker-compose up -d
```

## MCP Client Configuration

### OpenCode

```json
{
  "mcpServers": {
    "kiwi-tcms": {
      "type": "local",
      "command": [
        "npx",
        "-y",
        "mcp-remote@latest",
        "http://localhost:3000/mcp",
        "--allow-http"
      ],
      "enabled": true
    }
  }
}
```

### Claude Code

```json
{
  "mcpServers": {
    "kiwi-tcms": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote@latest",
        "http://localhost:3000/mcp",
        "--allow-http"
      ]
    }
  }
}
```

## Notes

- Docker container listens on `0.0.0.0:3000` (all interfaces)
- MCP endpoint: `http://localhost:3000/mcp`
- Environment variables are required for TCMS connection
