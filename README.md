# Milvus Docker Compose

This repository provides a Docker Compose setup for running Milvus Lite in standalone mode.

## Overview

Milvus is a cloud-native vector database designed for embedding similarity search and AI applications. This setup uses the official Milvus standalone image with embedded etcd and local storage for a lightweight deployment.

## Quick Start

1. **Copy the environment file:**
   ```bash
   cp .env.example .env
   ```

2. **Start Milvus:**
   ```bash
   docker-compose up -d
   ```

3. **Check the status:**
   ```bash
   docker-compose ps
   docker-compose logs -f milvus
   ```

4. **Access Milvus:**
   - gRPC endpoint: `localhost:19530`
   - Metrics endpoint: `http://localhost:9091/metrics`
   - Health check: `http://localhost:9091/healthz`

## Configuration

### Environment Variables

The following environment variables can be customized in your `.env` file:

- `MILVUS_PORT` - Milvus gRPC port (default: 19530)
- `MILVUS_METRICS_PORT` - Milvus metrics port (default: 9091)

### Resource Requirements

The default configuration includes resource recommendations:

- **Limits:** 4 CPUs, 8GB RAM
- **Reservations:** 2 CPUs, 4GB RAM

Adjust these in `docker-compose.yml` based on your workload.

### Data Persistence

Data is persisted in a Docker volume named `milvus_data`. To backup or restore data:

```bash
# Backup
docker run --rm -v milvus_data:/data -v $(pwd):/backup ubuntu tar czf /backup/milvus_backup.tar.gz -C /data .

# Restore
docker run --rm -v milvus_data:/data -v $(pwd):/backup ubuntu tar xzf /backup/milvus_backup.tar.gz -C /data
```

## Optional Components

The docker-compose file includes commented configurations for:

### External etcd

If you prefer to use an external etcd service instead of the embedded one, uncomment the `etcd` service and update the Milvus environment variables.

### MinIO (S3-Compatible Storage)

For S3-compatible object storage, uncomment the `minio` service and configure the appropriate environment variables.

## Common Commands

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# Stop and remove volumes (WARNING: deletes data)
docker-compose down -v

# View logs
docker-compose logs -f

# Restart Milvus
docker-compose restart milvus

# Check health
curl http://localhost:9091/healthz
```

## Client Connection

Connect to Milvus using the official SDKs:

### Python Example
```python
from pymilvus import connections

connections.connect(
    alias="default",
    host="localhost",
    port="19530"
)
```

### Go Example
```go
import "github.com/milvus-io/milvus-sdk-go/v2/client"

client, err := client.NewGrpcClient(
    context.Background(),
    "localhost:19530",
)
```

## Troubleshooting

### Container won't start

Check the logs:
```bash
docker-compose logs milvus
```

### Port conflicts

If ports 19530 or 9091 are already in use, modify the ports in your `.env` file.

### Out of memory

Reduce the memory limits in `docker-compose.yml` or increase Docker's available memory.

## Documentation

- [Milvus Official Documentation](https://milvus.io/docs)
- [Milvus GitHub](https://github.com/milvus-io/milvus)
- [Milvus Docker Hub](https://hub.docker.com/r/milvusdb/milvus)

## License

This configuration is provided as-is. Milvus is licensed under the Apache License 2.0.
