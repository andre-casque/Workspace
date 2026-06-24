"""
CV Analyzer module for intelligent analysis and suggestions.
"""
import re
from typing import List, Dict, Any, Tuple
from collections import Counter


class CVAnalyzer:
    """Analyzes CV content and provides intelligent suggestions."""
    
    # Common keywords for different domains
    TECH_KEYWORDS = {
        'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'go', 'rust', 'php',
        'react', 'angular', 'vue', 'node', 'django', 'flask', 'spring', 'laravel',
        'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'linux', 'git', 'sql', 'nosql',
        'machine learning', 'ai', 'data science', 'tensorflow', 'pytorch', 'pandas',
        'html', 'css', 'bootstrap', 'tailwind', 'sass', 'less'
    }
    
    MANAGEMENT_KEYWORDS = {
        'project management', 'agile', 'scrum', 'kanban', 'team leadership',
        'stakeholder management', 'budget', 'planning', 'strategy', 'roadmap'
    }
    
    SOFT_SKILLS_KEYWORDS = {
        'communication', 'collaboration', 'problem solving', 'critical thinking',
        'adaptability', 'creativity', 'time management', 'organization',
        'leadership', 'teamwork', 'negotiation', 'conflict resolution'
    }
    
    ACTION_VERBS = {
        'developed', 'implemented', 'designed', 'built', 'created', 'managed',
        'led', 'optimized', 'improved', 'increased', 'reduced', 'automated',
        'resolved', 'analyzed', 'planned', 'coordinated', 'collaborated',
        'mentored', 'trained', 'achieved', 'delivered', 'launched'
    }
    
    METRIC_PATTERNS = [
        r'\d+%',  # Percentages
        r'\d+\.?\d*[xX]',  # Multipliers (e.g., 2x, 10x)
        r'\d+\.?\d*[MK]',  # Thousands/Millions (e.g., 1K, 1.5M)
        r'\$\d+',  # Currency
        r'\d+\.?\d*\s*(seconds?|minutes?|hours?|days?|weeks?|months?|years?)',  # Time units
        r'\d+\.?\d*\s*(users?|customers?|clients?|visitors?)',  # User counts
        r'\d+\.?\d*\s*(revenue|sales|profit|cost)',  # Financial metrics
    ]
    
    def __init__(self):
        pass
    
    def analyze_skills(self, cv_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze skills section and provide insights."""
        skills = cv_data.get('skills', [])
        experiences = cv_data.get('experiences', [])
        
        # Extract all skills
        all_skills = []
        for skill in skills:
            all_skills.append(skill.get('name', '').lower())
        
        for exp in experiences:
            all_skills.extend([s.lower() for s in exp.get('skills', [])])
        
        # Categorize skills
        technical_skills = []
        management_skills = []
        soft_skills = []
        other_skills = []
        
        for skill in all_skills:
            if skill in self.TECH_KEYWORDS:
                technical_skills.append(skill)
            elif skill in self.MANAGEMENT_KEYWORDS:
                management_skills.append(skill)
            elif skill in self.SOFT_SKILLS_KEYWORDS:
                soft_skills.append(skill)
            else:
                other_skills.append(skill)
        
        return {
            'total_skills': len(all_skills),
            'unique_skills': len(set(all_skills)),
            'technical_skills': [s.title() for s in set(technical_skills)],
            'management_skills': [s.title() for s in set(management_skills)],
            'soft_skills': [s.title() for s in set(soft_skills)],
            'other_skills': [s.title() for s in set(other_skills)],
            'skill_distribution': {
                'Technical': len(set(technical_skills)),
                'Management': len(set(management_skills)),
                'Soft Skills': len(set(soft_skills)),
                'Other': len(set(other_skills))
            }
        }
    
    def analyze_experience(self, cv_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze experience section and provide insights."""
        experiences = cv_data.get('experiences', [])
        
        if not experiences:
            return {
                'total_experience_years': 0,
                'companies': [],
                'positions': [],
                'suggestions': ['Add work experience to your CV']
            }
        
        # Calculate total experience
        total_months = 0
        for exp in experiences:
            start_date = exp.get('start_date', None)
            end_date = exp.get('end_date', None)
            
            if start_date:
                from datetime import date
                end = end_date if end_date else date.today()
                if isinstance(start_date, str):
                    try:
                        start_date = date.fromisoformat(start_date)
                    except:
                        continue
                months = (end.year - start_date.year) * 12 + (end.month - start_date.month)
                total_months += max(0, months)
        
        total_years = round(total_months / 12, 1)
        
        # Extract companies and positions
        companies = [exp.get('company', '') for exp in experiences]
        positions = [exp.get('position', '') for exp in experiences]
        
        # Check for action verbs in descriptions
        action_verbs_found = []
        for exp in experiences:
            description = exp.get('description', '') or ''
            achievements = exp.get('achievements', [])
            all_text = f"{description} {' '.join(achievements)}".lower()
            
            for verb in self.ACTION_VERBS:
                if verb in all_text:
                    action_verbs_found.append(verb)
        
        # Check for metrics
        metrics_found = []
        for exp in experiences:
            description = exp.get('description', '') or ''
            achievements = exp.get('achievements', [])
            all_text = f"{description} {' '.join(achievements)}"
            
            for pattern in self.METRIC_PATTERNS:
                matches = re.findall(pattern, all_text, re.IGNORECASE)
                metrics_found.extend(matches)
        
        # Generate suggestions
        suggestions = []
        
        if not action_verbs_found:
            suggestions.append(
                "Use more action verbs (e.g., 'developed', 'led', 'optimized') to describe your achievements. "
                "This makes your contributions more impactful."
            )
        
        if not metrics_found:
            suggestions.append(
                "Add quantifiable metrics to your achievements (e.g., 'Increased sales by 30%', "
                "'Reduced load time by 50%'). This helps demonstrate your impact."
            )
        
        if len(companies) < 2 and total_years < 1:
            suggestions.append(
                "Consider adding more work experience or internships to strengthen your CV."
            )
        
        if len(set(positions)) == 1 and len(positions) > 1:
            suggestions.append(
                "You've held the same position at multiple companies. Highlight your career progression "
                "or different responsibilities at each role."
            )
        
        return {
            'total_experience_years': total_years,
            'companies': companies,
            'positions': positions,
            'action_verbs_found': len(set(action_verbs_found)),
            'metrics_found': len(metrics_found),
            'suggestions': suggestions
        }
    
    def analyze_education(self, cv_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze education section and provide insights."""
        educations = cv_data.get('educations', [])
        
        if not educations:
            return {
                'has_education': False,
                'highest_degree': None,
                'suggestions': ['Add education information to your CV']
            }
        
        degrees = [edu.get('degree', '') for edu in educations]
        institutions = [edu.get('institution', '') for edu in educations]
        gpas = [edu.get('gpa', None) for edu in educations if edu.get('gpa', None)]
        
        suggestions = []
        
        if not gpas and any(edu.get('gpa', None) is None for edu in educations):
            suggestions.append(
                "Consider adding your GPA if it's strong (typically 3.5+ or equivalent)."
            )
        
        if len(educations) == 1:
            suggestions.append(
                "If you have relevant certifications or online courses, consider adding them."
            )
        
        return {
            'has_education': True,
            'degrees': degrees,
            'institutions': institutions,
            'gpas': gpas,
            'suggestions': suggestions
        }
    
    def analyze_summary(self, cv_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze the summary section and provide insights."""
        summary = cv_data.get('personal_info', {}).get('summary', '') or ''
        
        if not summary:
            return {
                'has_summary': False,
                'length': 0,
                'suggestions': [
                    "Add a professional summary (2-4 sentences) at the top of your CV. "
                    "This should highlight your key skills, experience, and career goals."
                ]
            }
        
        word_count = len(summary.split())
        suggestions = []
        
        if word_count < 20:
            suggestions.append(
                "Your summary is too short. Aim for 2-4 sentences (50-150 words) that "
                "clearly communicate your value proposition."
            )
        elif word_count > 150:
            suggestions.append(
                "Your summary is too long. Keep it concise (50-150 words) and focused "
                "on your most relevant qualifications."
            )
        
        # Check for keywords
        keywords_found = []
        for keyword in self.TECH_KEYWORDS | self.MANAGEMENT_KEYWORDS:
            if keyword in summary.lower():
                keywords_found.append(keyword)
        
        if len(keywords_found) < 2:
            suggestions.append(
                "Include more relevant keywords in your summary to help with ATS (Applicant "
                "Tracking Systems) and to quickly communicate your expertise."
            )
        
        return {
            'has_summary': True,
            'length': word_count,
            'keywords_found': len(keywords_found),
            'suggestions': suggestions
        }
    
    def get_overall_score(self, cv_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate an overall CV score and provide comprehensive feedback."""
        score = 100  # Start with perfect score
        feedback = []
        
        # Analyze each section
        skills_analysis = self.analyze_skills(cv_data)
        experience_analysis = self.analyze_experience(cv_data)
        education_analysis = self.analyze_education(cv_data)
        summary_analysis = self.analyze_summary(cv_data)
        
        # Deduct points for missing or weak sections
        if not cv_data.get('personal_info', {}).get('summary'):
            score -= 10
            feedback.append("Missing professional summary (-10 points)")
        
        if not cv_data.get('experiences'):
            score -= 25
            feedback.append("Missing work experience (-25 points)")
        else:
            if experience_analysis['total_experience_years'] < 1:
                score -= 10
                feedback.append("Limited work experience (-10 points)")
            if not experience_analysis['metrics_found']:
                score -= 10
                feedback.append("No quantifiable achievements in experience (-10 points)")
        
        if not cv_data.get('educations'):
            score -= 10
            feedback.append("Missing education information (-10 points)")
        
        if not cv_data.get('skills'):
            score -= 10
            feedback.append("Missing skills section (-10 points)")
        else:
            if skills_analysis['unique_skills'] < 5:
                score -= 5
                feedback.append("Limited skills listed (-5 points)")
        
        # Check for contact information
        personal_info = cv_data.get('personal_info', {})
        if not personal_info.get('email'):
            score -= 10
            feedback.append("Missing email address (-10 points)")
        if not personal_info.get('phone') and not personal_info.get('linkedin'):
            score -= 5
            feedback.append("Missing phone or LinkedIn (-5 points)")
        
        # Ensure score is between 0 and 100
        score = max(0, min(100, score))
        
        # Determine grade
        if score >= 90:
            grade = "Excellent"
        elif score >= 80:
            grade = "Very Good"
        elif score >= 70:
            grade = "Good"
        elif score >= 60:
            grade = "Fair"
        else:
            grade = "Needs Improvement"
        
        return {
            'score': score,
            'grade': grade,
            'feedback': feedback,
            'skills_analysis': skills_analysis,
            'experience_analysis': experience_analysis,
            'education_analysis': education_analysis,
            'summary_analysis': summary_analysis
        }
    
    def suggest_improvements(self, cv_data: Dict[str, Any]) -> List[str]:
        """Generate a list of actionable improvement suggestions."""
        analysis = self.get_overall_score(cv_data)
        suggestions = []
        
        # Add suggestions from each analysis
        suggestions.extend(analysis['skills_analysis'].get('suggestions', []))
        suggestions.extend(analysis['experience_analysis'].get('suggestions', []))
        suggestions.extend(analysis['education_analysis'].get('suggestions', []))
        suggestions.extend(analysis['summary_analysis'].get('suggestions', []))
        
        # Add general suggestions
        if analysis['score'] < 80:
            suggestions.append(
                "Review your CV for consistency in formatting, verb tense, and date formats."
            )
        
        if analysis['experience_analysis']['total_experience_years'] > 5:
            suggestions.append(
                "Consider creating a shorter 'Recent Experience' section and a separate "
                "'Earlier Experience' section to save space."
            )
        
        # Remove duplicates while preserving order
        seen = set()
        unique_suggestions = []
        for suggestion in suggestions:
            if suggestion not in seen:
                seen.add(suggestion)
                unique_suggestions.append(suggestion)
        
        return unique_suggestions
