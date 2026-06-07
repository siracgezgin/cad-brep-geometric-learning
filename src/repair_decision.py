# Source Generated with Decompyle++
# File: repair_decision.cpython-310.pyc (Python 3.10)

'''
Onarım vs Hurda Karar Modülü
============================

Hatalı parçalar için "Onar" veya "Hurdaya Ayır" kararını
optimize eden karar ağacı modülü.

Karar Kriterleri:
- Onarım maliyeti vs Yeniden üretim maliyeti
- Hurda geri kazanım değeri
- İşçilik ve enerji giderleri
- Malzeme türü ve değeri
'''
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum
import math
from src.market_prices import MarketPriceProvider, MetalType, get_market_provider

class Decision(Enum):
    '''Karar sonucu.'''
    REPAIR = 'Onar'
    SCRAP = 'Hurdaya Ayır'
    UNCERTAIN = 'Değerlendirme Gerekli'


class DefectSeverity(Enum):
    '''Hata ciddiyeti.'''
    MINOR = 'Hafif'
    MODERATE = 'Orta'
    MAJOR = 'Ciddi'
    CRITICAL = 'Kritik'

@dataclass
class DefectInfo:
    '''Hata bilgisi.'''
    defect_type: str
    severity: DefectSeverity
    location: str
    size_mm: float
    depth_mm: Optional[float] = None


@dataclass
class RepairAnalysis:
    '''Onarım analiz sonucu.'''
    decision: Decision
    confidence: float
    repair_cost_try: float
    scrap_value_try: float
    reproduction_cost_try: float
    net_benefit_try: float
    repair_time_hours: float
    labor_cost_try: float
    energy_cost_try: float
    reasoning: List[str]
    risk_factors: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            'decision': self.decision.value,
            'confidence': round(self.confidence, 2),
            'repair_cost_try': round(self.repair_cost_try, 2),
            'scrap_value_try': round(self.scrap_value_try, 2),
            'reproduction_cost_try': round(self.reproduction_cost_try, 2),
            'net_benefit_try': round(self.net_benefit_try, 2),
            'repair_time_hours': round(self.repair_time_hours, 2),
            'reasoning': self.reasoning,
            'risk_factors': self.risk_factors,
        }

    def summary(self) -> str:
        if self.decision == Decision.REPAIR:
            return f'✅ ONAR | Net Tasarruf: ₺{self.net_benefit_try:.2f} | Güven: {self.confidence:.0%}'
        if self.decision == Decision.SCRAP:
            return f'❌ HURDAYA AYIR | Hurda Değeri: ₺{self.scrap_value_try:.2f}'
        return '⚠️ DEĞERLENDİRME GEREKLİ | Analiz yapılmalı'

class RepairDecisionEngine:
    '''
    Onarım karar motoru.
    
    Hatalı parça için optimal kararı hesaplar:
    - Onarım vs Hurda maliyet karşılaştırması
    - Malzeme değeri faktörü
    - Risk değerlendirmesi
    '''
    LABOR_RATES = {
        'welder': 250,
        'grinder': 180,
        'inspector': 200,
        'general': 150 }
    REPAIR_TIME_MATRIX = {
        DefectSeverity.CRITICAL: 4,
        DefectSeverity.MAJOR: 2,
        DefectSeverity.MODERATE: 0.75,
        DefectSeverity.MINOR: 0.25 }
    REPAIR_SUCCESS_RATE = {
        DefectSeverity.CRITICAL: 0.4,
        DefectSeverity.MAJOR: 0.7,
        DefectSeverity.MODERATE: 0.9,
        DefectSeverity.MINOR: 0.98 }
    
    def __init__(self = None, market_provider = None):
        '''
        Args:
            market_provider: Piyasa fiyatları sağlayıcısı
        '''
        if not market_provider:
            pass
        self.market = get_market_provider()

    
    def analyze(self, defect = None, part_weight_kg = None, metal_type = None, part_complexity = ('medium', 100), production_batch_size = ('defect', DefectInfo, 'part_weight_kg', float, 'metal_type', MetalType, 'part_complexity', str, 'production_batch_size', int, 'return', RepairAnalysis)):
        '''
        Onarım analizi yap.
        
        Args:
            defect: Hata bilgisi
            part_weight_kg: Parça ağırlığı (kg)
            metal_type: Metal tipi
            part_complexity: Parça karmaşıklığı
            production_batch_size: Üretim parti büyüklüğü
            
        Returns:
            RepairAnalysis sonucu
        '''
        reasoning = []
        risk_factors = []
        material_costs = self.market.calculate_material_cost(metal_type, part_weight_kg)
        reproduction_cost = material_costs['total_cost_try']
        complexity_factor = {
            'simple': 1,
            'medium': 1.5,
            'complex': 2.5 }.get(part_complexity, 1.5)
        reproduction_cost *= complexity_factor
        scrap_data = self.market.calculate_scrap_value(metal_type, part_weight_kg)
        scrap_value = scrap_data['scrap_value_try']
        repair_time = self.REPAIR_TIME_MATRIX.get(defect.severity, 1)
        if defect.defect_type == 'crack':
            labor_rate = self.LABOR_RATES['welder']
            reasoning.append('Çatlak onarımı kaynak gerektirir')
        elif defect.defect_type == 'surface':
            labor_rate = self.LABOR_RATES['grinder']
            reasoning.append('Yüzey hatası taşlama ile düzeltilebilir')
        else:
            labor_rate = self.LABOR_RATES['general']
        labor_cost = repair_time * labor_rate
        energy_cost = repair_time * self.market.ENERGY_PRICES['electricity_try_kwh'] * 5
        repair_cost = labor_cost + energy_cost
        success_rate = self.REPAIR_SUCCESS_RATE.get(defect.severity, 0.8)
        expected_repair_cost = repair_cost / success_rate
        if success_rate < 0.8:
            risk_factors.append(f'''Onarım başarı oranı düşük: {success_rate:.0%}''')
        net_cost_if_repair = expected_repair_cost
        net_cost_if_scrap = reproduction_cost - scrap_value
        net_benefit = net_cost_if_scrap - net_cost_if_repair
        if defect.severity == DefectSeverity.CRITICAL:
            decision = Decision.SCRAP
            confidence = 0.95
            reasoning.append('Kritik hata - yapısal bütünlük riski')
        elif net_benefit > repair_cost * 0.2:
            decision = Decision.REPAIR
            confidence = min(0.95, success_rate * (1 + net_benefit / reproduction_cost))
            reasoning.append(f'''Onarım ekonomik: ₺{net_benefit:.2f} tasarruf''')
        elif net_benefit < 0:
            decision = Decision.SCRAP
            confidence = 0.85
            reasoning.append('Onarım maliyeti, yeniden üretimden yüksek')
        else:
            decision = Decision.UNCERTAIN
            confidence = 0.5
            reasoning.append('Marjinal fayda - detaylı değerlendirme gerekli')
        if metal_type in (MetalType.COPPER, MetalType.BRASS):
            reasoning.append('Yüksek değerli metal - onarım öncelikli')
            if decision == Decision.UNCERTAIN:
                decision = Decision.REPAIR
                confidence = 0.7
        if part_weight_kg > 10:
            reasoning.append('Büyük parça - işlem maliyetleri yüksek')
        return RepairAnalysis(decision, confidence, repair_cost, scrap_value, reproduction_cost, net_benefit, repair_time, labor_cost, energy_cost, reasoning, risk_factors, **('decision', 'confidence', 'repair_cost_try', 'scrap_value_try', 'reproduction_cost_try', 'net_benefit_try', 'repair_time_hours', 'labor_cost_try', 'energy_cost_try', 'reasoning', 'risk_factors'))

    
    def batch_analyze(self = None, defects = None, default_weight_kg = None, default_metal = (1, MetalType.HRC)):
        '''
        Toplu hata analizi.
        
        Args:
            defects: Hata listesi
            default_weight_kg: Varsayılan parça ağırlığı
            default_metal: Varsayılan metal tipi
            
        Returns:
            Özet rapor
        '''
        results = {
            'repair_count': 0,
            'scrap_count': 0,
            'uncertain_count': 0,
            'total_repair_cost': 0,
            'total_scrap_value': 0,
            'total_potential_savings': 0,
            'analyses': [] }
        for defect_dict in defects:
            defect = DefectInfo(defect_dict.get('type', 'unknown'), DefectSeverity[defect_dict.get('severity', 'MODERATE').upper()], defect_dict.get('location', 'unknown'), defect_dict.get('size_mm', 1), **('defect_type', 'severity', 'location', 'size_mm'))
            analysis = self.analyze(defect, defect_dict.get('weight_kg', default_weight_kg), default_metal, **('defect', 'part_weight_kg', 'metal_type'))
            if analysis.decision == Decision.REPAIR:
                results['repair_count'] += 1
                results['total_repair_cost'] += analysis.repair_cost_try
                results['total_potential_savings'] += analysis.net_benefit_try
            elif analysis.decision == Decision.SCRAP:
                results['scrap_count'] += 1
                results['total_scrap_value'] += analysis.scrap_value_try
            else:
                results['uncertain_count'] += 1
            results['analyses'].append(analysis.to_dict())
        return results



def analyze_repair_decision(defect_type = None, severity = None, weight_kg = None, metal = ('HRC',)):
    '''
    Hızlı onarım karar analizi.
    
    Kullanım:
        result = analyze_repair_decision(
            defect_type="crack",
            severity="moderate",
            weight_kg=2.5,
            metal="HRC"
        )
        print(result.summary())
    '''
    engine = RepairDecisionEngine()
    defect = DefectInfo(defect_type, DefectSeverity[severity.upper()], 'unknown', 1, **('defect_type', 'severity', 'location', 'size_mm'))
    metal_type = MetalType[metal.upper()]
    return engine.analyze(defect, weight_kg, metal_type)

if __name__ == '__main__':
    print('RepairDecisionEngine modülü yüklendi.')
    print()
    engine = RepairDecisionEngine()
    test_cases = [
        {
            'type': 'crack',
            'severity': DefectSeverity.MINOR,
            'weight': 1,
            'metal': MetalType.HRC },
        {
            'type': 'crack',
            'severity': DefectSeverity.MAJOR,
            'weight': 5,
            'metal': MetalType.COPPER },
        {
            'type': 'surface',
            'severity': DefectSeverity.MODERATE,
            'weight': 2,
            'metal': MetalType.ALUMINUM }]
    print('=== Test Sonuçları ===')
    for tc in test_cases:
        defect = DefectInfo(tc['type'], tc['severity'], 'edge', 2, **('defect_type', 'severity', 'location', 'size_mm'))
        result = engine.analyze(defect, tc['weight'], tc['metal'])
        print(f'''\n{tc['metal'].value} - {tc['severity'].value} {tc['type']}:''')
        print(f'''  {result.summary()}''')
        print(f'''  Gerekçe: {', '.join(result.reasoning)}''')
return None
