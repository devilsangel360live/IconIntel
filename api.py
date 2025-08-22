"""
FastAPI Backend - Phase 2
RESTful API for icon search and retrieval
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from typing import List, Dict, Optional
import uvicorn
from pathlib import Path

from database import IconDatabase

# Initialize FastAPI app
app = FastAPI(
    title="Icon Intelligence Portal API",
    description="API for searching and retrieving business icons with CLIP-enhanced understanding",
    version="2.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to specific domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
db = IconDatabase()

# Mount static files (icons)
icons_path = Path("icons")
if icons_path.exists():
    app.mount("/icons", StaticFiles(directory="icons"), name="icons")

# Mount UI static files
ui_path = Path("ui")
if ui_path.exists():
    app.mount("/static", StaticFiles(directory="ui"), name="static")

# Add cache control middleware for UI files
@app.middleware("http")
async def add_cache_control_header(request, call_next):
    response = await call_next(request)
    if request.url.path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main web interface"""
    try:
        ui_file = Path("ui/index.html")
        if ui_file.exists():
            with open(ui_file, "r") as f:
                return HTMLResponse(content=f.read())
        else:
            return {
                "message": "Icon Intelligence Portal API",
                "version": "2.0.0",
                "status": "running",
                "endpoints": {
                    "web_interface": "/",
                    "search": "/search?q={query}",
                    "categories": "/categories",
                    "shapes": "/shapes",
                    "stats": "/stats",
                    "icon": "/icon/{icon_id}"
                }
            }
    except Exception as e:
        return {
            "message": "Icon Intelligence Portal API",
            "version": "2.0.0",
            "status": "running",
            "error": f"Could not load UI: {str(e)}",
            "endpoints": {
                "web_interface": "/",
                "search": "/search?q={query}",
                "categories": "/categories",
                "shapes": "/shapes",
                "stats": "/stats",
                "icon": "/icon/{icon_id}"
            }
        }


@app.get("/search")
async def search_icons(
    q: str = Query(..., description="Search query"),
    limit: int = Query(50, description="Maximum number of results"),
    category: Optional[str] = Query(None, description="Filter by business category"),
    shape: Optional[str] = Query(None, description="Filter by primary shape"),
    complexity: Optional[str] = Query(None, description="Filter by complexity level")
):
    """Search icons by query with optional filters"""
    try:
        # Basic search
        results = db.search_icons(q, limit=limit)
        
        # Apply filters if specified
        if category:
            results = [r for r in results if r.get('business_category') == category]
        
        if shape:
            results = [r for r in results if r.get('primary_shape') == shape]
        
        if complexity:
            results = [r for r in results if r.get('complexity_level') == complexity]
        
        return {
            "query": q,
            "filters": {
                "category": category,
                "shape": shape,
                "complexity": complexity
            },
            "total_results": len(results),
            "results": results
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@app.get("/categories")
async def get_categories():
    """Get all available business categories"""
    try:
        stats = db.get_database_stats()
        categories = stats.get('category_counts', {})
        
        return {
            "categories": [
                {
                    "name": category,
                    "count": count,
                    "endpoint": f"/search?category={category}"
                }
                for category, count in categories.items()
            ],
            "total_categories": len(categories)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get categories: {str(e)}")


@app.get("/shapes")
async def get_shapes():
    """Get all available primary shapes"""
    try:
        stats = db.get_database_stats()
        shapes = stats.get('shape_counts', {})
        
        return {
            "shapes": [
                {
                    "name": shape,
                    "count": count,
                    "endpoint": f"/search?shape={shape}"
                }
                for shape, count in shapes.items()
            ],
            "total_shapes": len(shapes)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get shapes: {str(e)}")


@app.get("/stats")
async def get_stats():
    """Get database statistics"""
    try:
        stats = db.get_database_stats()
        
        return {
            "database_stats": stats,
            "search_endpoints": {
                "text_search": "/search?q={query}",
                "category_search": "/search?category={category}",
                "shape_search": "/search?shape={shape}",
                "complexity_search": "/search?complexity={complexity}"
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get stats: {str(e)}")


@app.get("/icon/{icon_id}")
async def get_icon(icon_id: str):
    """Get specific icon by ID"""
    try:
        # Search for icon by ID
        results = db.search_icons(icon_id, limit=1)
        
        if not results:
            raise HTTPException(status_code=404, detail="Icon not found")
        
        icon = results[0]
        
        return {
            "icon": icon,
            "download_url": f"/icons/{icon['filename']}",
            "related_endpoints": {
                "similar_by_category": f"/search?category={icon.get('business_category', '')}",
                "similar_by_shape": f"/search?shape={icon.get('primary_shape', '')}"
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get icon: {str(e)}")


@app.get("/browse")
async def browse_icons(
    category: Optional[str] = Query(None, description="Business category (comma-separated for multiple)"),
    shape: Optional[str] = Query(None, description="Primary shape (comma-separated for multiple)"),
    complexity: Optional[str] = Query(None, description="Complexity level"),
    limit: int = Query(50, description="Maximum number of results"),
    offset: int = Query(0, description="Number of results to skip")
):
    """Browse icons with filters and pagination"""
    try:
        results = []
        
        # Handle multiple categories
        if category:
            categories = [cat.strip() for cat in category.split(',')]
            for cat in categories:
                cat_results = db.get_icons_by_category(cat, limit=limit + offset)
                results.extend(cat_results)
            
            # Remove duplicates based on icon ID
            seen_ids = set()
            unique_results = []
            for result in results:
                if result['id'] not in seen_ids:
                    seen_ids.add(result['id'])
                    unique_results.append(result)
            results = unique_results
            
        # Handle multiple shapes
        elif shape:
            shapes = [shape.strip() for shape in shape.split(',')]
            for shape_name in shapes:
                shape_results = db.get_icons_by_shape(shape_name, limit=limit + offset)
                results.extend(shape_results)
            
            # Remove duplicates based on icon ID
            seen_ids = set()
            unique_results = []
            for result in results:
                if result['id'] not in seen_ids:
                    seen_ids.add(result['id'])
                    unique_results.append(result)
            results = unique_results
            
        else:
            # Get all icons with pagination
            results = db.search_icons("", limit=limit + offset)
        
        # Apply complexity filter if specified
        if complexity:
            results = [r for r in results if r.get('complexity_level') == complexity]
        
        # Apply pagination
        total_count = len(results)
        results = results[offset:offset + limit]
        
        return {
            "filters": {
                "category": category,
                "shape": shape,
                "complexity": complexity
            },
            "pagination": {
                "limit": limit,
                "offset": offset,
                "total_results": total_count
            },
            "results": results
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Browse failed: {str(e)}")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        stats = db.get_database_stats()
        return {
            "status": "healthy",
            "database": "connected",
            "total_icons": stats.get('total_icons', 0),
            "timestamp": "2025-08-20T21:00:00Z"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e),
            "timestamp": "2025-08-20T21:00:00Z"
        }


if __name__ == "__main__":
    print("🚀 Starting Icon Intelligence Portal API...")
    print("📊 Database status:", "Connected" if db else "Disconnected")
    print("🌐 API will be available at: http://localhost:8000")
    print("📚 API documentation at: http://localhost:8000/docs")
    
    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 