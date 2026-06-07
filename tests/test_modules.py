"""
Test: STEP Reader
"""

import pytest
import numpy as np
from pathlib import Path
import sys

# Proje kök dizini
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


class TestSTEPReaderImport:
    """Import testleri"""

    def test_module_import(self):
        """Modül import edilebilmeli"""
        try:
            from src.step_reader import STEPReader, IGESReader, read_cad_file
            assert True
        except ImportError as e:
            # PythonOCC yoksa beklenen bir durum
            if "OCC" in str(e) or "pythonocc" in str(e).lower():
                pytest.skip("PythonOCC yüklü değil")
                raise

                def test_occ_availability(self):
                    """OCC kullanılabilirliği kontrol"""
                    from src.step_reader import OCC_AVAILABLE
                    print(f"OCC Available: {OCC_AVAILABLE}")


                    class TestFeatureExtractorImport:
                        """Feature Extractor import testleri"""

                        def test_module_import(self):
                            try:
                                from src.feature_extractor import (
                                    BRepFeatureExtractor,
                                    SurfaceType,
                                    FaceFeatures
                                    )
                                assert True
                            except ImportError as e:
                                if "OCC" in str(e):
                                    pytest.skip("PythonOCC yüklü değil")
                                    raise

                                    def test_surface_types(self):
                                        """Yüzey tipleri tanımlı mı"""
                                        from src.feature_extractor import SurfaceType

                                        expected = ["PLANE", "CYLINDER", "CONE", "SPHERE", "TORUS", "BSPLINE"]
                                        for name in expected:
                                            assert hasattr(SurfaceType, name)

                                            def test_face_features_to_vector(self):
                                                """FaceFeatures vektöre dönüşebilmeli"""
                                                from src.feature_extractor import FaceFeatures, SurfaceType

                                                features = FaceFeatures(
                                                    face_id=0,
                                                    surface_type=SurfaceType.PLANE,
                                                    surface_type_onehot=np.array([1,0,0,0,0,0,0,0,0,0], dtype=np.float32),
                                                    area=100.0,
                                                    mean_curvature=0.0,
                                                    gaussian_curvature=0.0,
                                                    max_curvature=0.0,
                                                    min_curvature=0.0,
                                                    centroid=np.array([0,0,0], dtype=np.float32),
                                                    normal=np.array([0,0,1], dtype=np.float32),
                                                    radius=None,
                                                    axis=None
                                                    )

                                                vec = features.to_vector()
                                                assert vec.shape == (25,)
                                                assert vec.dtype == np.float32


                                                class TestGraphBuilderImport:
                                                    """Graph Builder import testleri"""

                                                    def test_module_import(self):
                                                        try:
                                                            from src.graph_builder import GraphBuilder
                                                            assert True
                                                        except ImportError as e:
                                                            if "OCC" in str(e):
                                                                pytest.skip("PythonOCC yüklü değil")
                                                                raise


                                                                class TestModelsImport:
                                                                    """Model import testleri"""

                                                                    def test_brep_gnn_import(self):
                                                                        try:
                                                                            from src.models.brep_gnn import BRepGNN, BRepGNNConfig
                                                                            assert True
                                                                        except ImportError as e:
                                                                            if "torch" in str(e).lower():
                                                                                pytest.skip("PyTorch yüklü değil")
                                                                                raise

                                                                                def test_uv_net_import(self):
                                                                                    try:
                                                                                        from src.models.uv_net import UVNetModel, UVNetConfig
                                                                                        assert True
                                                                                    except ImportError as e:
                                                                                        if "torch" in str(e).lower():
                                                                                            pytest.skip("PyTorch yüklü değil")
                                                                                            raise


                                                                                            class TestBRepGNN:
                                                                                                """BRepGNN model testleri"""

                                                                                                @pytest.fixture
                                                                                                def model_and_data(self):
                                                                                                    try:
                                                                                                        import torch
                                                                                                        from src.models.brep_gnn import BRepGNN, BRepGNNConfig
                                                                                                    except ImportError:
                                                                                                        pytest.skip("PyTorch veya model yüklenemedi")

                                                                                                        config = BRepGNNConfig(
                                                                                                            in_channels=25,
                                                                                                            hidden_channels=32,
                                                                                                            num_classes=5
                                                                                                            )
                                                                                                        model = BRepGNN(config)

                                                                                                        # Dummy data
                                                                                                        x = torch.randn(10, 25)
                                                                                                        edge_index = torch.randint(0, 10, (2, 20))

                                                                                                        return model, x, edge_index

                                                                                                        def test_forward(self, model_and_data):
                                                                                                            model, x, edge_index = model_and_data

                                                                                                            output = model(x, edge_index)
                                                                                                            assert output.shape == (1, 5)

                                                                                                            def test_node_embeddings(self, model_and_data):
                                                                                                                model, x, edge_index = model_and_data

                                                                                                                node_emb = model.get_node_embeddings(x, edge_index)
                                                                                                                assert node_emb.shape == (10, 32) # hidden_channels


                                                                                                                class TestUVNet:
                                                                                                                    """UV-Net model testleri"""

                                                                                                                    @pytest.fixture
                                                                                                                    def model_and_data(self):
                                                                                                                        try:
                                                                                                                            import torch
                                                                                                                            from src.models.uv_net import UVNetModel, UVNetConfig
                                                                                                                        except ImportError:
                                                                                                                            pytest.skip("PyTorch veya model yüklenemedi")

                                                                                                                            config = UVNetConfig(
                                                                                                                                grid_size=16, # Daha küçük test için
                                                                                                                                grid_channels=7,
                                                                                                                                num_classes=5
                                                                                                                                )
                                                                                                                            model = UVNetModel(config)

                                                                                                                            # Dummy data
                                                                                                                            num_faces = 8
                                                                                                                            uv_grids = torch.randn(num_faces, 7, 16, 16)
                                                                                                                            edge_index = torch.randint(0, num_faces, (2, 15))

                                                                                                                            return model, uv_grids, edge_index

                                                                                                                            def test_forward(self, model_and_data):
                                                                                                                                model, uv_grids, edge_index = model_and_data

                                                                                                                                output = model(uv_grids, edge_index)
                                                                                                                                assert output.shape == (1, 5)

                                                                                                                                def test_encode(self, model_and_data):
                                                                                                                                    model, uv_grids, edge_index = model_and_data

                                                                                                                                    embedding = model.encode(uv_grids, edge_index)
                                                                                                                                    assert embedding.shape[0] == 1
                                                                                                                                    # L2 normalized olmalı
                                                                                                                                    assert torch.allclose(embedding.norm(), torch.tensor(1.0), atol=0.01)


                                                                                                                                    if __name__ == "__main__":
                                                                                                                                        pytest.main([__file__, "-v"])
