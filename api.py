"""
CAD Analysis REST API
=====================

FastAPI-based REST API for CAD part analysis and similarity search.

Usage:
    uvicorn api:app --host 0.0.0.0 --port 8000 --reload
"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import tempfile
import os
from pathlib import Path

import torch
import torch.nn.functional as F

from src.step_reader import STEPReader, read_cad_file
from src.feature_extractor import BRepFeatureExtractor
from src.graph_builder import GraphBuilder
from src.models.brep_gnn import BRepGNN
from src.embedding_search import EmbeddingIndex

# ============================================================================
# App Configuration
# ============================================================================

app = FastAPI(
    title="CAD Analysis API",
    description="B-Rep tabanlı CAD parça analizi ve benzerlik arama API'si",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PROJECT_ROOT = Path(__file__).parent


# ============================================================================
# Models & Schemas
# ============================================================================

class AnalysisResult(BaseModel):
    success: bool
    prediction: Optional[str] = None
    confidence: Optional[float] = None
    probabilities: Optional[Dict[str, float]] = None
    num_faces: Optional[int] = None
    num_edges: Optional[int] = None
    num_vertices: Optional[int] = None
    surface_types: Optional[Dict[str, int]] = None
    error: Optional[str] = None


class SimilarPart(BaseModel):
    filename: str
    filepath: str
    category: str
    similarity: float


class SimilarityResult(BaseModel):
    success: bool
    query_file: str
    similar_parts: List[SimilarPart] = []
    error: Optional[str] = None


class IndexInfo(BaseModel):
    total_parts: int
    dimension: int
    index_type: str
    categories: Dict[str, int]


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    index_loaded: bool


# ============================================================================
# Load Resources
# ============================================================================

model = None
categories = []
index = None


def load_model():
    global model, categories
    model_path = PROJECT_ROOT / "checkpoints" / "best_model.pt"
    if model_path.exists():
        checkpoint = torch.load(model_path, weights_only=False, map_location='cpu')
        config = checkpoint['config']
        categories = checkpoint.get('categories', [])
        model = BRepGNN(config)
        model.load_state_dict(checkpoint['model_state_dict'])
        model.eval()
        return True
    return False


def load_index():
    global index
    index_path = PROJECT_ROOT / "index" / "parts"
    if (PROJECT_ROOT / "index" / "parts.faiss").exists():
        index = EmbeddingIndex.load(str(index_path))
        return True
    return False


# ============================================================================
# Endpoints
# ============================================================================

@app.on_event("startup")
async def startup():
    """Load model and index on startup."""
    load_model()
    load_index()


@app.get("/", tags=["General"])
async def root():
    """API root endpoint."""
    return {
        "message": "CAD Analysis API",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse, tags=["General"])
async def health_check():
    """Check API health and resource status."""
    return HealthResponse(
        status="healthy",
        model_loaded=model is not None,
        index_loaded=index is not None
    )


@app.post("/analyze", response_model=AnalysisResult, tags=["Analysis"])
async def analyze_cad_file(file: UploadFile = File(...)):
    """
    Analyze a CAD file and return classification results.

    - **file**: CAD file to analyze (.step, .stp, .iges, .igs)
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    ext = Path(file.filename).suffix.lower()
    if ext not in ['.step', '.stp', '.iges', '.igs']:
        raise HTTPException(status_code=400, detail="Only STEP and IGES files are supported")

    # Save to temp file (preserve extension)
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        # Read CAD file
        shape = read_cad_file(tmp_path)

        # Get topology statistics
        from OCC.Core.TopExp import TopExp_Explorer
        from OCC.Core.TopAbs import TopAbs_FACE, TopAbs_EDGE, TopAbs_VERTEX
        stats = {"num_faces": 0, "num_edges": 0, "num_vertices": 0}
        for topo, key in [(TopAbs_FACE, "num_faces"), (TopAbs_EDGE, "num_edges"), (TopAbs_VERTEX, "num_vertices")]:
            exp = TopExp_Explorer(shape, topo)
            while exp.More():
                stats[key] += 1
                exp.Next()

        # Extract features
        extractor = BRepFeatureExtractor(shape)
        extractor.extract_all()
        features = extractor.to_feature_matrix()
        summary = extractor.summary()

        # Build graph
        builder = GraphBuilder(shape)
        data = builder.build_pyg_data(features)

        # Predict
        with torch.no_grad():
            out = model(data.x, data.edge_index)
            probs = torch.softmax(out, dim=1)
            pred_idx = out.argmax(dim=1).item()
            confidence = probs[0, pred_idx].item()

        # Build probability dict
        prob_dict = {}
        for i, cat in enumerate(categories):
            prob_dict[cat] = round(probs[0, i].item(), 4)

        return AnalysisResult(
            success=True,
            prediction=categories[pred_idx],
            confidence=round(confidence, 4),
            probabilities=prob_dict,
            num_faces=stats["num_faces"],
            num_edges=stats["num_edges"],
            num_vertices=stats["num_vertices"],
            surface_types=summary["surface_type_distribution"]
        )

    except Exception as e:
        return AnalysisResult(success=False, error=str(e))

    finally:
        os.unlink(tmp_path)


@app.post("/search", response_model=SimilarityResult, tags=["Similarity"])
async def search_similar(file: UploadFile = File(...), k: int = 5):
    """
    Find similar parts in the index.

    - **file**: CAD file to search for (.step, .stp, .iges, .igs)
    - **k**: Number of similar parts to return (default: 5)
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    if index is None:
        raise HTTPException(status_code=503, detail="Index not loaded")

    ext = Path(file.filename).suffix.lower()
    if ext not in ['.step', '.stp', '.iges', '.igs']:
        raise HTTPException(status_code=400, detail="Only STEP and IGES files are supported")

    # Save to temp file (preserve extension)
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        # Read CAD file
        shape = read_cad_file(tmp_path)

        # Extract features
        extractor = BRepFeatureExtractor(shape)
        extractor.extract_all()
        features = extractor.to_feature_matrix()

        # Build graph
        builder = GraphBuilder(shape)
        data = builder.build_pyg_data(features)

        # Get embedding
        with torch.no_grad():
            node_emb = model.get_node_embeddings(data.x, data.edge_index)
            from torch_geometric.nn import global_mean_pool
            batch = torch.zeros(node_emb.size(0), dtype=torch.long)
            embedding = global_mean_pool(node_emb, batch)
            embedding = F.normalize(embedding, p=2, dim=-1)
            embedding_np = embedding.cpu().numpy()

        # Search index
        results = index.search(embedding_np, k=k)

        similar_parts = []
        for r in results:
            similar_parts.append(SimilarPart(
                filename=r["filename"],
                filepath=r["filepath"],
                category=r.get("category", "unknown"),
                similarity=round(r["score"], 4)
            ))

        return SimilarityResult(
            success=True,
            query_file=file.filename,
            similar_parts=similar_parts
        )

    except Exception as e:
        return SimilarityResult(
            success=False,
            query_file=file.filename,
            error=str(e)
        )

    finally:
        os.unlink(tmp_path)


@app.get("/index/info", response_model=IndexInfo, tags=["Index"])
async def get_index_info():
    """Get information about the current index."""
    if index is None:
        raise HTTPException(status_code=503, detail="Index not loaded")

    summary = index.summary()
    return IndexInfo(
        total_parts=summary["total_parts"],
        dimension=summary["dimension"],
        index_type=summary["index_type"],
        categories=summary["categories"]
    )


@app.get("/index/parts", tags=["Index"])
async def list_indexed_parts(category: Optional[str] = None):
    """
    List all indexed parts.

    - **category**: Optional filter by category
    """
    if index is None:
        raise HTTPException(status_code=503, detail="Index not loaded")

    parts = []
    for i, (filename, filepath, meta) in enumerate(zip(
        index.filenames, index.filepaths, index.metadata
    )):
        cat = meta.get("category", "unknown")
        if category is None or cat == category:
            parts.append({
                "id": i,
                "filename": filename,
                "filepath": filepath,
                "category": cat,
                "metadata": meta
            })

    return {"total": len(parts), "parts": parts}


@app.get("/categories", tags=["Model"])
async def get_categories():
    """Get list of available categories."""
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    return {"categories": categories}


# ============================================================================
# Run directly
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
