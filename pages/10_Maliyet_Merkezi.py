"""
Maliyet ve Onarım Karar Merkezi
================================

Canlı piyasa fiyatları ile maliyet analizi ve
"Onar vs Hurdaya Ayır" karar desteği.
"""

import streamlit as st
import sys
import tempfile
import os
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

st.set_page_config(
    page_title="Maliyet Merkezi",
    page_icon="",
    layout="wide"
)

st.markdown("# Maliyet ve Onarım Karar Merkezi")
st.markdown("Canlı piyasa verileri ile maliyet analizi ve karar desteği")

# Import modüller
from src.market_prices import (
    MarketPriceProvider, MetalType, get_all_metal_prices
)
from src.repair_decision import (
    RepairDecisionEngine, DefectInfo, DefectSeverity, Decision
)
from src.cost_estimator import CostEstimator, Material, estimate_cost
from src.step_reader import read_cad_file

# Market provider
@st.cache_resource
def get_provider():
    return MarketPriceProvider(use_live_api=True)

provider = get_provider()

# Sidebar - Piyasa Verileri
st.sidebar.markdown("## Canlı Piyasa Verileri")

# Döviz kuru
usd_try = provider.get_exchange_rate("USD_TRY")
st.sidebar.metric("USD/TRY", f"₺{usd_try:.2f}")

st.sidebar.markdown("### Metal Fiyatları")
prices = provider.get_all_prices()

# En önemli 4 metali göster
key_metals = [MetalType.HRC, MetalType.STEEL_SCRAP, MetalType.ALUMINUM, MetalType.COPPER]
for metal in key_metals:
    price = prices[metal]
    st.sidebar.metric(
        metal.value,
        f"${price.price_usd_per_ton:.0f}/ton",
        f"{price.change_24h_percent:+.1f}%"
    )

st.sidebar.markdown("---")
st.sidebar.caption(f"Kaynak: {prices[MetalType.HRC].source}")

# Ana içerik - Tab'lar
tab1, tab2, tab3 = st.tabs([
    " Parça Maliyet Analizi",
    " Onar vs Hurdaya Ayır",
    " Piyasa Özeti"
])

# === TAB 1: Parça Maliyet Analizi ===
with tab1:
    st.markdown("### CAD Parça Maliyet Analizi")

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("#### Parça Bilgileri")

        # Manuel giriş veya dosya yükleme
        input_mode = st.radio("Giriş Modu", ["Manuel", "CAD Dosyası"])

        if input_mode == "Manuel":
            weight_kg = st.number_input("Ağırlık (kg)", 0.1, 100.0, 1.0, 0.1)

            metal_options = {m.value: m for m in MetalType}
            selected_metal_name = st.selectbox("Metal Tipi", list(metal_options.keys()))
            selected_metal = metal_options[selected_metal_name]

            complexity = st.select_slider(
                "Karmaşıklık",
                options=["simple", "medium", "complex"],
                value="medium",
                format_func=lambda x: {"simple": "Basit", "medium": "Orta", "complex": "Karmaşık"}[x]
            )

            batch_size = st.number_input("Parti Büyüklüğü", 1, 10000, 100)

        else:
            uploaded = st.file_uploader("CAD Dosyası", type=['step', 'stp', 'iges', 'igs'])

            if uploaded:
                ext = Path(uploaded.name).suffix.lower()
                with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
                    tmp.write(uploaded.getvalue())
                    tmp_path = tmp.name

                try:
                    shape = read_cad_file(tmp_path)
                    cost_result = estimate_cost(shape, Material.STEEL)
                    weight_kg = cost_result.weight_kg
                    st.success(f" Ağırlık: {weight_kg:.3f} kg")
                finally:
                    os.unlink(tmp_path)
            else:
                weight_kg = 1.0

            metal_options = {m.value: m for m in MetalType}
            selected_metal_name = st.selectbox("Metal Tipi", list(metal_options.keys()), key="metal2")
            selected_metal = metal_options[selected_metal_name]
            complexity = "medium"
            batch_size = 100

    with col2:
        if st.button(" Maliyet Hesapla", type="primary", key="calc_cost"):
            st.markdown("#### Maliyet Analizi Sonuçları")

            # Malzeme maliyeti
            material_cost = provider.calculate_material_cost(
                selected_metal, weight_kg,
                include_energy=True
            )

            # Hurda değeri
            scrap_data = provider.calculate_scrap_value(selected_metal, weight_kg)

            # Sonuçları göster
            col_a, col_b, col_c = st.columns(3)

            with col_a:
                st.metric(
                    " Malzeme Maliyeti",
                    f"₺{material_cost['material_cost_try']:.2f}",
                    f"${material_cost['material_cost_usd']:.2f}"
                )

            with col_b:
                st.metric(
                    " Enerji Maliyeti",
                    f"₺{material_cost['energy_cost_try']:.2f}"
                )

            with col_c:
                st.metric(
                    " Toplam Maliyet",
                    f"₺{material_cost['total_cost_try']:.2f}"
                )

            st.markdown("---")

            col_d, col_e = st.columns(2)

            with col_d:
                st.markdown("** Detaylı Maliyet**")
                details = {
                    "Ağırlık": f"{weight_kg:.3f} kg",
                    "Birim Fiyat": f"₺{material_cost['price_per_kg_try']:.2f}/kg",
                    "Malzeme": f"₺{material_cost['material_cost_try']:.2f}",
                    "Enerji": f"₺{material_cost['energy_cost_try']:.2f}",
                    "Toplam": f"₺{material_cost['total_cost_try']:.2f}"
                }
                df = pd.DataFrame(list(details.items()), columns=["Kalem", "Değer"])
                st.dataframe(df, hide_index=True, use_container_width=True)

            with col_e:
                st.markdown("** Hurda Değeri**")
                scrap_details = {
                    "Hurda Fiyatı": f"₺{scrap_data['scrap_price_per_kg_try']:.2f}/kg",
                    "Geri Kazanım": f"{scrap_data['recovery_rate']:.0%}",
                    "Efektif Ağırlık": f"{scrap_data['effective_weight_kg']:.3f} kg",
                    "Hurda Değeri": f"₺{scrap_data['scrap_value_try']:.2f}"
                }
                df2 = pd.DataFrame(list(scrap_details.items()), columns=["Kalem", "Değer"])
                st.dataframe(df2, hide_index=True, use_container_width=True)

            # Parti maliyet
            st.markdown("---")
            st.markdown("** Parti Maliyet Analizi**")

            batch_total = material_cost['total_cost_try'] * batch_size
            batch_scrap_loss = (material_cost['total_cost_try'] - scrap_data['scrap_value_try']) * batch_size * 0.05  # %5 hurda varsayımı

            col_f, col_g, col_h = st.columns(3)
            with col_f:
                st.metric("Parti Toplam", f"₺{batch_total:,.2f}")
            with col_g:
                st.metric("Tahmini Hurda Kaybı (%5)", f"₺{batch_scrap_loss:,.2f}")
            with col_h:
                st.metric("Net Parti Maliyeti", f"₺{batch_total + batch_scrap_loss:,.2f}")

# === TAB 2: Onar vs Hurdaya Ayır ===
with tab2:
    st.markdown("### Onar vs Hurdaya Ayır Karar Sistemi")

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("#### Hata Bilgileri")

        defect_type = st.selectbox(
            "Hata Tipi",
            ["crack", "deviation", "surface", "deformation"],
            format_func=lambda x: {
                "crack": " Çatlak",
                "deviation": "🟡 Sapma",
                "surface": "🟢 Yüzey Hatası",
                "deformation": "🟠 Deformasyon"
            }[x]
        )

        severity = st.select_slider(
            "Hata Ciddiyeti",
            options=["MINOR", "MODERATE", "MAJOR", "CRITICAL"],
            value="MODERATE",
            format_func=lambda x: {
                "MINOR": "Hafif",
                "MODERATE": "Orta",
                "MAJOR": "Ciddi",
                "CRITICAL": "Kritik"
            }[x]
        )

        defect_size = st.number_input("Hata Boyutu (mm)", 0.1, 50.0, 2.0, 0.1)

        st.markdown("---")
        st.markdown("#### Parça Bilgileri")

        part_weight = st.number_input("Parça Ağırlığı (kg)", 0.1, 100.0, 2.0, 0.1, key="repair_weight")

        metal_for_repair = st.selectbox(
            "Metal Tipi",
            [m for m in MetalType],
            format_func=lambda x: x.value,
            key="repair_metal"
        )

        part_complexity = st.select_slider(
            "Parça Karmaşıklığı",
            options=["simple", "medium", "complex"],
            value="medium",
            format_func=lambda x: {"simple": "Basit", "medium": "Orta", "complex": "Karmaşık"}[x],
            key="repair_complexity"
        )

    with col2:
        if st.button(" Karar Analizi Yap", type="primary"):
            engine = RepairDecisionEngine(provider)

            defect = DefectInfo(
                defect_type=defect_type,
                severity=DefectSeverity[severity],
                location="unknown",
                size_mm=defect_size
            )

            result = engine.analyze(
                defect=defect,
                part_weight_kg=part_weight,
                metal_type=metal_for_repair,
                part_complexity=part_complexity
            )

            # Karar göstergesi
            if result.decision == Decision.REPAIR:
                st.success(f"## ONAR")
                st.balloons()
            elif result.decision == Decision.SCRAP:
                st.error(f"## HURDAYA AYIR")
            else:
                st.warning(f"## DEĞERLENDİRME GEREKLİ")

            st.metric("Güven Seviyesi", f"{result.confidence:.0%}")

            # Maliyet karşılaştırması
            st.markdown("---")
            st.markdown("### Maliyet Karşılaştırması")

            col_a, col_b, col_c = st.columns(3)

            with col_a:
                st.metric(
                    " Onarım Maliyeti",
                    f"₺{result.repair_cost_try:.2f}",
                    f"{result.repair_time_hours:.1f} saat"
                )

            with col_b:
                st.metric(
                    " Yeniden Üretim",
                    f"₺{result.reproduction_cost_try:.2f}"
                )

            with col_c:
                st.metric(
                    " Hurda Değeri",
                    f"₺{result.scrap_value_try:.2f}"
                )

            # Net fayda
            if result.net_benefit_try > 0:
                st.success(f"**Net Tasarruf (Onarırsan):** ₺{result.net_benefit_try:.2f}")
            else:
                st.error(f"**Net Kayıp (Onarırsan):** ₺{abs(result.net_benefit_try):.2f}")

            # Gerekçeler
            st.markdown("---")

            col_d, col_e = st.columns(2)

            with col_d:
                st.markdown("### Karar Gerekçeleri")
                for reason in result.reasoning:
                    st.write(f"• {reason}")

            with col_e:
                if result.risk_factors:
                    st.markdown("### Risk Faktörleri")
                    for risk in result.risk_factors:
                        st.warning(risk)

            # Maliyet detayları
            with st.expander(" Detaylı Maliyet Dağılımı"):
                cost_breakdown = {
                    "İşçilik": result.labor_cost_try,
                    "Enerji": result.energy_cost_try,
                    "Toplam Onarım": result.repair_cost_try
                }
                df = pd.DataFrame(list(cost_breakdown.items()), columns=["Kalem", "Tutar (₺)"])
                st.bar_chart(df.set_index("Kalem"))

# === TAB 3: Piyasa Özeti ===
with tab3:
    st.markdown("### Güncel Piyasa Özeti")

    # Tüm fiyatları tablo olarak göster
    price_data = []
    for metal, price in prices.items():
        price_data.append({
            "Metal": metal.value,
            "USD/Ton": f"${price.price_usd_per_ton:,.0f}",
            "TL/kg": f"₺{price.price_try_per_kg:.2f}",
            "24h Değişim": f"{price.change_24h_percent:+.1f}%",
            "Kaynak": price.source
        })

    df = pd.DataFrame(price_data)
    st.dataframe(df, hide_index=True, use_container_width=True)

    # Enerji fiyatları
    st.markdown("---")
    st.markdown("### Enerji Fiyatları")

    energy = provider.get_energy_costs()

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Elektrik (Sanayi)", f"₺{energy['electricity_try_kwh']:.2f}/kWh")
    with col2:
        st.metric("Doğalgaz", f"₺{energy['natural_gas_try_m3']:.2f}/m³")
    with col3:
        st.metric("Elektrik (USD)", f"${energy['electricity_usd_kwh']:.3f}/kWh")

    # Simülasyon
    st.markdown("---")
    st.markdown("### Fiyat Simülasyonu")

    st.markdown("Hammadde fiyatları değişirse maliyetler nasıl etkilenir?")

    price_change = st.slider(
        "Fiyat Değişimi (%)",
        min_value=-30,
        max_value=30,
        value=0,
        step=5
    )

    if price_change != 0:
        base_price = prices[MetalType.HRC].price_usd_per_ton
        new_price = base_price * (1 + price_change / 100)

        st.info(f"""
        **HRC Fiyat Simülasyonu:**
        - Mevcut: ${base_price:.0f}/ton
        - Yeni: ${new_price:.0f}/ton ({price_change:+}%)

        **1 ton parça üretimi etkisi:**
        - Maliyet farkı: ${new_price - base_price:.0f}
        - %5 hurda kaybı etkisi: ${(new_price - base_price) * 0.05:.0f}
        """)

st.markdown("---")
st.caption(" Maliyet Merkezi - Canlı piyasa verileri ve onarım karar desteği | Veriler yedek kaynaklardan alınmaktadır")
