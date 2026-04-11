---
id: c65b5019bd2c
title: #!/usr/bin/env python3
concept_id: 1057cb0e147e
created_at: 2026-04-08T22:22:40.754125
tags: keyword, subject, self, metrics, keywords, score, print, category, competition, volume
---

# #!/usr/bin/env python3

## Summary

#!/usr/bin/env python3
"""
Keyword Research Tool: Find and score high-CPM educational keywords.
Uses YouTube search suggestions and related search patterns.
"""

## Content

#!/usr/bin/env python3
"""
Keyword Research Tool: Find and score high-CPM educational keywords.
Uses YouTube search suggestions and related search patterns.
"""

import json
import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from collections import Counter


@dataclass
class KeywordMetrics:
    """Metrics for a keyword."""
    monthly_volume: int
    competition_score: float  # 0.0 (easy) to 1.0 (competitive)
    cpm_estimate: float
    cpc_estimate: float
    trend: str  # "rising", "stable", "declining"
    related_keywords: List[str] = field(default_factory=list)


@dataclass
class Keyword:
    """Educational keyword with research data."""
    keyword: str
    subject: str
    category: str
    metrics: KeywordMetrics
    suggested_by: str = ""  # Parent keyword that suggested this one
    score: float = 0.0  # Overall opportunity score


class KeywordResearcher:
    """Research and score educational keywords for YouTube monetization."""
    
    # CPM estimates by subject and competition
    CPM_MATRIX = {
        ("finance", "low"): 6.50,
        ("finance", "medium"): 5.50,
        ("finance", "high"): 4.75,
        ("cs", "low"): 5.25,
        ("cs", "medium"): 4.25,
        ("cs", "high"): 3.50,
        ("engineering", "low"): 4.50,
        ("engineering", "medium"): 3.75,
        ("engineering", "high"): 3.00,
        ("physics", "low"): 4.00,
        ("physics", "medium"): 3.25,
        ("physics", "high"): 2.75,
        ("math", "low"): 4.25,
        ("math", "medium"): 3.50,
        ("math", "high"): 2.75,
        ("general", "low"): 3.50,
        ("general", "medium"): 2.75,
        ("general", "high"): 2.00,
    }
    
    # Base search volumes (monthly) - Conservative estimates
    BASE_VOLUMES = {
        "explained": 50000,
        "tutorial": 45000,
        "basics": 40000,
        "for beginners": 35000,
        "explained simply": 20000,
        "crash course": 25000,
        "fundamentals": 22000,
        "the complete guide": 18000,
        "everything you need to know": 22000,
        "made easy": 15000,
        "step by step": 28000,
        "quick introduction": 12000,
    }
    
    def __init__(self, database_path: str = "keyword_database.json"):
        self.database_path = database_path
        self.keywords: Dict[str, Keyword] = {}
        self._load_or_initialize_database()
    
    def _load_or_initialize_database(self):
        """Load existing database or initialize new."""
        try:
            with open(self.database_path, 'r') as f:
                data = json.load(f)
                for kw_data in data.get("keywords", []):
                    self.keywords[kw_data["keyword"]] = self._dict_to_keyword(kw_data)
        except FileNotFoundError:
            self._initialize_default_keywords()
    
    def _dict_to_keyword(self, data: Dict) -> Keyword:
        """Convert dictionary to Keyword object."""
        return Keyword(
            keyword=data["keyword"],
            subject=data["subject"],
            category=data["category"],
            metrics=KeywordMetrics(
                monthly_volume=data["metrics"]["monthly_volume"],
                competition_score=data["metrics"]["competition_score"],
                cpm_estimate=data["metrics"]["cpm_estimate"],
                cpc_estimate=data["metrics"]["cpc_estimate"],
                trend=data["metrics"]["trend"],
                related_keywords=data["metrics"].get("related_keywords", [])
            ),
            suggested_by=data.get("suggested_by", ""),
            score=data.get("score", 0.0)
        )
    
    def _keyword_to_dict(self, keyword: Keyword) -> Dict:
        """Convert Keyword object to dictionary."""
        return {
            "keyword": keyword.keyword,
            "subject": keyword.subject,
            "category": keyword.category,
            "metrics": {
                "monthly_volume": keyword.metrics.monthly_volume,
                "competition_score": keyword.metrics.competition_score,
                "cpm_estimate": keyword.metrics.cpm_estimate,
                "cpc_estimate": keyword.metrics.cpc_estimate,
                "trend": keyword.metrics.trend,
                "related_keywords": keyword.metrics.related_keywords
            },
            "suggested_by": keyword.suggested_by,
            "score": keyword.score
        }
    
    def _initialize_default_keywords(self):
        """Initialize with comprehensive keyword database."""
        # Load from existing database file if it exists
        try:
            with open("keyword_database.json", 'r') as f:
                data = json.load(f)
                for kw_data in data.get("keywords", []):
                    self.keywords[kw_data["keyword"]] = self._dict_to_keyword(kw_data)
                return
        except FileNotFoundError:
            pass
        
        # Initialize with basic keyword patterns
        subjects = {
            "math": ["calculus", "algebra", "statistics", "trigonometry", "geometry", "arithmetic"],
            "physics": ["mechanics", "thermodynamics", "electromagnetism", "optics", "quantum"],
            "engineering": ["circuits", "structural", "dynamics", "control systems", "materials"],
            "cs": ["algorithms", "data structures", "programming", "machine learning", "databases"],
            "finance": ["investing", "accounting", "financial analysis", "economics", "trading"]
        }
        
        patterns = [
            "{} explained", "{} tutorial", "{} for beginners", 
            "{} basics", "{} fundamentals", "learn {}",
            "{} made easy", "{} step by step", "{} crash course",
            "understanding {}", "{} in simple terms"
        ]
        
        for subject, topics in subjects.items():
            for topic in topics:
                for pattern in patterns:
                    kw = pattern.format(topic.title())
                    metrics = self._estimate_metrics(kw, subject, topic)
                    keyword = Keyword(
                        keyword=kw,
                        subject=subject,
                        category=topic,
                        metrics=metrics,
                        score=self._calculate_score(metrics, subject)
                    )
                    self.keywords[kw] = keyword
    
    def _estimate_metrics(self, keyword: str, subject: str, category: str,
                         base_volume: int = None) -> KeywordMetrics:
        """Estimate metrics for a keyword."""
        # Parse keyword to estimate volume
        kw_lower = keyword.lower()
        
        if base_volume:
            volume = base_volume
        else:
            # Check for volume modifiers
            volume = 25000  # Default base
            if any(p in kw_lower for p in ["explained", "tutorial", "tutorials"]):
                volume = 35000
            elif "basics" in kw_lower or "for beginners" in kw_lower:
                volume = 28000
            elif "fundamentals" in kw_lower:
                volume = 22000
            elif "crash course" in kw_lower or "everything you need" in kw_lower:
                volume = 20000
            elif "made easy" in kw_lower or "in simple terms" in kw_lower:
                volume = 15000
            elif "quick" in kw_lower:
                volume = 12000
            
            # Check for specific topics that have different volumes
            low_volume_topics = ["quantum", "eigenvalues", "lagrangian"]
            medium_volume_topics = ["algorithms", "investing", "calculus"]
            high_volume_topics = ["python", "machine learning", "accounting"]
            
            if any(t in kw_lower for t in low_volume_topics):
                volume = int(volume * 0.6)
            elif any(t in kw_lower for t in high_volume_topics):
                volume = int(volume * 1.5)
        
        # Estimate competition based on keyword characteristics
        competition = 0.5  # Default medium
        
        if any(p in kw_lower for p in ["explained", "tutorial", "explained simply"]):
            competition += 0.15
        if "crash course" in kw_lower or "complete guide" in kw_lower:
            competition += 0.10
        if "for beginners" in kw_lower or "basics" in kw_lower:
            competition += 0.05
        
        # High competition indicators
        if any(p in kw_lower for p in ["python", "java", "javascript", "machine learning"]):
            competition += 0.25
        if "investing" in kw_lower or "trading" in kw_lower:
            competition += 0.20
        
        competition = min(max(competition, 0.1), 0.95)
        
        # Get CPM from matrix
        comp_type = "low" if competition < 0.5 else "medium" if competition < 0.7 else "high"
        cpm = self.CPM_MATRIX.get((subject, comp_type), self.CPM_MATRIX.get((subject, "medium"), 3.0))
        
        return KeywordMetrics(
            monthly_volume=volume,
            competition_score=competition,
            cpm_estimate=cpm,
            cpc_estimate=cpm * 0.35,
            trend="stable",
            related_keywords=[]
        )
    
    def _calculate_score(self, metrics: KeywordMetrics, subject: str) -> float:
        """Calculate overall opportunity score for a keyword."""
        # Volume factor (normalized to 0-30)
        volume_factor = min(metrics.monthly_volume / 40000, 1.0) * 30
        
        # Low competition bonus (0-35 if competition is low)
        competition_factor = (1.0 - metrics.competition_score) * 35
        
        # CPM factor (normalized to 0-35)
        cpm_factor = min(metrics.cpm_estimate / 6.0, 1.0) * 35
        
        return round(volume_factor + competition_factor + cpm_factor, 1)
    
    def get_youtube_suggestions(self, seed_keyword: str) -> List[str]:
        """Get YouTube search suggestions for a seed keyword."""
        # Simulated YouTube search suggestions based on patterns
        suggestions = []
        
        modifiers = [
            "explained", "tutorial", "for beginners", "basics", "crash course",
            "in simple terms", "step by step", "made easy", "quick introduction",
            "the complete guide", "fundamentals", "everything you need to know"
        ]
        
        base = seed_keyword.lower().strip()
        
        # Generate suggestions
        for mod in modifiers:
            suggestions.append(f"{base} {mod}")
            suggestions.append(f"{mod} {base}")
        
        # Add specific educational patterns
        suggestions.extend([
            f"how to learn {base}",
            f"{base} course",
            f"{base} class",
            f"learn {base} fast",
            f"{base} problems",
            f"{base} examples",
            f"{base} equation",
            f"what is {base}",
            f"why is {base} important",
            f"{base} vs",
            f"is {base} hard",
            f"{base} for dummies",
        ])
        
        return list(set(suggestions))  # Remove duplicates
    
    def research_keyword(self, keyword: str, subject: str = "general",
                        category: str = "general") -> Keyword:
        """Research a single keyword and return full metrics."""
        # Check if already in database
        if keyword in self.keywords:
            return self.keywords[keyword]
        
        # Parse keyword to extract base topic
        base_topic = self._extract_base_topic(keyword)
        
        # Estimate metrics
        metrics = self._estimate_metrics(keyword, subject, category)
        
        # Get related keywords
        related = self.get_youtube_suggestions(base_topic)[:10]
        metrics.related_keywords = related
        
        # Calculate score
        score = self._calculate_score(metrics, subject)
        
        keyword_obj = Keyword(
            keyword=keyword,
            subject=subject,
            category=category or base_topic,
            metrics=metrics,
            score=score
        )
        
        self.keywords[keyword] = keyword_obj
        return keyword_obj
    
    def _extract_base_topic(self, keyword: str) -> str:
        """Extract the base topic from a keyword phrase."""
        # Remove common modifiers
        modifiers = [
            "explained", "tutorial", "tutorials", "explained simply",
            "for beginners", "basics", "crash course", "made easy",
            "step by step", "quick introduction", "the complete guide",
            "fundamentals", "everything you need to know", "understanding",
            "how to learn", "learn", "course", "class", "problems",
            "examples", "equation", "what is", "why is", "important",
            "for dummies", "simple", "easy", "introduction"
        ]
        
        words = keyword.lower().split()
        base_words = [w for w in words if w not in modifiers]
        
        return " ".join(base_words) if base_words else keyword
    
    def bulk_research(self, keywords: List[str], subject: str = "general",
                     category: str = "general") -> List[Keyword]:
        """Research multiple keywords at once."""
        results = []
        for kw in keywords:
            results.append(self.research_keyword(kw, subject, category))
        return results
    
    def get_high_cpm_keywords(self, subject: Optional[str] = None,
                            min_volume: int = 10000,
                            max_competition: float = 0.7,
                            limit: int = 20) -> List[Keyword]:
        """Get keywords with highest CPM potential."""
        filtered = list(self.keywords.values())
        
        # Apply filters
        if subject:
            filtered = [k for k in filtered if k.subject == subject]
        filtered = [k for k in filtered if k.metrics.monthly_volume >= min_volume]
        filtered = [k for k in filtered if k.metrics.competition_score <= max_competition]
        
        # Sort by score
        filtered.sort(key=lambda k: k.score, reverse=True)
        
        return filtered[:limit]
    
    def get_keywords_by_subject(self, subject: str) -> List[Dict]:
        """Get all keywords for a subject, grouped by category."""
        keywords = [k for k in self.keywords.values() if k.subject == subject]
        
        # Group by category
        by_category = {}
        for kw in keywords:
            if kw.category not in by_category:
                by_category[kw.category] = []
            by_category[kw.category].append({
                "keyword": kw.keyword,
                "volume": kw.metrics.monthly_volume,
                "competition": kw.metrics.competition_type,
                "cpm": kw.metrics.cpm_estimate,
                "score": kw.score
            })
        
        return by_category
    
    def analyze_keyword_gaps(self, subject: str, top_n: int = 10) -> List[Dict]:
        """Identify keyword gaps - high volume keywords with low competition."""
        keywords = [k for k in self.keywords.values() if k.subject == subject]
        
        gaps = []
        for kw in keywords:
            if kw.metrics.competition_score < 0.5 and kw.metrics.monthly_volume > 15000:
                potential = (kw.metrics.monthly_volume / 1000) * kw.metrics.cpm_estimate * 0.7
                gaps.append({
                    "keyword": kw.keyword,
                    "volume": kw.metrics.monthly_volume,
                    "competition": kw.metrics.competition_score,
                    "cpm": kw.metrics.cpm_estimate,
                    "monthly_ad_revenue_potential": round(potential, 2)
                })
        
        gaps.sort(key=lambda x: x["monthly_ad_revenue_potential"], reverse=True)
        return gaps[:top_n]
    
    def _get_competition_type(self, score: float) -> str:
        """Convert competition score to type string."""
        if score < 0.4:
            return "low"
        elif score < 0.7:
            return "medium"
        else:
            return "high"
    
    def save_database(self, filepath: str = None):
        """Save keyword database to JSON file."""
        filepath = filepath or self.database_path
        
        data = {
            "last_updated": datetime.now().isoformat(),
            "total_keywords": len(self.keywords),
            "keywords": [self._keyword_to_dict(k) for k in self.keywords.values()]
        }
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        
        return filepath
    
    def generate_report(self, subject: Optional[str] = None) -> str:
        """Generate a keyword research report."""
        if subject:
            return self._subject_report(subject)
        return self._overall_report()
    
    def _subject_report(self, subject: str) -> str:
        """Generate report for a specific subject."""
        keywords = [k for k in self.keywords.values() if k.subject == subject]
        
        if not keywords:
            return f"No keywords found for subject: {subject}"
        
        report = f"Keyword Research Report: {subject.upper()}\n"
        report += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
        report += f"Total Keywords: {len(keywords)}\n"
        report += "=" * 60 + "\n\n"
        
        # Group by category
        by_category = {}
        for kw in keywords:
            if kw.category not in by_category:
                by_category[kw.category] = []
            by_category[kw.category].append(kw)
        
        for category, kw_list in sorted(by_category.items(), key=lambda x: -len(x[1])):
            report += f"\n## {category.title()} ({len(kw_list)} keywords)\n"
            kw_list.sort(key=lambda k: k.score, reverse=True)
            for kw in kw_list[:5]:
                report += f"  - {kw.keyword}\n"
                report += f"    Volume: {kw.metrics.monthly_volume:,} | "
                report += f"Competition: {kw.metrics.competition_score:.2f} | "
                report += f"CPM: ${kw.metrics.cpm_estimate:.2f} | "
                report += f"Score: {kw.score:.1f}\n"
        
        return report
    
    def _overall_report(self) -> str:
        """Generate overall keyword report."""
        report = "Overall Keyword Research Report\n"
        report += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
        report += f"Total Keywords in Database: {len(self.keywords)}\n"
        report += "=" * 60 + "\n\n"
        
        subjects = ["math", "physics", "engineering", "cs", "finance"]
        for subj in subjects:
            count = len([k for k in self.keywords.values() if k.subject == subj])
            avg_score = sum(k.score for k in self.keywords.values() if k.subject == subj) / count if count > 0 else 0
            top_kw = max([k for k in self.keywords.values() if k.subject == subj], 
                         key=lambda k: k.score, default=None)
            
            report += f"\n{subj.upper()}: {count} keywords"
            if top_kw:
                report += f"\n  Top keyword: {top_kw.keyword} (Score: {top_kw.score:.1f})"
            report += "\n"
        
        return report


def main():
    """Interactive keyword research tool."""
    print("=" * 70)
    print("  Keyword Research Tool - Educational Content Monetization")
    print("=" * 70)
    print()
    
    researcher = KeywordResearcher()
    
    print("Select option:")
    print("  1. Research new keywords")
    print("  2. Get high-CPM keywords")
    print("  3. Find keyword gaps (low competition, high volume)")
    print("  4. Get YouTube suggestions for a topic")
    print("  5. Subject report")
    print("  6. Save database")
    
    choice = input("\nEnter choice (1-6): ").strip()
    
    if choice == "1":
        print("\nResearch new keywords...")
        keywords_input = input("Enter keywords (comma-separated): ").strip()
        if keywords_input:
            keywords = [k.strip() for k in keywords_input.split(",")]
            subject = input("Subject (math/physics/engineering/cs/finance/general): ").strip().lower()
            category = input("Category (topic area): ").strip().lower()
            
            results = researcher.bulk_research(keywords, subject or "general", category or "general")
            
            print(f"\nResearched {len(results)} keywords:\n")
            for kw in results:
                print(f"  {kw.keyword}")
                print(f"    Volume: {kw.metrics.monthly_volume:,}")
                print(f"    Competition: {kw.metrics.competition_score:.2f}")
                print(f"    CPM: ${kw.metrics.cpm_estimate:.2f}")
                print(f"    Score: {kw.score:.1f}\n")
    
    elif choice == "2":
        print("\nAvailable subjects: math, physics, engineering, cs, finance")
        subject = input("Subject: ").strip().lower() or None
        results = researcher.get_high_cpm_keywords(subject=subject, limit=15)
        
        print(f"\nTop {len(results)} High-CPM Keywords:\n")
        for kw in results:
            print(f"  {kw.keyword}")
            print(f"    Score: {kw.score:.1f} | Volume: {kw.metrics.monthly_volume:,}")
            print(f"    CPM: ${kw.metrics.cpm_estimate:.2f} | Competition: {kw.metrics.competition_score:.2f}\n")
    
    elif choice == "3":
        print("\nKeyword Gap Analysis (Low Competition + High Volume):\n")
        subject = input("Subject: ").strip().lower()
        gaps = researcher.analyze_keyword_gaps(subject)
        
        print(f"\nTop Keyword Gaps for {subject}:\n")
        for i, gap in enumerate(gaps, 1):
            print(f"{i}. {gap['keyword']}")
            print(f"   Volume: {gap['volume']:,} | Competition: {gap['competition']:.2f}")
            print(f"   Monthly Revenue Potential: ${gap['monthly_ad_revenue_potential']:.2f}\n")
    
    elif choice == "4":
        seed = input("Enter seed keyword: ").strip()
        if seed:
            suggestions = researcher.get_youtube_suggestions(seed)
            print(f"\nYouTube Search Suggestions for '{seed}':\n")
            for i, s in enumerate(suggestions, 1):
                print(f"  {i}. {s}")
    
    elif choice == "5":
        print("\nAvailable subjects: math, physics, engineering, cs, finance")
        subject = input("Subject: ").strip().lower()
        if subject:
            print(f"\n{researcher.generate_report(subject)}")
    
    elif choice == "6":
        filepath = researcher.save_database()
        print(f"\nDatabase saved to: {filepath}")


if __name__ == "__main__":
    main()


## Related Concepts

- [[Keyword Research Tool]]
- [[Find]]
- [[Uses]]
- [[Dict]]
- [[List]]

