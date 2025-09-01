"""
Advanced NLP Analysis for Public Transport Social Media Data
"""

import spacy
import json
import logging
from collections import Counter, defaultdict
from datetime import datetime
import re
from typing import List, Dict, Tuple, Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TransportDataAnalyzer:
    """Advanced analyzer for transport-related social media data"""
    
    def __init__(self, model_name='es_core_news_sm'):
        self.model_name = model_name
        self.nlp = self._load_spacy_model()
        self.bogota_locations = self._load_bogota_locations()
        self.transport_keywords = self._load_transport_keywords()
        
    def _load_spacy_model(self):
        """Load spaCy model with error handling"""
        try:
            nlp = spacy.load(self.model_name)
            logger.info(f"Loaded spaCy model: {self.model_name}")
            return nlp
        except OSError:
            logger.error(f"Model {self.model_name} not found.")
            logger.info("Install with: python -m spacy download es_core_news_sm")
            raise
    
    def _load_bogota_locations(self):
        """Load known Bogotá locations for better recognition"""
        return {
            # Localidades
            'suba', 'chapinero', 'usaquén', 'fontibón', 'engativá', 'barrios unidos',
            'teusaquillo', 'centro', 'candelaria', 'san cristóbal', 'usme', 'tunjuelito',
            'bosa', 'kennedy', 'puente aranda', 'rafael uribe', 'ciudad bolívar',
            'sumapaz', 'santa fe', 'antonio nariño',
            
            # Áreas importantes
            'zona rosa', 'centro histórico', 'el dorado', 'terminal', 'centro andino',
            'unicentro', 'gran estación', 'portal norte', 'portal sur', 'portal suba',
            'portal 80', 'portal americas', 'portal tunal', 'portal eldorado',
            
            # Estaciones importantes TransMilenio
            'heroes', 'av chile', 'calle 100', 'calle 127', 'universidades',
            'javeriana', 'hospital', 'simón bolívar', 'carrera 15', 'calle 19',
            'jiménez', 'las aguas', 'museo nacional', 'zona industrial'
        }
    
    def _load_transport_keywords(self):
        """Load transport-related keywords and sentiment indicators"""
        return {
            'transport_modes': {
                'transmilenio', 'sitp', 'bus', 'buses', 'buseta', 'colectivo',
                'metro', 'brt', 'ciclorruta', 'bicicleta', 'taxi', 'uber'
            },
            'problem_indicators': {
                'demora', 'demorado', 'tarde', 'problema', 'problemas', 'mal',
                'terrible', 'pésimo', 'crowded', 'lleno', 'aglomeración',
                'cancelado', 'suspendido', 'daño', 'dañado', 'caos', 'colapso',
                'trancón', 'tráfico', 'embotellamiento'
            },
            'positive_indicators': {
                'bien', 'bueno', 'excelente', 'rápido', 'puntual', 'eficiente',
                'cómodo', 'limpio', 'ordenado', 'fluido', 'mejorado', 'nueva'
            }
        }
    
    def analyze_comprehensive(self, tweets_data: List[Dict]) -> Dict:
        """
        Perform comprehensive analysis of tweet data
        
        Args:
            tweets_data: List of tweet dictionaries
            
        Returns:
            Dictionary with analysis results
        """
        if not tweets_data:
            logger.warning("No data provided for analysis")
            return {}
        
        logger.info(f"Analyzing {len(tweets_data)} tweets")
        
        analysis_results = {
            'locations': self._analyze_locations(tweets_data),
            'sentiment_by_location': self._analyze_location_sentiment(tweets_data),
            'transport_modes': self._analyze_transport_modes(tweets_data),
            'temporal_patterns': self._analyze_temporal_patterns(tweets_data),
            'problem_areas': self._identify_problem_areas(tweets_data),
            'summary_stats': self._generate_summary_stats(tweets_data)
        }
        
        return analysis_results
    
    def _analyze_locations(self, tweets_data: List[Dict]) -> Dict[str, int]:
        """Extract and count location mentions"""
        location_counts = Counter()
        
        for tweet in tweets_data:
            text = tweet.get('text', '').lower()
            
            # Use spaCy NER
            doc = self.nlp(text)
            for ent in doc.ents:
                if ent.label_ == 'LOC':
                    clean_location = self._clean_location_name(ent.text)
                    if clean_location:
                        location_counts[clean_location] += 1
            
            # Also check against known Bogotá locations
            for location in self.bogota_locations:
                if location in text:
                    location_counts[location] += 1
        
        return dict(location_counts.most_common())
    
    def _analyze_location_sentiment(self, tweets_data: List[Dict]) -> Dict[str, Dict]:
        """Analyze sentiment for each location"""
        location_sentiment = defaultdict(lambda: {'positive': 0, 'negative': 0, 'neutral': 0})
        
        for tweet in tweets_data:
            text = tweet.get('text', '').lower()
            locations = self._extract_locations_from_text(text)
            
            sentiment = self._classify_sentiment(text)
            
            for location in locations:
                location_sentiment[location][sentiment] += 1
        
        return dict(location_sentiment)
    
    def _analyze_transport_modes(self, tweets_data: List[Dict]) -> Dict[str, int]:
        """Count mentions of different transport modes"""
        mode_counts = Counter()
        
        for tweet in tweets_data:
            text = tweet.get('text', '').lower()
            
            for mode in self.transport_keywords['transport_modes']:
                if mode in text:
                    mode_counts[mode] += 1
        
        return dict(mode_counts.most_common())
    
    def _analyze_temporal_patterns(self, tweets_data: List[Dict]) -> Dict:
        """Analyze patterns by time"""
        hourly_counts = defaultdict(int)
        daily_counts = defaultdict(int)
        
        for tweet in tweets_data:
            timestamp = tweet.get('timestamp', '')
            if timestamp:
                try:
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    hour = dt.hour
                    day = dt.strftime('%A')
                    
                    hourly_counts[hour] += 1
                    daily_counts[day] += 1
                except:
                    continue
        
        return {
            'hourly_distribution': dict(hourly_counts),
            'daily_distribution': dict(daily_counts)
        }
    
    def _identify_problem_areas(self, tweets_data: List[Dict]) -> List[Dict]:
        """Identify locations with high problem indicators"""
        location_problems = defaultdict(int)
        location_totals = defaultdict(int)
        
        for tweet in tweets_data:
            text = tweet.get('text', '').lower()
            locations = self._extract_locations_from_text(text)
            
            has_problem = any(problem in text for problem in self.transport_keywords['problem_indicators'])
            
            for location in locations:
                location_totals[location] += 1
                if has_problem:
                    location_problems[location] += 1
        
        problem_areas = []
        for location, total in location_totals.items():
            if total >= 3:  # Minimum mentions threshold
                problem_ratio = location_problems[location] / total
                if problem_ratio >= 0.5:  # 50% or more problematic mentions
                    problem_areas.append({
                        'location': location,
                        'total_mentions': total,
                        'problem_mentions': location_problems[location],
                        'problem_ratio': round(problem_ratio, 2)
                    })
        
        return sorted(problem_areas, key=lambda x: x['problem_ratio'], reverse=True)
    
    def _extract_locations_from_text(self, text: str) -> List[str]:
        """Extract locations from text using both NER and keyword matching"""
        locations = set()
        
        # spaCy NER
        doc = self.nlp(text)
        for ent in doc.ents:
            if ent.label_ == 'LOC':
                clean_location = self._clean_location_name(ent.text)
                if clean_location:
                    locations.add(clean_location)
        
        # Known locations
        for location in self.bogota_locations:
            if location in text.lower():
                locations.add(location)
        
        return list(locations)
    
    def _classify_sentiment(self, text: str) -> str:
        """Simple rule-based sentiment classification"""
        positive_count = sum(1 for word in self.transport_keywords['positive_indicators'] if word in text)
        negative_count = sum(1 for word in self.transport_keywords['problem_indicators'] if word in text)
        
        if negative_count > positive_count:
            return 'negative'
        elif positive_count > negative_count:
            return 'positive'
        else:
            return 'neutral'
    
    def _clean_location_name(self, location: str) -> Optional[str]:
        """Clean and standardize location names"""
        if not location or len(location) < 2:
            return None
        
        # Remove common prefixes/suffixes
        location = re.sub(r'^(en|de|del|la|el|los|las)\s+', '', location.lower())
        location = location.strip()
        
        # Filter out too generic terms
        generic_terms = {'ciudad', 'lugar', 'zona', 'área', 'sector', 'región'}
        if location in generic_terms:
            return None
        
        return location
    
    def _generate_summary_stats(self, tweets_data: List[Dict]) -> Dict:
        """Generate summary statistics"""
        total_tweets = len(tweets_data)
        
        # Count tweets with location mentions
        tweets_with_locations = 0
        tweets_with_problems = 0
        
        for tweet in tweets_data:
            text = tweet.get('text', '').lower()
            
            if self._extract_locations_from_text(text):
                tweets_with_locations += 1
            
            if any(problem in text for problem in self.transport_keywords['problem_indicators']):
                tweets_with_problems += 1
        
        return {
            'total_tweets': total_tweets,
            'tweets_with_locations': tweets_with_locations,
            'tweets_with_problems': tweets_with_problems,
            'location_coverage': round(tweets_with_locations / total_tweets * 100, 1) if total_tweets > 0 else 0,
            'problem_rate': round(tweets_with_problems / total_tweets * 100, 1) if total_tweets > 0 else 0
        }
    
    def save_analysis(self, analysis_results: Dict, filename: str = None) -> str:
        """Save analysis results to file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"transport_analysis_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(analysis_results, f, ensure_ascii=False, indent=2)
            logger.info(f"Analysis saved to {filename}")
            return filename
        except Exception as e:
            logger.error(f"Error saving analysis: {e}")
            return ""

def load_twitter_data(filename: str) -> List[Dict]:
    """Load Twitter data from JSON file"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        logger.info(f"Loaded {len(data)} tweets from {filename}")
        return data
    except Exception as e:
        logger.error(f"Error loading data: {e}")
        return []

def display_analysis_results(results: Dict):
    """Display analysis results in a formatted way"""
    print("=" * 60)
    print("ANÁLISIS DE TRANSPORTE PÚBLICO EN BOGOTÁ")
    print("=" * 60)
    
    # Summary stats
    stats = results.get('summary_stats', {})
    print(f"\nRESUMEN GENERAL:")
    print(f"Total de tweets analizados: {stats.get('total_tweets', 0)}")
    print(f"Tweets con ubicaciones: {stats.get('tweets_with_locations', 0)} ({stats.get('location_coverage', 0)}%)")
    print(f"Tweets con problemas: {stats.get('tweets_with_problems', 0)} ({stats.get('problem_rate', 0)}%)")
    
    # Top locations
    locations = results.get('locations', {})
    if locations:
        print(f"\nUBICACIONES MÁS MENCIONADAS:")
        for location, count in list(locations.items())[:10]:
            print(f"  {location.title()}: {count} menciones")
    
    # Problem areas
    problem_areas = results.get('problem_areas', [])
    if problem_areas:
        print(f"\nÁREAS PROBLEMÁTICAS:")
        for area in problem_areas[:5]:
            print(f"  {area['location'].title()}: {area['problem_ratio']*100:.1f}% problemas ({area['problem_mentions']}/{area['total_mentions']})")
    
    # Transport modes
    modes = results.get('transport_modes', {})
    if modes:
        print(f"\nMODOS DE TRANSPORTE MENCIONADOS:")
        for mode, count in list(modes.items())[:5]:
            print(f"  {mode.title()}: {count} menciones")

def main():
    """Main analysis function"""
    # Initialize analyzer
    try:
        analyzer = TransportDataAnalyzer()
    except Exception as e:
        logger.error(f"Failed to initialize analyzer: {e}")
        return
    
    # Example: Load data from file (replace with actual filename)
    data_file = "twitter_data_20241201_120000.json"  # Update with actual file
    tweets_data = load_twitter_data(data_file)
    
    if not tweets_data:
        # Use sample data for demonstration
        tweets_data = [
            {
                "text": "El TransMilenio en Suba está muy demorado hoy, terrible servicio",
                "username": "user1",
                "timestamp": "2024-12-01T08:30:00Z"
            },
            {
                "text": "Excelente servicio de SITP en Chapinero, muy puntual",
                "username": "user2", 
                "timestamp": "2024-12-01T09:15:00Z"
            },
            {
                "text": "Problemas graves en el Centro con los buses, no llegan",
                "username": "user3",
                "timestamp": "2024-12-01T07:45:00Z"
            },
            {
                "text": "La ciclorruta en Usaquén necesita mantenimiento urgente",
                "username": "user4",
                "timestamp": "2024-12-01T18:20:00Z"
            }
        ]
        logger.info("Using sample data for demonstration")
    
    # Perform analysis
    try:
        analysis_results = analyzer.analyze_comprehensive(tweets_data)
        
        # Display results
        display_analysis_results(analysis_results)
        
        # Save results
        output_file = analyzer.save_analysis(analysis_results)
        print(f"\nAnálisis completo guardado en: {output_file}")
        
    except Exception as e:
        logger.error(f"Error during analysis: {e}")

if __name__ == "__main__":
    main()