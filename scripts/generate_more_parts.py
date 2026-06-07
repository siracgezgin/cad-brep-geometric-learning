"""
Daha Fazla Örnek Parça Oluştur
==============================

Farklı geometri tiplerini içeren ek STEP dosyaları oluşturur.
"""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from OCC.Core.BRepPrimAPI import (
    BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder,
    BRepPrimAPI_MakeSphere, BRepPrimAPI_MakeCone,
    BRepPrimAPI_MakeTorus, BRepPrimAPI_MakeWedge
    )
from OCC.Core.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCC.Core.gp import gp_Pnt, gp_Vec, gp_Dir, gp_Ax2
from OCC.Core.STEPControl import STEPControl_Writer, STEPControl_AsIs
from OCC.Core.IFSelect import IFSelect_RetDone
import random


def save_step(shape, filename: str, output_dir: Path):
    """STEP dosyası olarak kaydet."""
    writer = STEPControl_Writer()
    writer.Transfer(shape, STEPControl_AsIs)
    filepath = output_dir / filename
    status = writer.Write(str(filepath))
    if status == IFSelect_RetDone:
        print(f" {filename}")
        return True
    else:
        print(f" {filename} - Kayıt başarısız")
        return False


        def make_torus(R: float, r: float):
            """Torus oluştur (simit şekli)."""
            return BRepPrimAPI_MakeTorus(R, r).Shape()


            def make_wedge(dx: float, dy: float, dz: float, xmin: float, zmin: float, xmax: float, zmax: float):
                """Kama şekli oluştur."""
                return BRepPrimAPI_MakeWedge(dx, dy, dz, xmin, zmin, xmax, zmax).Shape()


                def make_hollow_cylinder(outer_r: float, inner_r: float, height: float):
                    """İçi boş silindir (boru) oluştur."""
                    outer = BRepPrimAPI_MakeCylinder(outer_r, height).Shape()
                    inner = BRepPrimAPI_MakeCylinder(inner_r, height + 1).Shape()
                    return BRepAlgoAPI_Cut(outer, inner).Shape()


                    def make_cylinder_with_hole(radius: float, height: float, hole_radius: float):
                        """Ortasından delik geçirilmiş silindir."""
                        cyl = BRepPrimAPI_MakeCylinder(radius, height).Shape()
                        hole = BRepPrimAPI_MakeCylinder(hole_radius, height + 1).Shape()
                        return BRepAlgoAPI_Cut(cyl, hole).Shape()


                        def make_stacked_cylinders(r1: float, h1: float, r2: float, h2: float):
                            """Üst üste iki silindir."""
                            ax1 = gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1))
                            ax2 = gp_Ax2(gp_Pnt(0, 0, h1), gp_Dir(0, 0, 1))
                            cyl1 = BRepPrimAPI_MakeCylinder(ax1, r1, h1).Shape()
                            cyl2 = BRepPrimAPI_MakeCylinder(ax2, r2, h2).Shape()
                            return BRepAlgoAPI_Fuse(cyl1, cyl2).Shape()


                            def make_l_bracket(size: float, thickness: float):
                                """L şeklinde braket."""
                                box1 = BRepPrimAPI_MakeBox(gp_Pnt(0, 0, 0), size, thickness, size).Shape()
                                box2 = BRepPrimAPI_MakeBox(gp_Pnt(0, 0, 0), thickness, size, size).Shape()
                                return BRepAlgoAPI_Fuse(box1, box2).Shape()


                                def main():
                                    output_dir = PROJECT_ROOT / "data" / "training"
                                    output_dir.mkdir(parents=True, exist_ok=True)

                                    print("Ek STEP dosyaları oluşturuluyor...\n")

                                    # Torus örnekleri
                                    print("=== Torus ===")
                                    for i in range(1, 6):
                                        R = random.uniform(20, 40)
                                        r = random.uniform(5, 15)
                                        shape = make_torus(R, r)
                                        save_step(shape, f"torus_{i}.step", output_dir)

                                        # Boru (hollow cylinder) örnekleri
                                        print("\n=== Boru (Hollow Cylinder) ===")
                                        for i in range(1, 6):
                                            outer_r = random.uniform(15, 30)
                                            inner_r = outer_r * random.uniform(0.5, 0.8)
                                            height = random.uniform(20, 60)
                                            shape = make_hollow_cylinder(outer_r, inner_r, height)
                                            save_step(shape, f"pipe_{i}.step", output_dir)

                                            # Kama örnekleri
                                            print("\n=== Kama (Wedge) ===")
                                            for i in range(1, 6):
                                                dx = random.uniform(30, 60)
                                                dy = random.uniform(20, 40)
                                                dz = random.uniform(30, 60)
                                                xmin = random.uniform(5, 15)
                                                zmin = random.uniform(5, 15)
                                                xmax = dx - random.uniform(5, 15)
                                                zmax = dz - random.uniform(5, 15)
                                                shape = make_wedge(dx, dy, dz, xmin, zmin, xmax, zmax)
                                                save_step(shape, f"wedge_{i}.step", output_dir)

                                                # Delikli silindir
                                                print("\n=== Delikli Silindir ===")
                                                for i in range(1, 6):
                                                    r = random.uniform(15, 30)
                                                    h = random.uniform(20, 50)
                                                    hole_r = r * random.uniform(0.2, 0.4)
                                                    shape = make_cylinder_with_hole(r, h, hole_r)
                                                    save_step(shape, f"cylinder_with_hole_{i}.step", output_dir)

                                                    # Kademeli silindir
                                                    print("\n=== Kademeli Silindir (Stepped) ===")
                                                    for i in range(1, 6):
                                                        r1 = random.uniform(20, 35)
                                                        h1 = random.uniform(15, 30)
                                                        r2 = r1 * random.uniform(0.5, 0.8)
                                                        h2 = random.uniform(15, 30)
                                                        shape = make_stacked_cylinders(r1, h1, r2, h2)
                                                        save_step(shape, f"stepped_cylinder_{i}.step", output_dir)

                                                        # L Braket
                                                        print("\n=== L Braket ===")
                                                        for i in range(1, 6):
                                                            size = random.uniform(30, 60)
                                                            thickness = random.uniform(5, 15)
                                                            shape = make_l_bracket(size, thickness)
                                                            save_step(shape, f"l_bracket_{i}.step", output_dir)

                                                            print("\n" + "="*50)
                                                            print(f"Toplam oluşturulan dosya: 30 (6 kategori x 5 dosya)")
                                                            print(f"Konum: {output_dir}")


                                                            if __name__ == "__main__":
                                                                main()
