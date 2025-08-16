#!/usr/bin/env python3
"""
🚀 LaTeX API Generator
Automatically generates client libraries and documentation for the LaTeX API
"""

import os
import json
import subprocess
import argparse
from pathlib import Path
from typing import Dict, Any

def generate_openapi_spec(api_url: str = "http://localhost:8080") -> Dict[str, Any]:
    """Generate OpenAPI specification from running API"""
    import requests
    
    try:
        response = requests.get(f"{api_url}/openapi.json")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"❌ Error fetching OpenAPI spec: {e}")
        # Return a basic spec if API is not running
        return {
            "openapi": "3.0.0",
            "info": {
                "title": "LaTeX Compiler API",
                "version": "1.0.0",
                "description": "Production-ready LaTeX to PDF compiler API"
            },
            "servers": [{"url": api_url}],
            "paths": {
                "/compile/": {
                    "post": {
                        "summary": "Compile LaTeX to PDF",
                        "requestBody": {
                            "content": {
                                "multipart/form-data": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "file": {
                                                "type": "string",
                                                "format": "binary"
                                            }
                                        }
                                    }
                                }
                            }
                        },
                        "responses": {
                            "200": {
                                "description": "Compiled PDF",
                                "content": {
                                    "application/pdf": {
                                        "schema": {"type": "string", "format": "binary"}
                                    }
                                }
                            }
                        },
                        "security": [{"BearerAuth": []}]
                    }
                }
            },
            "components": {
                "securitySchemes": {
                    "BearerAuth": {
                        "type": "http",
                        "scheme": "bearer"
                    }
                }
            }
        }

def generate_python_client(spec: Dict[str, Any], output_dir: Path):
    """Generate Python client library"""
    client_dir = output_dir / "python_client"
    client_dir.mkdir(exist_ok=True)
    
    # Generate client code
    client_code = '''
"""
LaTeX API Python Client
Auto-generated client library for the LaTeX Compiler API
"""

import requests
from typing import Optional, BinaryIO
from pathlib import Path

class LaTeXAPIClient:
    """Client for LaTeX Compiler API"""
    
    def __init__(self, base_url: str, api_key: Optional[str] = None):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.session = requests.Session()
        
        if api_key:
            self.session.headers.update({
                'Authorization': f'Bearer {api_key}'
            })
    
    def compile_latex(self, 
                     latex_file: str | Path | BinaryIO, 
                     output_file: Optional[str | Path] = None) -> bytes:
        """
        Compile LaTeX file to PDF
        
        Args:
            latex_file: Path to .tex file or file-like object
            output_file: Optional path to save the PDF
            
        Returns:
            PDF content as bytes
            
        Raises:
            requests.RequestException: If compilation fails
        """
        url = f"{self.base_url}/compile/"
        
        # Handle different input types
        if isinstance(latex_file, (str, Path)):
            with open(latex_file, 'rb') as f:
                files = {'file': (Path(latex_file).name, f, 'text/plain')}
                response = self.session.post(url, files=files)
        else:
            # File-like object
            filename = getattr(latex_file, 'name', 'document.tex')
            files = {'file': (filename, latex_file, 'text/plain')}
            response = self.session.post(url, files=files)
        
        response.raise_for_status()
        
        # Save to file if requested
        if output_file:
            with open(output_file, 'wb') as f:
                f.write(response.content)
        
        return response.content
    
    def health_check(self) -> dict:
        """Check API health status"""
        response = self.session.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()
    
    def get_api_info(self) -> dict:
        """Get API information and limits"""
        response = self.session.get(f"{self.base_url}/")
        response.raise_for_status()
        return response.json()

# Example usage
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python latex_client.py <api_url> <latex_file> [api_key]")
        sys.exit(1)
    
    api_url = sys.argv[1]
    latex_file = sys.argv[2]
    api_key = sys.argv[3] if len(sys.argv) > 3 else None
    
    client = LaTeXAPIClient(api_url, api_key)
    
    try:
        pdf_content = client.compile_latex(latex_file, "output.pdf")
        print(f"✅ Successfully compiled {latex_file} to output.pdf")
        print(f"📄 PDF size: {len(pdf_content)} bytes")
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
'''
    
    # Write client file
    (client_dir / "latex_client.py").write_text(client_code.strip())
    
    # Generate setup.py
    setup_py = '''
from setuptools import setup, find_packages

setup(
    name="latex-api-client",
    version="1.0.0",
    description="Python client for LaTeX Compiler API",
    py_modules=["latex_client"],
    install_requires=[
        "requests>=2.25.0",
    ],
    python_requires=">=3.7",
    author="Auto-generated",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7+",
    ],
)
'''
    
    (client_dir / "setup.py").write_text(setup_py.strip())
    
    # Generate requirements.txt
    (client_dir / "requirements.txt").write_text("requests>=2.25.0\n")
    
    print(f"✅ Python client generated in {client_dir}")

def generate_javascript_client(spec: Dict[str, Any], output_dir: Path):
    """Generate JavaScript/Node.js client library"""
    client_dir = output_dir / "javascript_client"
    client_dir.mkdir(exist_ok=True)
    
    # Generate client code
    client_code = '''
/**
 * LaTeX API JavaScript Client
 * Auto-generated client library for the LaTeX Compiler API
 */

class LaTeXAPIClient {
    constructor(baseUrl, apiKey = null) {
        this.baseUrl = baseUrl.replace(/\/$/, '');
        this.apiKey = apiKey;
    }
    
    async compileLatex(latexFile, outputFileName = null) {
        const url = `${this.baseUrl}/compile/`;
        
        const formData = new FormData();
        
        if (latexFile instanceof File) {
            formData.append('file', latexFile);
        } else if (typeof latexFile === 'string') {
            // Assume it's file content
            const blob = new Blob([latexFile], { type: 'text/plain' });
            formData.append('file', blob, outputFileName || 'document.tex');
        } else {
            throw new Error('Invalid file input. Expected File object or string content.');
        }
        
        const headers = {};
        if (this.apiKey) {
            headers['Authorization'] = `Bearer ${this.apiKey}`;
        }
        
        const response = await fetch(url, {
            method: 'POST',
            headers: headers,
            body: formData
        });
        
        if (!response.ok) {
            const error = await response.text();
            throw new Error(`Compilation failed: ${error}`);
        }
        
        return response.blob();
    }
    
    async healthCheck() {
        const response = await fetch(`${this.baseUrl}/health`);
        if (!response.ok) {
            throw new Error('Health check failed');
        }
        return response.json();
    }
    
    async getApiInfo() {
        const response = await fetch(`${this.baseUrl}/`);
        if (!response.ok) {
            throw new Error('Failed to get API info');
        }
        return response.json();
    }
}

// Node.js specific exports
if (typeof module !== 'undefined' && module.exports) {
    module.exports = LaTeXAPIClient;
}

// Example usage for Node.js
if (typeof require !== 'undefined' && require.main === module) {
    const fs = require('fs');
    
    if (process.argv.length < 4) {
        console.log('Usage: node latex_client.js <api_url> <latex_file> [api_key]');
        process.exit(1);
    }
    
    const apiUrl = process.argv[2];
    const latexFile = process.argv[3];
    const apiKey = process.argv[4] || null;
    
    const client = new LaTeXAPIClient(apiUrl, apiKey);
    
    (async () => {
        try {
            const latexContent = fs.readFileSync(latexFile, 'utf8');
            const pdfBlob = await client.compileLatex(latexContent, latexFile);
            
            // Convert blob to buffer for Node.js
            const buffer = Buffer.from(await pdfBlob.arrayBuffer());
            fs.writeFileSync('output.pdf', buffer);
            
            console.log(`✅ Successfully compiled ${latexFile} to output.pdf`);
            console.log(`📄 PDF size: ${buffer.length} bytes`);
        } catch (error) {
            console.error(`❌ Error: ${error.message}`);
            process.exit(1);
        }
    })();
}
'''
    
    (client_dir / "latex_client.js").write_text(client_code.strip())
    
    # Generate package.json
    package_json = {
        "name": "latex-api-client",
        "version": "1.0.0",
        "description": "JavaScript client for LaTeX Compiler API",
        "main": "latex_client.js",
        "scripts": {
            "test": "echo \\"Error: no test specified\\" && exit 1"
        },
        "keywords": ["latex", "pdf", "api", "client"],
        "author": "Auto-generated",
        "license": "MIT"
    }
    
    with open(client_dir / "package.json", 'w') as f:
        json.dump(package_json, f, indent=2)
    
    print(f"✅ JavaScript client generated in {client_dir}")

def generate_curl_examples(spec: Dict[str, Any], output_dir: Path):
    """Generate curl examples and shell scripts"""
    examples_dir = output_dir / "curl_examples"
    examples_dir.mkdir(exist_ok=True)
    
    # Basic curl examples
    examples = '''#!/bin/bash

# LaTeX API - cURL Examples
# Usage examples for the LaTeX Compiler API

API_URL="${API_URL:-http://localhost:8080}"
API_KEY="${API_KEY:-your-api-key-here}"

echo "🚀 LaTeX API cURL Examples"
echo "API URL: $API_URL"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Health Check
echo "📋 Health Check:"
curl -s "$API_URL/health" | jq .
echo ""

# API Information
echo "ℹ️  API Information:"
curl -s "$API_URL/" | jq .
echo ""

# Compile LaTeX (without authentication)
echo "📄 Compile LaTeX (no auth):"
curl -X POST "$API_URL/compile/" \\
  -F "file=@sample.tex" \\
  --output "result_no_auth.pdf" \\
  -w "Status: %{http_code}, Time: %{time_total}s\\n"
echo ""

# Compile LaTeX (with authentication)
echo "🔐 Compile LaTeX (with API key):"
curl -X POST "$API_URL/compile/" \\
  -H "Authorization: Bearer $API_KEY" \\
  -F "file=@sample.tex" \\
  --output "result_with_auth.pdf" \\
  -w "Status: %{http_code}, Time: %{time_total}s\\n"
echo ""

# Test with invalid file
echo "❌ Test with invalid file:"
curl -X POST "$API_URL/compile/" \\
  -H "Authorization: Bearer $API_KEY" \\
  -F "file=@README.md" \\
  -w "Status: %{http_code}\\n"
echo ""

# Performance test
echo "⚡ Performance Test (10 requests):"
for i in {1..10}; do
  curl -X POST "$API_URL/compile/" \\
    -H "Authorization: Bearer $API_KEY" \\
    -F "file=@sample.tex" \\
    --output "test_$i.pdf" \\
    -w "Request $i: %{http_code} (%{time_total}s)\\n" \\
    -s
done

echo "✅ Examples completed!"
'''
    
    (examples_dir / "examples.sh").write_text(examples.strip())
    
    # Make executable
    os.chmod(examples_dir / "examples.sh", 0o755)
    
    # Generate simple test script
    test_script = '''#!/bin/bash

# Simple API test script
API_URL="${1:-http://localhost:8080}"
API_KEY="${2:-}"

echo "Testing LaTeX API at $API_URL"

# Test health endpoint
if curl -sf "$API_URL/health" > /dev/null; then
    echo "✅ Health check passed"
else
    echo "❌ Health check failed"
    exit 1
fi

# Test compilation
if [ -f "sample.tex" ]; then
    if [ -n "$API_KEY" ]; then
        if curl -sf -X POST "$API_URL/compile/" -H "Authorization: Bearer $API_KEY" -F "file=@sample.tex" -o test_output.pdf; then
            echo "✅ Compilation test passed (with auth)"
        else
            echo "❌ Compilation test failed (with auth)"
        fi
    else
        if curl -sf -X POST "$API_URL/compile/" -F "file=@sample.tex" -o test_output.pdf; then
            echo "✅ Compilation test passed (no auth)"
        else
            echo "❌ Compilation test failed (no auth)"
        fi
    fi
else
    echo "⚠️  No sample.tex file found, skipping compilation test"
fi

echo "🎉 API testing completed!"
'''
    
    (examples_dir / "test.sh").write_text(test_script.strip())
    os.chmod(examples_dir / "test.sh", 0o755)
    
    print(f"✅ cURL examples generated in {examples_dir}")

def generate_documentation(spec: Dict[str, Any], output_dir: Path):
    """Generate comprehensive API documentation"""
    docs_dir = output_dir / "docs"
    docs_dir.mkdir(exist_ok=True)
    
    # API Reference
    api_docs = '''# LaTeX Compiler API Documentation

## Overview

The LaTeX Compiler API is a production-ready service that converts LaTeX documents to PDF format. It provides a simple HTTP API with security, rate limiting, and monitoring features.

## Base URL

```
https://your-domain.com
```

## Authentication

The API supports optional Bearer token authentication. Include your API key in the Authorization header:

```
Authorization: Bearer your-api-key
```

## Endpoints

### POST /compile/

Compile a LaTeX document to PDF.

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Body: LaTeX file (.tex) as form data

**Parameters:**
- `file` (required): LaTeX file to compile

**Response:**
- Success (200): PDF file
- Error (400): Bad request (invalid file, too large, etc.)
- Error (401): Unauthorized (invalid API key)
- Error (413): File too large
- Error (500): Compilation failed

**Example:**
```bash
curl -X POST "https://your-domain.com/compile/" \\
  -H "Authorization: Bearer your-api-key" \\
  -F "file=@document.tex" \\
  --output result.pdf
```

### GET /health

Check API health status.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": 1640995200.0
}
```

### GET /

Get API information and limits.

**Response:**
```json
{
  "name": "LaTeX Compiler API",
  "version": "1.0.0",
  "status": "running",
  "max_file_size_mb": 10,
  "max_compile_time_seconds": 30
}
```

## Rate Limits

- **Default:** 60 requests per minute per IP
- **Burst:** Up to 20 additional requests
- **Headers:** Rate limit information included in response headers

## File Limits

- **Maximum file size:** 10MB (configurable)
- **Allowed formats:** .tex files only
- **Compilation timeout:** 30 seconds

## Error Handling

The API returns standard HTTP status codes:

- `200` - Success
- `400` - Bad Request (invalid file, format, etc.)
- `401` - Unauthorized (missing/invalid API key)
- `413` - Payload Too Large
- `429` - Too Many Requests (rate limited)
- `500` - Internal Server Error (compilation failed)

Error responses include a JSON body with details:

```json
{
  "detail": "Error description"
}
```

## Security Features

- Input validation and sanitization
- LaTeX command filtering (dangerous commands blocked)
- Sandboxed compilation environment
- Non-root container execution
- Automatic temporary file cleanup

## Client Libraries

Pre-built client libraries are available for:

- **Python:** `latex_client.py`
- **JavaScript/Node.js:** `latex_client.js`
- **cURL examples:** `examples.sh`

## Performance

- **Typical compilation time:** 1-5 seconds
- **Concurrent requests:** Supported with multiple workers
- **Memory usage:** ~512MB base + 100MB per worker
- **Throughput:** 50-100 requests/minute (document dependent)

## Monitoring

- Health check endpoint: `/health`
- Structured logging with timestamps
- Docker health checks included
- Performance metrics in response headers

## Support

For issues and questions:
1. Check the health endpoint: `/health`
2. Review API documentation: `/docs`
3. Check server logs for detailed error information
'''
    
    (docs_dir / "api_reference.md").write_text(api_docs.strip())
    
    # Generate OpenAPI spec file
    with open(docs_dir / "openapi.json", 'w') as f:
        json.dump(spec, f, indent=2)
    
    print(f"✅ Documentation generated in {docs_dir}")

def main():
    parser = argparse.ArgumentParser(description="Generate LaTeX API client libraries and documentation")
    parser.add_argument("--api-url", default="http://localhost:8080", help="API base URL")
    parser.add_argument("--output", default="./generated", help="Output directory")
    parser.add_argument("--clients", nargs="*", default=["python", "javascript", "curl"], 
                       choices=["python", "javascript", "curl"], help="Client libraries to generate")
    parser.add_argument("--docs", action="store_true", default=True, help="Generate documentation")
    
    args = parser.parse_args()
    
    output_dir = Path(args.output)
    output_dir.mkdir(exist_ok=True)
    
    print("🚀 Generating LaTeX API client libraries...")
    print(f"📂 Output directory: {output_dir}")
    print(f"🌐 API URL: {args.api_url}")
    
    # Get OpenAPI specification
    spec = generate_openapi_spec(args.api_url)
    
    # Generate client libraries
    if "python" in args.clients:
        generate_python_client(spec, output_dir)
    
    if "javascript" in args.clients:
        generate_javascript_client(spec, output_dir)
    
    if "curl" in args.clients:
        generate_curl_examples(spec, output_dir)
    
    # Generate documentation
    if args.docs:
        generate_documentation(spec, output_dir)
    
    print("\n🎉 Generation completed!")
    print(f"📁 Check the '{output_dir}' directory for generated files")

if __name__ == "__main__":
    main()
