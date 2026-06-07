# Source Generated with Decompyle++
# File: app.cpython-310.pyc (Python 3.10)

'''
CAD Benzerlik Arama Sistemi
==================================

B-Rep tabanlı geometrik benzerlik arama için Streamlit web uygulaması.

Çalıştırma:
    streamlit run app.py
'''
import streamlit as st
import sys
import os
import tempfile
from pathlib import Path
import numpy as np
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))
from src.step_reader import STEPReader, OCC_AVAILABLE
from src.feature_extractor import BRepFeatureExtractor
from src.graph_builder import GraphBuilder
from src.models.brep_gnn import BRepGNN
import torch
st.set_page_config('CAD Analiz', '🔧', 'wide', 'expanded', **('page_title', 'page_icon', 'layout', 'initial_sidebar_state'))
st.markdown('\n<style>\n    .main-header {\n        font-size: 2.5rem;\n        font-weight: bold;\n        color: #1E3A5F;\n        margin-bottom: 0.5rem;\n    }\n    .sub-header {\n        font-size: 1.2rem;\n        color: #666;\n        margin-bottom: 2rem;\n    }\n    .metric-card {\n        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);\n        padding: 1rem;\n        border-radius: 10px;\n        color: white;\n    }\n    .result-card {\n        border: 1px solid #ddd;\n        border-radius: 10px;\n        padding: 1rem;\n        margin: 0.5rem 0;\n        transition: all 0.3s;\n    }\n    .result-card:hover {\n        box-shadow: 0 4px 15px rgba(0,0,0,0.1);\n    }\n    .similarity-high { border-left: 4px solid #28a745; }\n    .similarity-mid { border-left: 4px solid #ffc107; }\n    .similarity-low { border-left: 4px solid #dc3545; }\n</style>\n', True, **('unsafe_allow_html',))

def load_model():
    """Eğitilmiş modeli yükle (cache'le)."""
    model_path = PROJECT_ROOT / 'checkpoints' / 'best_model.pt'
    if not model_path.exists():
        return (None, None)
    checkpoint = None.load(model_path, False, 'cpu', **('weights_only', 'map_location'))
    config = checkpoint['config']
    categories = checkpoint['categories']
    model = BRepGNN(config)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()
    return (model, categories)

load_model = st.cache_resource(load_model)

def load_faiss_index():
    '''FAISS indeksini yükle.'''
    pass
# WARNING: Decompyle incomplete

load_faiss_index = st.cache_resource(load_faiss_index)

def analyze_step_file(file_path = None, model = None, categories = None):
    '''STEP dosyasını analiz et.'''
    pass
# WARNING: Decompyle incomplete


def search_similar(embedding, index, k = (5,)):
    '''Benzer parçaları ara.'''
    if index is None:
        return []
    results = None.search(embedding.reshape(1, -1), k, **('k',))
    return results


def render_sidebar():
    '''Yan panel.'''
    pass
# WARNING: Decompyle incomplete


def render_main_content(model, categories, index):
    '''Ana içerik alanı.'''
    st.markdown('<p class="main-header">🔧 CAD Analiz Sistemi</p>', True, **('unsafe_allow_html',))
    st.markdown('<p class="sub-header">B-Rep Tabanlı Geometrik Benzerlik Arama</p>', True, **('unsafe_allow_html',))
    st.markdown('### 📤 STEP Dosyası Yükle')
    uploaded_file = st.file_uploader('Analiz etmek istediğiniz STEP dosyasını sürükleyin veya seçin', [
        'step',
        'stp'], 'STEP formatında CAD dosyası (.step veya .stp)', **('type', 'help'))
# WARNING: Decompyle incomplete


def render_analysis_results(result, index):
    '''Analiz sonuçlarını göster.'''
    st.markdown('---')
    st.markdown('### 📊 Analiz Sonuçları')
    (col1, col2, col3, col4) = st.columns(4)
    with col1:
        st.metric('🎯 Tahmin', result['prediction'])
        None(None, None, None)
# WARNING: Decompyle incomplete


def main():
    '''Ana uygulama.'''
    (model, categories, index) = render_sidebar()
    if model is None:
        st.error('❌ Model yüklenemedi! Önce modeli eğitin:')
        st.code('python scripts/train.py --data_dir data/training --epochs 50')
        return None
    None(model, categories, index)

if __name__ == '__main__':
    main()
    return None
