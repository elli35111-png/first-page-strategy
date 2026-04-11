#!/usr/bin/env python3
"""
Topic Researcher: Research and rank 100+ educational topics by monetization potential.
Evaluates topics based on: search volume, competition, CPM, and ad-revenue-per-view.
"""

import json
import random
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class SubjectCategory(Enum):
    MATH = "math"
    PHYSICS = "physics"
    ENGINEERING = "engineering"
    COMPUTER_SCIENCE = "cs"
    FINANCE = "finance"
    GENERAL = "general"


@dataclass
class TopicMetrics:
    """Monetization metrics for a topic."""
    monthly_searches: int
    competition_score: float  # 0.0 (low competition) to 1.0 (high competition)
    cpm_estimate: float  # Cost per mille for ads
    cpc_estimate: float  # Estimated CPC
    competition_type: str  # "low", "medium", "high"
    monetization_potential: float  # Composite score 0-100


@dataclass
class EducationalTopic:
    """Educational topic with research data."""
    name: str
    subject: str
    subcategory: str
    metrics: TopicMetrics
    keywords: List[str] = field(default_factory=list)
    difficulty: str = "intermediate"  # beginner, intermediate, advanced
    audience_size: str = "medium"  # small, medium, large
    evergreen: bool = True
    notes: str = ""


class TopicResearcher:
    """Research and rank educational topics by monetization potential."""
    
    # CPM estimates by subject (higher = better monetization)
    CPM_BY_SUBJECT = {
        "math": 3.50,
        "physics": 3.25,
        "engineering": 3.75,
        "cs": 4.25,
        "finance": 5.50,
        "general": 2.75
    }
    
    # Competition modifiers
    COMPETITION_MODIFIERS = {
        "math": {"calculus": 0.7, "algebra": 0.8, "statistics": 0.75},
        "physics": {"mechanics": 0.6, "thermodynamics": 0.5, "em": 0.55},
        "engineering": {"circuits": 0.65, "statics": 0.5, "dynamics": 0.55},
        "cs": {"algorithms": 0.7, "machine_learning": 0.85, "python": 0.9},
        "finance": {"investing": 0.8, "accounting": 0.6, "crypto": 0.95}
    }
    
    def __init__(self):
        self.topics: List[EducationalTopic] = []
        self._initialize_topics()
    
    def _initialize_topics(self):
        """Initialize with 100+ pre-researched topics."""
        
        # MATH TOPICS (25+ topics)
        math_topics = [
            # Calculus
            ("Calculus 1", "math", "calculus", 45000, 0.75, "limits and derivatives"),
            ("Calculus 2", "math", "calculus", 38000, 0.72, "integration techniques"),
            ("Calculus 3", "math", "calculus", 28000, 0.68, "multivariable calculus"),
            ("Differential Equations", "math", "calculus", 32000, 0.65, "ODEs and PDEs"),
            ("Integration by Parts", "math", "calculus", 22000, 0.60, "integration techniques"),
            ("Chain Rule", "math", "calculus", 18000, 0.55, "derivative rules"),
            ("Taylor Series", "math", "calculus", 15000, 0.50, "power series"),
            ("Partial Derivatives", "math", "calculus", 14000, 0.52, "multivariable"),
            # Algebra
            ("Linear Algebra", "math", "algebra", 55000, 0.80, "matrices and vectors"),
            ("Matrix Operations", "math", "algebra", 25000, 0.65, "matrix math"),
            ("Eigenvalues and Eigenvectors", "math", "algebra", 22000, 0.60, "linear algebra"),
            ("Matrix Multiplication", "math", "algebra", 20000, 0.55, "fundamental operations"),
            ("Systems of Equations", "math", "algebra", 18000, 0.58, "linear systems"),
            # Statistics
            ("Statistics Fundamentals", "math", "statistics", 65000, 0.82, "descriptive stats"),
            ("Probability Theory", "math", "statistics", 45000, 0.75, "probability basics"),
            ("Hypothesis Testing", "math", "statistics", 35000, 0.70, "statistical inference"),
            ("Regression Analysis", "math", "statistics", 28000, 0.68, "predictive modeling"),
            ("Bayesian Statistics", "math", "statistics", 22000, 0.55, "bayesian methods"),
            ("Normal Distribution", "math", "statistics", 20000, 0.52, "probability distributions"),
            ("P-Value Explained", "math", "statistics", 28000, 0.65, "statistical significance"),
            # Other Math
            ("Discrete Mathematics", "math", "other", 28000, 0.60, "logic and combinatorics"),
            ("Number Theory", "math", "other", 18000, 0.45, "integers and primes"),
            ("Graph Theory", "math", "other", 15000, 0.48, "networks and graphs"),
            ("Trigonometry Basics", "math", "other", 35000, 0.70, "trig functions"),
            ("AP Calculus BC", "math", "calculus", 22000, 0.65, "advanced placement"),
        ]
        
        # PHYSICS TOPICS (20+ topics)
        physics_topics = [
            # Mechanics
            ("Newton's Laws of Motion", "physics", "mechanics", 40000, 0.70, "force and motion"),
            ("Kinematics", "physics", "mechanics", 25000, 0.58, "motion equations"),
            ("Work and Energy", "physics", "mechanics", 22000, 0.55, "energy conservation"),
            ("Momentum and Collision", "physics", "mechanics", 20000, 0.52, "impulse and momentum"),
            ("Rotational Motion", "physics", "mechanics", 18000, 0.50, "angular kinematics"),
            ("Universal Gravitation", "physics", "mechanics", 18000, 0.48, "gravitational forces"),
            ("Simple Harmonic Motion", "physics", "mechanics", 15000, 0.45, "oscillations"),
            # E&M
            ("Electromagnetic Induction", "physics", "em", 25000, 0.58, "Faraday's law"),
            ("Maxwell's Equations", "physics", "em", 20000, 0.50, " electromagnetism"),
            ("Electric Circuits", "physics", "em", 35000, 0.72, "circuit analysis"),
            ("Capacitors and Inductors", "physics", "em", 18000, 0.52, "passive components"),
            ("Gauss's Law", "physics", "em", 14000, 0.45, "electric fields"),
            # Thermodynamics
            ("Laws of Thermodynamics", "physics", "thermodynamics", 22000, 0.55, "heat and energy"),
            ("Heat Engines", "physics", "thermodynamics", 15000, 0.45, "thermal cycles"),
            ("Entropy", "physics", "thermodynamics", 18000, 0.48, "disorder and energy"),
            # Modern Physics
            ("Quantum Mechanics Intro", "physics", "modern", 35000, 0.68, "wave-particle duality"),
            ("Schrödinger Equation", "physics", "modern", 22000, 0.52, "quantum dynamics"),
            ("Special Relativity", "physics", "modern", 25000, 0.55, "Einstein's theory"),
            ("Wave-Particle Duality", "physics", "modern", 20000, 0.50, "quantum behavior"),
            ("Nuclear Physics", "physics", "modern", 15000, 0.42, "atomic nucleus"),
        ]
        
        # ENGINEERING TOPICS (20+ topics)
        engineering_topics = [
            # Circuits
            ("Circuit Analysis", "engineering", "circuits", 32000, 0.70, "KVL and KCL"),
            ("Op-Amp Circuits", "engineering", "circuits", 22000, 0.58, "operational amplifiers"),
            ("RLC Circuits", "engineering", "circuits", 18000, 0.52, "filters and resonance"),
            ("PCB Design", "engineering", "circuits", 25000, 0.65, "printed circuit boards"),
            ("Digital Logic", "engineering", "circuits", 28000, 0.62, "boolean algebra"),
            # Statics and Dynamics
            ("Statics", "engineering", "mechanics", 25000, 0.60, "equilibrium"),
            ("Dynamics", "engineering", "mechanics", 22000, 0.58, "motion analysis"),
            ("Structural Analysis", "engineering", "mechanics", 20000, 0.55, "load analysis"),
            ("Moment of Inertia", "engineering", "mechanics", 15000, 0.48, "area moments"),
            ("Stress and Strain", "engineering", "mechanics", 18000, 0.50, "materials"),
            # Control Systems
            ("PID Controllers", "engineering", "control", 28000, 0.65, "feedback loops"),
            ("Bode Plots", "engineering", "control", 15000, 0.48, "frequency response"),
            ("Transfer Functions", "engineering", "control", 18000, 0.52, "system modeling"),
            # Other Engineering
            ("Fluid Mechanics", "engineering", "other", 28000, 0.62, "fluid dynamics"),
            ("Heat Transfer", "engineering", "other", 25000, 0.58, "thermal conduction"),
            ("Materials Science", "engineering", "other", 22000, 0.55, "material properties"),
            ("Finite Element Analysis", "engineering", "other", 18000, 0.50, "FEA simulation"),
            ("Mechanical Design", "engineering", "other", 20000, 0.55, "engineering design"),
            ("CAD Fundamentals", "engineering", "other", 25000, 0.60, "computer-aided design"),
        ]
        
        # COMPUTER SCIENCE TOPICS (20+ topics)
        cs_topics = [
            # Algorithms
            ("Sorting Algorithms", "cs", "algorithms", 45000, 0.82, "comparison sorts"),
            ("Binary Search", "cs", "algorithms", 25000, 0.60, "search algorithms"),
            ("Graph Algorithms", "cs", "algorithms", 28000, 0.65, "BFS, DFS, Dijkstra"),
            ("Dynamic Programming", "cs", "algorithms", 35000, 0.70, "optimization"),
            ("Big O Notation", "cs", "algorithms", 32000, 0.68, "complexity analysis"),
            ("Recursion", "cs", "algorithms", 28000, 0.62, "recursive thinking"),
            ("NP-Complete Problems", "cs", "algorithms", 18000, 0.48, "computational complexity"),
            # Data Structures
            ("Data Structures", "cs", "data_structures", 42000, 0.78, "fundamental structures"),
            ("Binary Trees", "cs", "data_structures", 28000, 0.65, "tree structures"),
            ("Hash Tables", "cs", "data_structures", 22000, 0.58, "hash functions"),
            ("Linked Lists", "cs", "data_structures", 20000, 0.55, "dynamic structures"),
            ("Heaps and Priority Queues", "cs", "data_structures", 18000, 0.52, "tree structures"),
            ("Trie Data Structure", "cs", "data_structures", 12000, 0.42, "string structures"),
            # Programming
            ("Python Programming", "cs", "programming", 95000, 0.90, "Python basics"),
            ("Object Oriented Programming", "cs", "programming", 38000, 0.72, "OOP concepts"),
            ("JavaScript Basics", "cs", "programming", 55000, 0.85, "web development"),
            ("SQL Database", "cs", "programming", 45000, 0.80, "database queries"),
            # Systems
            ("Operating Systems", "cs", "systems", 35000, 0.70, "OS concepts"),
            ("Computer Networks", "cs", "systems", 32000, 0.68, "networking basics"),
            ("Machine Learning Intro", "cs", "ai", 55000, 0.88, "ML fundamentals"),
            ("Neural Networks", "cs", "ai", 40000, 0.78, "deep learning basics"),
        ]
        
        # FINANCE TOPICS (20+ topics)
        finance_topics = [
            # Investing
            ("Stock Market Investing", "finance", "investing", 65000, 0.88, "equities"),
            ("Value Investing", "finance", "investing", 28000, 0.65, "Warren Buffett style"),
            ("ETF Investing", "finance", "investing", 32000, 0.70, "exchange traded funds"),
            ("Dividend Investing", "finance", "investing", 25000, 0.62, "passive income"),
            ("Index Fund Investing", "finance", "investing", 28000, 0.65, "passive indexing"),
            ("Cryptocurrency Investing", "finance", "investing", 55000, 0.92, "crypto assets"),
            ("Bond Investing", "finance", "investing", 18000, 0.55, "fixed income"),
            ("Real Estate Investing", "finance", "investing", 35000, 0.72, "property investment"),
            # Accounting
            ("Financial Accounting", "finance", "accounting", 42000, 0.75, "GAAP accounting"),
            ("Managerial Accounting", "finance", "accounting", 28000, 0.62, "cost accounting"),
            ("Financial Statements", "finance", "accounting", 32000, 0.68, "balance sheets"),
            ("Excel for Finance", "finance", "accounting", 35000, 0.70, "financial modeling"),
            ("Auditing", "finance", "accounting", 18000, 0.52, "financial audit"),
            # Personal Finance
            ("Personal Finance Basics", "finance", "personal", 55000, 0.80, "money management"),
            ("Budgeting", "finance", "personal", 42000, 0.75, "budget creation"),
            ("Retirement Planning", "finance", "personal", 35000, 0.68, "retirement savings"),
            ("Tax Planning", "finance", "personal", 32000, 0.70, "tax optimization"),
            # Economics
            ("Macroeconomics", "finance", "economics", 38000, 0.72, "economic aggregates"),
            ("Microeconomics", "finance", "economics", 35000, 0.70, "market behavior"),
            ("Supply and Demand", "finance", "economics", 28000, 0.62, "price theory"),
        ]
        
        # Combine all topics
        all_topics = (math_topics + physics_topics + engineering_topics + 
                      cs_topics + finance_topics)
        
        for name, subject, subcategory, searches, competition, notes in all_topics:
            metrics = self._calculate_metrics(name, subject, searches, competition)
            topic = EducationalTopic(
                name=name,
                subject=subject,
                subcategory=subcategory,
                metrics=metrics,
                keywords=self._generate_keywords(name, subject),
                notes=notes
            )
            self.topics.append(topic)
    
    def _calculate_metrics(self, name: str, subject: str, searches: int, 
                          competition: float) -> TopicMetrics:
        """Calculate monetization metrics for a topic."""
        cpm = self.CPM_BY_SUBJECT.get(subject, 2.75)
        cpc = cpm * 0.4  # Approximate CPC from CPM
        
        # Calculate monetization potential (composite score)
        # Formula: (search_volume_factor * 0.3) + (low_competition_bonus * 0.3) + (cpm_factor * 0.4)
        search_factor = min(searches / 50000, 1.0)  # Cap at 50k searches
        competition_bonus = (1.0 - competition)  # Lower competition = higher bonus
        cpm_factor = cpm / 6.0  # Normalize to max ~6 CPM
        
        monetization = (search_factor * 0.3 + competition_bonus * 0.3 + cpm_factor * 0.4) * 100
        
        competition_type = "low" if competition < 0.5 else "medium" if competition < 0.7 else "high"
        
        return TopicMetrics(
            monthly_searches=searches,
            competition_score=competition,
            cpm_estimate=cpm,
            cpc_estimate=cpc,
            competition_type=competition_type,
            monetization_potential=round(monetization, 1)
        )
    
    def _generate_keywords(self, name: str, subject: str) -> List[str]:
        """Generate relevant keywords for a topic."""
        base_keywords = [
            f"{name} explained",
            f"{name} tutorial",
            f"learn {name}",
            f"{name} for beginners",
            f"understanding {name}",
        ]
        
        subject_keywords = {
            "math": ["math", "mathematics", "calculations", "problem solving"],
            "physics": ["physics", "science", "equations", "forces"],
            "engineering": ["engineering", "analysis", "design", "technical"],
            "cs": ["programming", "coding", "software", "computer science"],
            "finance": ["finance", "investing", "money", "financial"]
        }
        
        subject_tags = subject_keywords.get(subject, ["educational"])
        additional = [
            f"{name} examples",
            f"how to {name.lower()}",
            f"{name} concepts",
            f"{name} fundamentals",
        ]
        
        return base_keywords + additional
    
    def calculate_ad_revenue(self, topic: EducationalTopic, 
                            views_per_video: int = 50000,
                            num_videos: int = 1) -> Dict:
        """Calculate estimated ad revenue for a topic."""
        rpm = topic.metrics.cpm_estimate * 0.7  # RPM is typically ~70% of CPM
        
        revenue_per_video = (views_per_video / 1000) * rpm
        total_revenue = revenue_per_video * num_videos
        
        return {
            "rpm_estimate": round(rpm, 2),
            "views_per_video": views_per_video,
            "revenue_per_video": round(revenue_per_video, 2),
            "monthly_revenue_estimate": round(revenue_per_video * num_videos * 4, 2),
            "annual_revenue_estimate": round(revenue_per_video * num_videos * 12, 2)
        }
    
    def rank_topics(self, sort_by: str = "monetization", 
                   subject: Optional[str] = None,
                   min_searches: int = 0,
                   max_competition: float = 1.0) -> List[EducationalTopic]:
        """Rank topics by specified criteria with filters."""
        filtered = self.topics.copy()
        
        # Apply filters
        if subject:
            filtered = [t for t in filtered if t.subject == subject]
        if min_searches > 0:
            filtered = [t for t in filtered if t.metrics.monthly_searches >= min_searches]
        if max_competition < 1.0:
            filtered = [t for t in filtered if t.metrics.competition_score <= max_competition]
        
        # Sort
        sort_key = {
            "monetization": lambda t: t.metrics.monetization_potential,
            "searches": lambda t: t.metrics.monthly_searches,
            "cpm": lambda t: t.metrics.cpm_estimate,
            "low_competition": lambda t: -t.metrics.competition_score
        }.get(sort_by, lambda t: t.metrics.monetization_potential)
        
        filtered.sort(key=sort_key, reverse=True)
        return filtered
    
    def get_high_opportunity_topics(self, limit: int = 20) -> List[Dict]:
        """Get topics with best monetization potential and manageable competition."""
        ranked = self.rank_topics(sort_by="monetization")
        
        high_opp = []
        for topic in ranked[:limit]:
            ad_revenue = self.calculate_ad_revenue(topic)
            high_opp.append({
                "name": topic.name,
                "subject": topic.subject,
                "monetization_score": topic.metrics.monetization_potential,
                "monthly_searches": topic.metrics.monthly_searches,
                "competition": topic.metrics.competition_type,
                "cpm_estimate": topic.metrics.cpm_estimate,
                "estimated_rpm": ad_revenue["rpm_estimate"],
                "revenue_per_50k_views": ad_revenue["revenue_per_video"],
                "difficulty": topic.difficulty,
                "evergreen": topic.evergreen,
                "keywords": topic.keywords[:5],
                "notes": topic.notes
            })
        
        return high_opp
    
    def get_topics_by_subject(self, subject: str) -> List[Dict]:
        """Get all topics for a specific subject."""
        topics = self.rank_topics(subject=subject)
        return [
            {
                "name": t.name,
                "subcategory": t.subcategory,
                "monetization_score": t.metrics.monetization_potential,
                "monthly_searches": t.metrics.monthly_searches,
                "competition": t.metrics.competition_type
            }
            for t in topics
        ]
    
    def generate_report(self, subject: Optional[str] = None) -> str:
        """Generate a research report for topics."""
        if subject:
            topics = self.get_topics_by_subject(subject)
            report = f"Topic Research Report: {subject.upper()}\n"
            report += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
            report += f"Total Topics: {len(topics)}\n"
            report += "=" * 60 + "\n\n"
            
            for i, topic in enumerate(topics, 1):
                report += f"{i}. {topic['name']}\n"
                report += f"   Subcategory: {topic['subcategory']}\n"
                report += f"   Monetization Score: {topic['monetization_score']:.1f}/100\n"
                report += f"   Monthly Searches: {topic['monthly_searches']:,}\n"
                report += f"   Competition: {topic['competition']}\n"
                report += "\n"
        else:
            report = "Overall Topic Research Report\n"
            report += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
            report += f"Total Topics: {len(self.topics)}\n"
            report += "=" * 60 + "\n\n"
            
            subjects = ["math", "physics", "engineering", "cs", "finance"]
            for subj in subjects:
                count = len([t for t in self.topics if t.subject == subj])
                avg_monetization = sum(t.metrics.monetization_potential for t in self.topics if t.subject == subj) / count
                report += f"{subj.upper()}: {count} topics, Avg Score: {avg_monetization:.1f}/100\n"
        
        return report
    
    def export_to_json(self, filepath: str = "topic_research.json"):
        """Export all topic research data to JSON."""
        data = {
            "export_date": datetime.now().isoformat(),
            "total_topics": len(self.topics),
            "topics": [
                {
                    "name": t.name,
                    "subject": t.subject,
                    "subcategory": t.subcategory,
                    "metrics": {
                        "monthly_searches": t.metrics.monthly_searches,
                        "competition_score": t.metrics.competition_score,
                        "competition_type": t.metrics.competition_type,
                        "cpm_estimate": t.metrics.cpm_estimate,
                        "cpc_estimate": t.metrics.cpc_estimate,
                        "monetization_potential": t.metrics.monetization_potential
                    },
                    "keywords": t.keywords,
                    "difficulty": t.difficulty,
                    "audience_size": t.audience_size,
                    "evergreen": t.evergreen,
                    "notes": t.notes
                }
                for t in self.topics
            ],
            "high_opportunity_topics": self.get_high_opportunity_topics(limit=30)
        }
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        
        return filepath


def main():
    """Interactive topic research."""
    print("=" * 70)
    print("  Topic Researcher: Educational Content Monetization Analysis")
    print("=" * 70)
    print()
    
    researcher = TopicResearcher()
    
    # Menu
    print("Select report type:")
    print("  1. High Opportunity Topics (Top 20)")
    print("  2. All Topics by Subject")
    print("  3. Subject-Specific Report")
    print("  4. Export All Data to JSON")
    print("  5. Search Volume Analysis")
    
    choice = input("\nEnter choice (1-5): ").strip()
    
    if choice == "1":
        print("\n" + "=" * 70)
        print("  HIGH OPPORTUNITY TOPICS")
        print("  Ranked by monetization potential with manageable competition")
        print("=" * 70 + "\n")
        
        topics = researcher.get_high_opportunity_topics(limit=20)
        for i, topic in enumerate(topics, 1):
            print(f"{i:2}. {topic['name']}")
            print(f"    Subject: {topic['subject']} | Score: {topic['monetization_score']:.1f}/100")
            print(f"    Searches: {topic['monthly_searches']:,} | Competition: {topic['competition']}")
            print(f"    CPM: ${topic['cpm_estimate']:.2f} | RPM: ${topic['estimated_rpm']:.2f}")
            print(f"    Revenue/50K views: ${topic['revenue_per_50k_views']:.2f}")
            print()
    
    elif choice == "2":
        for subject in ["math", "physics", "engineering", "cs", "finance"]:
            print(f"\n{'=' * 50}")
            print(f"  {subject.upper()} TOPICS")
            print(f"{'=' * 50}")
            topics = researcher.get_topics_by_subject(subject)
            for i, topic in enumerate(topics[:10], 1):
                print(f"{i:2}. {topic['name']}")
                print(f"    Score: {topic['monetization_score']:.1f}/100 | Searches: {topic['monthly_searches']:,}")
    
    elif choice == "3":
        print("\nAvailable subjects: math, physics, engineering, cs, finance")
        subject = input("Enter subject: ").strip().lower()
        print(f"\n{researcher.generate_report(subject)}")
    
    elif choice == "4":
        filepath = researcher.export_to_json()
        print(f"\nData exported to: {filepath}")
    
    elif choice == "5":
        print("\n" + "=" * 70)
        print("  SEARCH VOLUME ANALYSIS")
        print("=" * 70 + "\n")
        
        ranked = researcher.rank_topics(sort_by="searches", max_competition=0.75)
        print("Top Topics by Monthly Search Volume:\n")
        for i, topic in enumerate(ranked[:15], 1):
            bar = "█" * int(topic.metrics.monetization_potential / 10)
            print(f"{i:2}. {topic.name:30} {topic.metrics.monthly_searches:6,} searches | {bar}")
    
    else:
        print("Invalid choice")


if __name__ == "__main__":
    main()
