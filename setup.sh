#!/bin/bash
# CAD-AI Ortam Kurulum Scripti
# CAD B-Rep Geometric Learning - B-Rep Geometrik Derin Öğrenme

set -e

echo "=========================================="
echo "CAD-AI Ortam Kurulumu"
echo "=========================================="

# Conda kontrolü
if ! command -v conda &> /dev/null; then
    echo "❌ Conda bulunamadı!"
    echo "Miniconda yükleyin: https://docs.conda.io/en/latest/miniconda.html"
    exit 1
fi

echo "✓ Conda bulundu"

# Ortam adı
ENV_NAME="cad-ai"

# Mevcut ortam kontrolü
if conda env list | grep -q "^${ENV_NAME} "; then
    echo "⚠️  '$ENV_NAME' ortamı zaten var."
    read -p "Silip yeniden oluşturmak ister misiniz? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        conda env remove -n $ENV_NAME -y
    else
        echo "Mevcut ortam kullanılıyor..."
        conda activate $ENV_NAME
        exit 0
    fi
fi

echo ""
echo "1. Conda ortamı oluşturuluyor..."
conda create -n $ENV_NAME python=3.10 -y

echo ""
echo "2. Conda ortamı aktifleştiriliyor..."
eval "$(conda shell.bash hook)"
conda activate $ENV_NAME

echo ""
echo "3. PythonOCC kurulumu..."
conda install -c conda-forge pythonocc-core -y

echo ""
echo "4. PyTorch kurulumu..."
pip install torch torchvision

echo ""
echo "5. PyTorch Geometric kurulumu..."
pip install torch-geometric

echo ""
echo "6. Diğer bağımlılıklar..."
pip install numpy scipy networkx matplotlib
pip install rich tqdm pyyaml
pip install open3d trimesh
pip install pytest jupyter

echo ""
echo "=========================================="
echo "✓ Kurulum tamamlandı!"
echo "=========================================="
echo ""
echo "Ortamı aktifleştirmek için:"
echo "  conda activate $ENV_NAME"
echo ""
echo "Test etmek için:"
echo "  python -c \"from OCC.Core.STEPControl import STEPControl_Reader; print('PythonOCC OK!')\""
echo "  python -c \"import torch_geometric; print('PyTorch Geometric OK!')\""
echo ""
echo "Demo çalıştırmak için:"
echo "  cd CAD"
echo "  python examples/basic_usage.py --demo"
