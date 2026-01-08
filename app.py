#!/usr/bin/env python3
"""
Simple Python API to retrieve GCP access token using gcloud CLI.
Assumes gcloud auth is already configured.
"""

import os
import subprocess
from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes


def get_gcp_token():
    """
    Execute 'gcloud auth print-access-token' command and return the token.
    
    Returns:
        str: The access token from gcloud CLI
        
    Raises:
        subprocess.CalledProcessError: If gcloud command fails
        FileNotFoundError: If gcloud CLI is not installed
    """
    try:
        result = subprocess.run(
            ['gcloud', 'auth', 'print-access-token'],
            capture_output=True,
            text=True,
            check=True,
            timeout=30
        )
        token = result.stdout.strip()
        # print(f"Token: {token}")
        return token
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Failed to get access token: {e.stderr}")
    except FileNotFoundError:
        raise RuntimeError("gcloud CLI is not installed or not in PATH")


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({'status': 'healthy'}), 200


@app.route('/token', methods=['GET'])
def get_token():
    """
    Endpoint to retrieve GCP access token.
    
    Returns:
        JSON response with token or error message
    """
    try:
        token = get_gcp_token()
        return jsonify({
            'token': token,
            'status': 'success'
        }), 200
    except RuntimeError as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500
    except Exception as e:
        return jsonify({
            'error': f'Unexpected error: {str(e)}',
            'status': 'error'
        }), 500


if __name__ == '__main__':
    # Get port from environment variable or default to 8080
    port = int(os.environ.get('PORT', 8080))
    host = os.environ.get('HOST', '0.0.0.0')
    
    print(f"Starting GCP Token API server on {host}:{port}")
    app.run(host=host, port=port, debug=True)

