# Source Generated with Decompyle++
# File: uv_sampler.cpython-310.pyc (Python 3.10)

__doc__ = '\nUV Sampler - Yüzey Örnekleyici\n==============================\n\nUV-Net yaklaşımı için parametrik yüzeylerden grid örneklemesi.\n\nHer yüzey için:\n- NxN grid oluştur\n- 3D koordinat (x, y, z)\n- Yüzey normali (nx, ny, nz)\n- Maske (trim bölgesi kontrolü)\n\nReferans: UV-Net (CVPR 2021)\nhttps://openaccess.thecvf.com/content/CVPR2021/papers/Jayaraman_UV-Net_Learning_From_Boundary_Representations_CVPR_2021_paper.pdf\n\nKullanım:\n    from src.uv_sampler import UVSampler\n    \n    sampler = UVSampler(shape, grid_size=32)\n    grids = sampler.sample_all_faces()\n'
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import numpy as np
# WARNING: Decompyle incomplete
