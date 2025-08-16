from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, status
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import subprocess
import os
import tempfile
import shutil
import logging
import uuid
import asyncio
import re
from pathlib import Path
from typing import Optional
import time
from contextlib import asynccontextmanager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
MAX_COMPILE_TIME = 30  # 30 seconds
ALLOWED_EXTENSIONS = {".tex"}
API_KEY = os.getenv("API_KEY")  # Set in environment
WORK_DIR = Path("/tmp/latex_work")

# Security
security = HTTPBearer() if API_KEY else None

def verify_api_key(credentials: HTTPAuthorizationCredentials = Depends(security)):
    if API_KEY and (not credentials or credentials.credentials != API_KEY):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
    return credentials

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    WORK_DIR.mkdir(exist_ok=True)
    logger.info("LaTeX API starting up...")
    yield
    # Shutdown
    logger.info("LaTeX API shutting down...")

app = FastAPI(
    title="LaTeX Compiler API",
    description="Production-ready LaTeX to PDF compiler API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for your domain in production
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

def validate_tex_filename(filename: str) -> str:
    """Validate and sanitize filename"""
    if not filename:
        raise HTTPException(status_code=400, detail="Filename is required")
    
    # Remove path traversal attempts
    filename = os.path.basename(filename)
    
    # Check extension
    if not any(filename.lower().endswith(ext) for ext in ALLOWED_EXTENSIONS):
        raise HTTPException(status_code=400, detail="Only .tex files allowed")
    
    # Sanitize filename
    filename = re.sub(r'[^a-zA-Z0-9._-]', '_', filename)
    
    return filename

def validate_tex_content(content: bytes) -> None:
    """Basic validation of LaTeX content"""
    try:
        content_str = content.decode('utf-8')
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="File must be UTF-8 encoded")
    
    # Check for potentially dangerous commands
    dangerous_commands = [
        r'\\write18',
        r'\\input\{.*\|',
        r'\\immediate\\write18',
        r'\\def\\*',
    ]
    
    for cmd in dangerous_commands:
        if re.search(cmd, content_str, re.IGNORECASE):
            raise HTTPException(status_code=400, detail="Dangerous LaTeX command detected")

async def compile_latex_safe(tex_path: Path, work_dir: Path) -> Optional[Path]:
    """Safely compile LaTeX with timeout and sandboxing"""
    try:
        # Run pdflatex with restricted options
        process = await asyncio.create_subprocess_exec(
            "pdflatex",
            "-interaction=nonstopmode",
            "-no-shell-escape",  # Disable shell commands
            "-halt-on-error",
            str(tex_path),
            cwd=work_dir,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await asyncio.wait_for(
            process.communicate(), 
            timeout=MAX_COMPILE_TIME
        )
        
        if process.returncode == 0:
            pdf_path = tex_path.with_suffix('.pdf')
            return pdf_path if pdf_path.exists() else None
        else:
            logger.error(f"LaTeX compilation failed: {stderr.decode()}")
            return None
            
    except asyncio.TimeoutError:
        logger.error("LaTeX compilation timed out")
        return None
    except Exception as e:
        logger.error(f"LaTeX compilation error: {e}")
        return None

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": time.time()}

@app.get("/")
async def root():
    """API information"""
    return {
        "name": "LaTeX Compiler API",
        "version": "1.0.0",
        "status": "running",
        "max_file_size_mb": MAX_FILE_SIZE // (1024 * 1024),
        "max_compile_time_seconds": MAX_COMPILE_TIME
    }

@app.post("/compile/")
async def compile_tex(
    file: UploadFile = File(...),
    _: Optional[HTTPAuthorizationCredentials] = Depends(verify_api_key) if API_KEY else None
):
    """Compile LaTeX file to PDF"""
    start_time = time.time()
    work_dir = None
    
    try:
        # Validate file size
        content = await file.read()
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413, 
                detail=f"File too large. Max size: {MAX_FILE_SIZE // (1024 * 1024)}MB"
            )
        
        # Validate filename and content
        filename = validate_tex_filename(file.filename)
        validate_tex_content(content)
        
        # Create temporary working directory
        work_dir = WORK_DIR / str(uuid.uuid4())
        work_dir.mkdir(parents=True, exist_ok=True)
        
        tex_path = work_dir / filename
        
        # Save uploaded file
        with open(tex_path, "wb") as f:
            f.write(content)
        
        logger.info(f"Compiling {filename} (size: {len(content)} bytes)")
        
        # Compile LaTeX
        pdf_path = await compile_latex_safe(tex_path, work_dir)
        
        if pdf_path and pdf_path.exists():
            compile_time = time.time() - start_time
            logger.info(f"Successfully compiled {filename} in {compile_time:.2f}s")
            
            # Return PDF file
            return FileResponse(
                path=str(pdf_path),
                media_type="application/pdf",
                filename=pdf_path.name,
                headers={"X-Compile-Time": str(compile_time)}
            )
        else:
            raise HTTPException(status_code=500, detail="LaTeX compilation failed")
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
    
    finally:
        # Cleanup temporary files
        if work_dir and work_dir.exists():
            try:
                shutil.rmtree(work_dir)
            except Exception as e:
                logger.warning(f"Failed to cleanup {work_dir}: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
