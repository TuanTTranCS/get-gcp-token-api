# GCP Token API

A simple API service (available in Python and Go) that retrieves GCP access tokens using the `gcloud` CLI command.

## Use Case / Background

When testing GCP APIs in Postman, you need to provide a valid access token in the Authorization header. Manually copying and pasting tokens from `gcloud auth print-access-token` is tedious and error-prone, especially since tokens expire frequently.

This API service solves this problem by providing a local HTTP endpoint that automatically retrieves fresh GCP access tokens. You can configure your Postman collection to automatically fetch and use these tokens:

1. **Pre-request Script**: Add a pre-request script at the collection level that calls this API's `/token` endpoint and stores the token in a Postman variable.

2. **Bearer Token Authentication**: Configure the collection's authentication to use Bearer Token type, referencing the variable set by the pre-request script.

This way, every request in your Postman collection automatically uses a fresh, valid GCP access token without manual intervention.

**Example Postman Pre-request Script:**
```javascript
pm.sendRequest("http://localhost:8080/token", function (err, res) {
    if (res.code === 200) {
        const jsonData = res.json();
        const tokenValue = jsonData.token.trim();
        // console.log(tokenValue)
        pm.variables.set("GCP_Bearer_Token", tokenValue);

        // // VERIFICATION: Pull the value back out to confirm it's stored
        // const savedToken = pm.variables.get("GCP_Bearer_Token");
        // console.log("Collection Variable 'GCP_Bearer_Token' is now: " + savedToken);
    }
    else
    {
        console.error(err);
    }
});
```
![Pre-request script in Postman](./images/Postman_pre-request_script.png)

Then, in your Collection's Authentication settings, set the Type to "Bearer Token" and use `{{GCP_Bearer_Token}}` as the token value.

![Collection authentication bearer token](./images/Postman_bearer-token.png)

## Prerequisites

- Google Cloud SDK (`gcloud` CLI) installed and configured
- GCP authentication already set up (run [`gcloud auth login`](https://docs.cloud.google.com/sdk/gcloud/reference/auth/login) or [`gcloud auth activate-service-account`](https://docs.cloud.google.com/sdk/gcloud/reference/auth/activate-service-account))

## Installation

### Python

**Requirements:**
- Python 3.7 or higher (This repo is running with Python 3.13.2)

1. Create a virtual environment:
```bash
python -m venv .venv
```

2. Activate the virtual environment:
```bash
# On macOS/Linux:
source .venv/bin/activate

# On Windows:
.venv\Scripts\activate
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

### Go

**Requirements:**
- Go 1.21 or higher (The curren repo was tested with go1.25.4)

1. Install Go dependencies:
```bash
go mod download
```

## Usage

### Running the API

The API server can be started with a custom port number using the `PORT` environment variable:

#### Python

```bash
# Default port (8080)
python app.py

# Custom port
PORT=3000 python app.py

# Custom host and port
HOST=127.0.0.1 PORT=5000 python app.py
```

#### Go

```bash
# Default port (8080)
go run main.go

# Custom port
PORT=3000 go run main.go

# Custom host and port
HOST=127.0.0.1 PORT=5000 go run main.go

# Or build and run the binary
go build -o gcp-token-api
./gcp-token-api

# With custom port
PORT=3000 ./gcp-token-api
```

### API Endpoints

#### GET `/health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy"
}
```

#### GET `/token`
Retrieves the GCP access token.

**Response (Success):**
```json
{
  "token": "ya29.c.example-token",
  "status": "success"
}
```

**Response (Error):**
```json
{
  "error": "Failed to get access token: ...",
  "status": "error"
}
```

## Example

```bash
# Start the server on port 3000 (Python)
PORT=3000 python app.py

# Or start the server on port 3000 (Go)
PORT=3000 go run main.go

# In another terminal, make a request
curl http://localhost:3000/token
```

## Notes

- This API assumes that `gcloud auth` has already been configured
- The token is retrieved by executing `gcloud auth print-access-token`
- The API includes CORS support for cross-origin requests

