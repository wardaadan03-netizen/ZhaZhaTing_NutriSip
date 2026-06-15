"""
API Middleware for NutriSip
"""
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Dict, Optional
import time
from collections import defaultdict
from datetime import datetime, timedelta
from loguru import logger

class LoggingMiddleware(BaseHTTPMiddleware):
    """Log all API requests and responses"""
    
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        # Log request
        logger.info(f"Request: {request.method} {request.url.path}")
        
        try:
            response = await call_next(request)
            process_time = time.time() - start_time
            
            # Log response
            logger.info(f"Response: {response.status_code} - {process_time:.3f}s")
            
            # Add custom header
            response.headers["X-Process-Time"] = str(process_time)
            
            return response
        except Exception as e:
            logger.error(f"Request failed: {e}")
            raise

class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware"""
    
    def __init__(self, app, requests_per_minute: int = 100):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.requests: Dict[str, list] = defaultdict(list)
    
    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host if request.client else "unknown"
        now = datetime.now()
        
        # Clean old requests
        minute_ago = now - timedelta(minutes=1)
        self.requests[client_ip] = [
            req_time for req_time in self.requests[client_ip]
            if req_time > minute_ago
        ]
        
        # Check rate limit
        if len(self.requests[client_ip]) >= self.requests_per_minute:
            logger.warning(f"Rate limit exceeded for {client_ip}")
            return JSONResponse(
                status_code=429,
                content={
                    "error": "Rate limit exceeded",
                    "message": f"Maximum {self.requests_per_minute} requests per minute",
                    "retry_after": 60
                }
            )
        
        self.requests[client_ip].append(now)
        return await call_next(request)

class AuthMiddleware(BaseHTTPMiddleware):
    """Authentication middleware for protected endpoints"""
    
    def __init__(self, app, api_keys: list = None):
        super().__init__(app)
        self.api_keys = api_keys or []
    
    async def dispatch(self, request: Request, call_next):
        # Skip auth for public endpoints
        public_paths = ["/", "/health", "/api/docs", "/api/redoc", "/web", "/static"]
        if any(request.url.path.startswith(path) for path in public_paths):
            return await call_next(request)
        
        # Check API key
        api_key = request.headers.get("X-API-Key")
        
        if not api_key:
            return JSONResponse(
                status_code=401,
                content={"error": "Missing API key", "message": "X-API-Key header required"}
            )
        
        if self.api_keys and api_key not in self.api_keys:
            return JSONResponse(
                status_code=403,
                content={"error": "Invalid API key", "message": "Authentication failed"}
            )
        
        return await call_next(request)

class ResponseTimeMiddleware(BaseHTTPMiddleware):
    """Track response times for monitoring"""
    
    async def dispatch(self, request: Request, call_next):
        start_time = time.perf_counter()
        response = await call_next(request)
        elapsed_time = time.perf_counter() - start_time
        
        # Log slow requests
        if elapsed_time > 1.0:
            logger.warning(f"Slow request: {request.method} {request.url.path} - {elapsed_time:.2f}s")
        
        response.headers["X-Response-Time"] = f"{elapsed_time:.4f}s"
        return response

class CORSMiddleware(BaseHTTPMiddleware):
    """CORS middleware (simplified, usually handled by FastAPI's built-in)"""
    
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, X-API-Key"
        return response