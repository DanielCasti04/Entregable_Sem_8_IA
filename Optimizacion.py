"""
Advanced Transport Optimization Engine for Bogotá
"""

import json
import logging
from datetime import datetime
from typing import Dict, List, Tuple
from dataclasses import dataclass
from enum import Enum

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Priority(Enum):
    """Priority levels for optimization recommendations"""
    CRITICAL = "Crítico"
    HIGH = "Alto"
    MEDIUM = "Medio"
    LOW = "Bajo"

class OptimizationType(Enum):
    """Types of optimization interventions"""
    FREQUENCY = "Aumentar Frecuencia"
    INFRASTRUCTURE = "Mejorar Infraestructura"
    ROUTES = "Optimizar Rutas"
    TECHNOLOGY = "Implementar Tecnología"
    MAINTENANCE = "Mantenimiento"
    CAPACITY = "Aumentar Capacidad"

@dataclass
class OptimizationRecommendation:
    """Structured recommendation for transport improvements"""
    location: str
    priority: Priority
    optimization_type: OptimizationType
    description: str
    metrics: Dict
    estimated_impact: str
    estimated_cost: str
    timeframe: str

class TransportOptimizationEngine:
    """Advanced engine for generating transport optimization recommendations"""
    
    def __init__(self):
        self.location_profiles = self._load_location_profiles()
        self.optimization_rules = self._define_optimization_rules()
    
    def _load_location_profiles(self) -> Dict:
        """Load known characteristics of Bogotá locations"""
        return {
            'suba': {
                'type': 'residential_dense',
                'population': 'high',
                'current_transport': ['sitp', 'transmilenio'],
                'main_corridors': ['av_suba', 'calle_170']
            },
            'chapinero': {
                'type': 'mixed_commercial',
                'population': 'medium',
                'current_transport': ['transmilenio', 'sitp', 'taxi'],
                'main_corridors': ['carrera_7', 'carrera_15']
            },
            'centro': {
                'type': 'commercial_historic',
                'population': 'very_high',
                'current_transport': ['transmilenio', 'sitp', 'walking'],
                'main_corridors': ['carrera_10', 'calle_19']
            },
            'fontibón': {
                'type': 'mixed_industrial',
                'population': 'medium',
                'current_transport': ['sitp', 'portal_eldorado'],
                'main_corridors': ['av_centenario', 'calle_13']
            },
            'kennedy': {
                'type': 'residential_dense',
                'population': 'very_high',
                'current_transport': ['transmilenio', 'sitp'],
                'main_corridors': ['av_boyaca', 'calle_6']
            },
            'usaquén': {
                'type': 'residential_commercial',
                'population': 'medium',
                'current_transport': ['sitp', 'cycling'],
                'main_corridors': ['carrera_7', 'calle_116']
            }
        }
    
    def _define_optimization_rules(self) -> Dict:
        """Define rules for generating optimization recommendations"""
        return {
            'critical_threshold': 0.8,  # 80% problem ratio
            'high_threshold': 0.6,      # 60% problem ratio
            'medium_threshold': 0.4,    # 40% problem ratio
            'minimum_mentions': 5,      # Minimum mentions to consider
            
            'optimization_strategies': {
                'very_high_problems': {
                    'type': OptimizationType.INFRASTRUCTURE,
                    'priority': Priority.CRITICAL,
                    'actions': ['Corredor exclusivo', 'Estación adicional', 'Semáforos inteligentes']
                },
                'high_problems': {
                    'type': OptimizationType.FREQUENCY,
                    'priority': Priority.HIGH,
                    'actions': ['Aumentar frecuencia', 'Rutas expresas', 'Buses articulados']
                },
                'medium_problems': {
                    'type': OptimizationType.ROUTES,
                    'priority': Priority.MEDIUM,
                    'actions': ['Optimizar rutas', 'Paraderos adicionales', 'Información en tiempo real']
                },
                'low_problems': {
                    'type': OptimizationType.MAINTENANCE,
                    'priority': Priority.LOW,
                    'actions': ['Mantenimiento preventivo', 'Mejora señalización', 'Limpieza paraderos']
                }
            }
        }
    
    def generate_comprehensive_optimizations(self, analysis_data: Dict) -> List[OptimizationRecommendation]:
        """
        Generate comprehensive optimization recommendations
        
        Args:
            analysis_data: Results from TransportDataAnalyzer
            
        Returns:
            List of optimization recommendations
        """
        recommendations = []
        
        # Extract relevant data
        locations = analysis_data.get('locations', {})
        sentiment_by_location = analysis_data.get('sentiment_by_location', {})
        problem_areas = analysis_data.get('problem_areas', [])
        transport_modes = analysis_data.get('transport_modes', {})
        temporal_patterns = analysis_data.get('temporal_patterns', {})
        
        # Generate location-based recommendations
        for location, mention_count in locations.items():
            if mention_count >= self.optimization_rules['minimum_mentions']:
                recommendation = self._generate_location_recommendation(
                    location, mention_count, sentiment_by_location, problem_areas, temporal_patterns
                )
                if recommendation:
                    recommendations.append(recommendation)
        
        # Generate mode-specific recommendations
        mode_recommendations = self._generate_mode_recommendations(transport_modes, locations)
        recommendations.extend(mode_recommendations)
        
        # Generate temporal recommendations
        temporal_recommendations = self._generate_temporal_recommendations(temporal_patterns, locations)
        recommendations.extend(temporal_recommendations)
        
        # Sort by priority and impact
        recommendations.sort(key=lambda x: (x.priority.value, -x.metrics.get('problem_ratio', 0)))
        
        return recommendations
    
    def _generate_location_recommendation(self, location: str, mention_count: int, 
                                        sentiment_data: Dict, problem_areas: List, 
                                        temporal_patterns: Dict) -> OptimizationRecommendation:
        """Generate recommendation for a specific location"""
        
        # Find problem data for this location
        location_problem = next((area for area in problem_areas if area['location'] == location), None)
        
        if not location_problem:
            return None
        
        problem_ratio = location_problem['problem_ratio']
        total_mentions = location_problem['total_mentions']
        
        # Determine priority and optimization type
        priority, opt_type, strategy = self._determine_optimization_strategy(problem_ratio)
        
        # Get location profile
        profile = self.location_profiles.get(location, {})
        location_type = profile.get('type', 'unknown')
        current_transport = profile.get('current_transport', [])
        
        # Generate specific recommendation
        description = self._generate_specific_description(
            location, opt_type, strategy, location_type, current_transport, problem_ratio
        )
        
        # Calculate metrics
        metrics = {
            'mention_count': mention_count,
            'problem_ratio': problem_ratio,
            'total_mentions': total_mentions,
            'problem_mentions': location_problem['problem_mentions']
        }
        
        # Estimate impact and cost
        impact = self._estimate_impact(problem_ratio, mention_count, location_type)
        cost = self._estimate_cost(opt_type, location_type)
        timeframe = self._estimate_timeframe(opt_type)
        
        return OptimizationRecommendation(
            location=location.title(),
            priority=priority,
            optimization_type=opt_type,
            description=description,
            metrics=metrics,
            estimated_impact=impact,
            estimated_cost=cost,
            timeframe=timeframe
        )
    
    def _determine_optimization_strategy(self, problem_ratio: float) -> Tuple[Priority, OptimizationType, Dict]:
        """Determine optimization strategy based on problem severity"""
        rules = self.optimization_rules
        
        if problem_ratio >= rules['critical_threshold']:
            strategy = rules['optimization_strategies']['very_high_problems']
            return Priority.CRITICAL, strategy['type'], strategy
        elif problem_ratio >= rules['high_threshold']:
            strategy = rules['optimization_strategies']['high_problems']
            return Priority.HIGH, strategy['type'], strategy
        elif problem_ratio >= rules['medium_threshold']:
            strategy = rules['optimization_strategies']['medium_problems']
            return Priority.MEDIUM, strategy['type'], strategy
        else:
            strategy = rules['optimization_strategies']['low_problems']
            return Priority.LOW, strategy['type'], strategy
    
    def _generate_specific_description(self, location: str, opt_type: OptimizationType, 
                                     strategy: Dict, location_type: str, 
                                     current_transport: List, problem_ratio: float) -> str:
        """Generate specific, actionable recommendation description"""
        
        base_actions = strategy.get('actions', [])
        
        if opt_type == OptimizationType.INFRASTRUCTURE:
            if 'transmilenio' not in current_transport:
                return f"Implementar corredor de TransMilenio en {location.title()} con estaciones estratégicas para reducir los problemas de movilidad ({problem_ratio*100:.1f}% de menciones negativas)"
            else:
                return f"Construir infraestructura complementaria en {location.title()}: puentes peatonales, ciclorrutas y mejores paraderos"
        
        elif opt_type == OptimizationType.FREQUENCY:
            if location_type == 'residential_dense':
                return f"Aumentar frecuencia de buses SITP en {location.title()} durante horas pico (cada 3-5 minutos) y implementar buses express"
            else:
                return f"Optimizar frecuencia y capacidad de transporte en {location.title()} según demanda identificada en redes sociales"
        
        elif opt_type == OptimizationType.ROUTES:
            return f"Rediseñar rutas alimentadoras en {location.title()} para mejorar conectividad y reducir tiempos de viaje"
        
        elif opt_type == OptimizationType.TECHNOLOGY:
            return f"Implementar sistema de información en tiempo real y app móvil para {location.title()}"
        
        else:  # MAINTENANCE
            return f"Programa de mantenimiento preventivo y mejora de paraderos en {location.title()}"
    
    def _generate_mode_recommendations(self, transport_modes: Dict, locations: Dict) -> List[OptimizationRecommendation]:
        """Generate recommendations based on transport mode usage"""
        recommendations = []
        
        # TransMilenio specific recommendations
        if transport_modes.get('transmilenio', 0) > 20:
            rec = OptimizationRecommendation(
                location="Sistema TransMilenio",
                priority=Priority.HIGH,
                optimization_type=OptimizationType.TECHNOLOGY,
                description="Implementar sistema predictivo de demanda y algoritmos de optimización de frecuencias basados en análisis de redes sociales",
                metrics={'mentions': transport_modes.get('transmilenio', 0)},
                estimated_impact="Reducción del 25% en tiempos de espera",
                estimated_cost="$2-5 millones USD",
                timeframe="6-12 meses"
            )
            recommendations.append(rec)
        
        # SITP recommendations
        if transport_modes.get('sitp', 0) > 15:
            rec = OptimizationRecommendation(
                location="Sistema SITP",
                priority=Priority.MEDIUM,
                optimization_type=OptimizationType.ROUTES,
                description="Optimizar rutas SITP basado en patrones de quejas en redes sociales y implementar buses de mayor capacidad",
                metrics={'mentions': transport_modes.get('sitp', 0)},
                estimated_impact="Mejora del 30% en satisfacción del usuario",
                estimated_cost="$1-3 millones USD",
                timeframe="3-6 meses"
            )
            recommendations.append(rec)
        
        return recommendations
    
    def _generate_temporal_recommendations(self, temporal_patterns: Dict, locations: Dict) -> List[OptimizationRecommendation]:
        """Generate recommendations based on temporal patterns"""
        recommendations = []
        
        hourly_dist = temporal_patterns.get('hourly_distribution', {})
        
        # Identify peak hours
        if hourly_dist:
            peak_hours = sorted(hourly_dist.items(), key=lambda x: x[1], reverse=True)[:3]
            peak_hour_nums = [hour for hour, count in peak_hours]
            
            if peak_hour_nums:
                rec = OptimizationRecommendation(
                    location="Sistema General",
                    priority=Priority.HIGH,
                    optimization_type=OptimizationType.FREQUENCY,
                    description=f"Implementar horarios de frecuencia dinámica durante horas pico identificadas ({', '.join(map(str, peak_hour_nums))}h) basado en análisis de redes sociales",
                    metrics={'peak_hours': peak_hour_nums, 'peak_mentions': sum(count for _, count in peak_hours)},
                    estimated_impact="Reducción del 20% en quejas durante horas pico",
                    estimated_cost="$500K - $1M USD",
                    timeframe="2-4 meses"
                )
                recommendations.append(rec)
        
        return recommendations
    
    def _estimate_impact(self, problem_ratio: float, mention_count: int, location_type: str) -> str:
        """Estimate the potential impact of optimization"""
        if problem_ratio >= 0.8:
            return f"Reducción esperada del 40-60% en quejas (afecta ~{mention_count * 100} usuarios estimados)"
        elif problem_ratio >= 0.6:
            return f"Reducción esperada del 25-40% en quejas (afecta ~{mention_count * 50} usuarios estimados)"
        elif problem_ratio >= 0.4:
            return f"Reducción esperada del 15-25% en quejas (afecta ~{mention_count * 25} usuarios estimados)"
        else:
            return f"Mejora incremental del 10-15% en satisfacción del usuario"
    
    def _estimate_cost(self, opt_type: OptimizationType) -> str:
        """Estimate implementation cost"""
        cost_ranges = {
            OptimizationType.INFRASTRUCTURE: "$5-20 millones USD",
            OptimizationType.FREQUENCY: "$500K-2 millones USD",
            OptimizationType.ROUTES: "$200K-1 millón USD",
            OptimizationType.TECHNOLOGY: "$300K-1.5 millones USD",
            OptimizationType.MAINTENANCE: "$100K-500K USD",
            OptimizationType.CAPACITY: "$1-5 millones USD"
        }
        return cost_ranges.get(opt_type, "Costo por determinar")
    
    def _estimate_timeframe(self, opt_type: OptimizationType) -> str:
        """Estimate implementation timeframe"""
        timeframes = {
            OptimizationType.INFRASTRUCTURE: "18-36 meses",
            OptimizationType.FREQUENCY: "1-3 meses",
            OptimizationType.ROUTES: "2-6 meses",
            OptimizationType.TECHNOLOGY: "6-12 meses",
            OptimizationType.MAINTENANCE: "1-2 meses",
            OptimizationType.CAPACITY: "6-18 meses"
        }
        return timeframes.get(opt_type, "Tiempo por determinar")
    
    def generate_optimization_report(self, analysis_data: Dict) -> Dict:
        """Generate comprehensive optimization report"""
        
        recommendations = self.generate_comprehensive_optimizations(analysis_data)
        
        # Categorize by priority
        critical_recs = [r for r in recommendations if r.priority == Priority.CRITICAL]
        high_recs = [r for r in recommendations if r.priority == Priority.HIGH]
        medium_recs = [r for r in recommendations if r.priority == Priority.MEDIUM]
        low_recs = [r for r in recommendations if r.priority == Priority.LOW]
        
        # Calculate total estimated costs
        total_cost_estimate = self._calculate_total_costs(recommendations)
        
        # Generate executive summary
        executive_summary = self._generate_executive_summary(
            recommendations, analysis_data, total_cost_estimate
        )
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'executive_summary': executive_summary,
            'recommendations_by_priority': {
                'critical': [self._recommendation_to_dict(r) for r in critical_recs],
                'high': [self._recommendation_to_dict(r) for r in high_recs],
                'medium': [self._recommendation_to_dict(r) for r in medium_recs],
                'low': [self._recommendation_to_dict(r) for r in low_recs]
            },
            'total_recommendations': len(recommendations),
            'estimated_total_cost': total_cost_estimate,
            'implementation_roadmap': self._generate_implementation_roadmap(recommendations)
        }
        
        return report
    
    def _calculate_total_costs(self, recommendations: List[OptimizationRecommendation]) -> str:
        """Calculate rough total cost estimate"""
        # This is a simplified calculation
        cost_map = {
            Priority.CRITICAL: 15_000_000,  # $15M average
            Priority.HIGH: 3_000_000,       # $3M average
            Priority.MEDIUM: 800_000,       # $800K average
            Priority.LOW: 200_000           # $200K average
        }
        
        total = sum(cost_map.get(rec.priority, 0) for rec in recommendations)
        return f"${total:,.0f} USD (estimado)"
    
    def _generate_executive_summary(self, recommendations: List, analysis_data: Dict, total_cost: str) -> str:
        """Generate executive summary of recommendations"""
        critical_count = sum(1 for r in recommendations if r.priority == Priority.CRITICAL)
        high_count = sum(1 for r in recommendations if r.priority == Priority.HIGH)
        
        summary_stats = analysis_data.get('summary_stats', {})
        problem_rate = summary_stats.get('problem_rate', 0)
        
        summary = f"""
        RESUMEN EJECUTIVO - OPTIMIZACIONES TRANSPORTE PÚBLICO BOGOTÁ
        
        Basado en el análisis de {summary_stats.get('total_tweets', 0)} tweets, se identificaron {len(recommendations)} 
        oportunidades de optimización con una tasa de problemas del {problem_rate}%.
        
        PRIORIDADES:
        - {critical_count} intervenciones CRÍTICAS requieren acción inmediata
        - {high_count} intervenciones de ALTA prioridad para implementar en 6 meses
        
        INVERSIÓN ESTIMADA: {total_cost}
        
        IMPACTO ESPERADO: Reducción del 30-50% en quejas de usuarios y mejora significativa 
        en los tiempos de viaje durante las próximas implementaciones.
        """
        
        return summary.strip()
    
    def _generate_implementation_roadmap(self, recommendations: List) -> Dict:
        """Generate implementation roadmap"""
        roadmap = {
            'phase_1_immediate': [],  # 0-3 months
            'phase_2_short_term': [], # 3-12 months  
            'phase_3_medium_term': [], # 1-2 years
            'phase_4_long_term': []   # 2+ years
        }
        
        for rec in recommendations:
            timeframe = rec.timeframe
            
            if 'meses' in timeframe:
                months = int(timeframe.split('-')[0])
                if months <= 3:
                    roadmap['phase_1_immediate'].append(rec.location)
                elif months <= 12:
                    roadmap['phase_2_short_term'].append(rec.location)
                else:
                    roadmap['phase_3_medium_term'].append(rec.location)
            else:
                roadmap['phase_4_long_term'].append(rec.location)
        
        return roadmap
    
    def _recommendation_to_dict(self, rec: OptimizationRecommendation) -> Dict:
        """Convert recommendation object to dictionary"""
        return {
            'location': rec.location,
            'priority': rec.priority.value,
            'type': rec.optimization_type.value,
            'description': rec.description,
            'metrics': rec.metrics,
            'estimated_impact': rec.estimated_impact,
            'estimated_cost': rec.estimated_cost,
            'timeframe': rec.timeframe
        }
    
    def save_optimization_report(self, report: Dict, filename: str = None) -> str:
        """Save optimization report to file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"transport_optimization_report_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)
            logger.info(f"Optimization report saved to {filename}")
            return filename
        except Exception as e:
            logger.error(f"Error saving report: {e}")
            return ""

def display_optimization_report(report: Dict):
    """Display optimization report in formatted way"""
    print("=" * 80)
    print("REPORTE DE OPTIMIZACIONES - TRANSPORTE PÚBLICO BOGOTÁ")
    print("=" * 80)
    
    # Executive summary
    print(report['executive_summary'])
    print("\n" + "="*80)
    
    # Recommendations by priority
    priorities = ['critical', 'high', 'medium', 'low']
    priority_names = ['CRÍTICAS', 'ALTAS', 'MEDIAS', 'BAJAS']
    
    for priority, name in zip(priorities, priority_names):
        recs = report['recommendations_by_priority'].get(priority, [])
        if recs:
            print(f"\nRECOMENDACIONES {name} ({len(recs)}):")
            print("-" * 50)
            
            for i, rec in enumerate(recs, 1):
                print(f"\n{i}. {rec['location']} - {rec['type']}")
                print(f"   Descripción: {rec['description']}")
                print(f"   Impacto: {rec['estimated_impact']}")
                print(f"   Costo: {rec['estimated_cost']}")
                print(f"   Tiempo: {rec['timeframe']}")
                
                metrics = rec['metrics']
                if 'problem_ratio' in metrics:
                    print(f"   Problemática: {metrics['problem_ratio']*100:.1f}% ({metrics['problem_mentions']}/{metrics['total_mentions']} menciones)")
    
    # Implementation roadmap
    roadmap = report.get('implementation_roadmap', {})
    if roadmap:
        print(f"\nHOJA DE RUTA DE IMPLEMENTACIÓN:")
        print("-" * 50)
        phases = [
            ('phase_1_immediate', 'Fase 1 - Inmediato (0-3 meses)'),
            ('phase_2_short_term', 'Fase 2 - Corto Plazo (3-12 meses)'),
            ('phase_3_medium_term', 'Fase 3 - Mediano Plazo (1-2 años)'),
            ('phase_4_long_term', 'Fase 4 - Largo Plazo (2+ años)')
        ]
        
        for phase_key, phase_name in phases:
            locations = roadmap.get(phase_key, [])
            if locations:
                print(f"\n{phase_name}:")
                print(f"   {', '.join(locations)}")

def main():
    """Main optimization function"""
    # Initialize optimization engine
    optimizer = TransportOptimizationEngine()
    
    # Example: Load analysis data (replace with actual file)
    analysis_file = "transport_analysis_20241201_120000.json"
    
    try:
        with open(analysis_file, 'r', encoding='utf-8') as f:
            analysis_data = json.load(f)
        logger.info(f"Loaded analysis data from {analysis_file}")
    except FileNotFoundError:
        # Use sample analysis data for demonstration
        analysis_data = {
            'locations': {'suba': 25, 'chapinero': 18, 'centro': 30, 'fontibón': 12},
            'sentiment_by_location': {
                'suba': {'positive': 5, 'negative': 20, 'neutral': 0},
                'chapinero': {'positive': 8, 'negative': 10, 'neutral': 0},
                'centro': {'positive': 5, 'negative': 25, 'neutral': 0}
            },
            'problem_areas': [
                {'location': 'suba', 'problem_ratio': 0.8, 'total_mentions': 25, 'problem_mentions': 20},
                {'location': 'centro', 'problem_ratio': 0.83, 'total_mentions': 30, 'problem_mentions': 25},
                {'location': 'chapinero', 'problem_ratio': 0.56, 'total_mentions': 18, 'problem_mentions': 10}
            ],
            'transport_modes': {'transmilenio': 45, 'sitp': 32, 'bus': 28},
            'temporal_patterns': {
                'hourly_distribution': {7: 15, 8: 25, 17: 20, 18: 22, 19: 18}
            },
            'summary_stats': {
                'total_tweets': 95,
                'tweets_with_problems': 67,
                'problem_rate': 70.5
            }
        }
        logger.info("Using sample analysis data for demonstration")
    
    try:
        # Generate optimization report
        optimization_report = optimizer.generate_optimization_report(analysis_data)
        
        # Display report
        display_optimization_report(optimization_report)
        
        # Save report
        output_file = optimizer.save_optimization_report(optimization_report)
        print(f"\nReporte completo guardado en: {output_file}")
        
    except Exception as e:
        logger.error(f"Error generating optimizations: {e}")

if __name__ == "__main__":
    main()