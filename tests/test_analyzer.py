"""
Tests for CV analyzer.
"""
from datetime import date
from core.models import CV, PersonalInfo, Experience, Education, Skill
from core.analyzer import CVAnalyzer


def test_analyze_skills():
    """Test skills analysis."""
    cv = CV(
        personal_info=PersonalInfo(
            first_name="John",
            last_name="Doe",
            email="john@example.com"
        ),
        skills=[
            Skill(name="Python", category="Programming", level="Advanced"),
            Skill(name="JavaScript", category="Programming", level="Expert"),
            Skill(name="Project Management", category="Management", level="Intermediate")
        ],
        experiences=[
            Experience(
                company="Tech Corp",
                position="Developer",
                start_date=date(2020, 1, 1),
                end_date=date(2022, 1, 1),
                skills=["Python", "Django", "React"]
            )
        ]
    )
    
    analyzer = CVAnalyzer()
    analysis = analyzer.analyze_skills(cv.to_dict())
    
    assert analysis['total_skills'] == 6  # 3 from skills + 3 from experience
    assert analysis['unique_skills'] == 5  # Python appears twice
    assert "Python" in analysis['technical_skills'] or "python" in [s.lower() for s in analysis['technical_skills']]
    assert "Project Management" in analysis['management_skills'] or "project management" in [s.lower() for s in analysis['management_skills']]


def test_analyze_experience():
    """Test experience analysis."""
    cv = CV(
        personal_info=PersonalInfo(
            first_name="John",
            last_name="Doe",
            email="john@example.com"
        ),
        experiences=[
            Experience(
                company="Tech Corp",
                position="Developer",
                start_date=date(2020, 1, 1),
                end_date=date(2022, 1, 1),
                description="Developed software using Python and Django",
                achievements=["Built a great app", "Improved performance by 50%"]
            ),
            Experience(
                company="Web Inc",
                position="Designer",
                start_date=date(2018, 1, 1),
                end_date=date(2020, 1, 1),
                description="Designed user interfaces",
                achievements=["Created beautiful designs"]
            )
        ]
    )
    
    analyzer = CVAnalyzer()
    analysis = analyzer.analyze_experience(cv.to_dict())
    
    assert analysis['total_experience_years'] == 4.0
    assert len(analysis['companies']) == 2
    assert len(analysis['positions']) == 2
    assert analysis['metrics_found'] >= 1  # "50%" should be found


def test_analyze_education():
    """Test education analysis."""
    cv = CV(
        personal_info=PersonalInfo(
            first_name="John",
            last_name="Doe",
            email="john@example.com"
        ),
        educations=[
            Education(
                institution="University",
                degree="Master",
                field_of_study="Computer Science",
                start_date=date(2018, 9, 1),
                end_date=date(2020, 6, 1),
                gpa=3.8
            )
        ]
    )
    
    analyzer = CVAnalyzer()
    analysis = analyzer.analyze_education(cv.to_dict())
    
    assert analysis['has_education'] is True
    assert len(analysis['degrees']) == 1
    assert analysis['degrees'][0] == "Master"
    assert len(analysis['gpas']) == 1
    assert analysis['gpas'][0] == 3.8


def test_analyze_summary():
    """Test summary analysis."""
    cv = CV(
        personal_info=PersonalInfo(
            first_name="John",
            last_name="Doe",
            email="john@example.com",
            summary="Experienced developer with skills in Python and JavaScript"
        )
    )
    
    analyzer = CVAnalyzer()
    analysis = analyzer.analyze_summary(cv.to_dict())
    
    assert analysis['has_summary'] is True
    assert analysis['length'] > 0
    assert analysis['keywords_found'] >= 2  # Python and JavaScript


def test_get_overall_score():
    """Test overall score calculation."""
    cv = CV(
        personal_info=PersonalInfo(
            first_name="John",
            last_name="Doe",
            email="john@example.com",
            summary="Experienced developer"
        ),
        experiences=[
            Experience(
                company="Tech Corp",
                position="Developer",
                start_date=date(2020, 1, 1),
                end_date=date(2022, 1, 1),
                description="Developed software",
                achievements=["Built a great app", "Improved performance by 50%"]
            )
        ],
        educations=[
            Education(
                institution="University",
                degree="Master",
                field_of_study="Computer Science",
                start_date=date(2018, 9, 1),
                end_date=date(2020, 6, 1)
            )
        ],
        skills=[
            Skill(name="Python", category="Programming", level="Advanced"),
            Skill(name="JavaScript", category="Programming", level="Expert"),
            Skill(name="React", category="Frontend", level="Advanced")
        ]
    )
    
    analyzer = CVAnalyzer()
    analysis = analyzer.get_overall_score(cv.to_dict())
    
    assert analysis['score'] > 0
    assert analysis['grade'] in ["Excellent", "Very Good", "Good", "Fair", "Needs Improvement"]
    assert len(analysis['feedback']) >= 0


def test_suggest_improvements():
    """Test improvement suggestions."""
    cv = CV(
        personal_info=PersonalInfo(
            first_name="John",
            last_name="Doe",
            email="john@example.com"
        ),
        experiences=[
            Experience(
                company="Tech Corp",
                position="Developer",
                start_date=date(2020, 1, 1),
                end_date=date(2022, 1, 1),
                description="Worked on projects"
            )
        ]
    )
    
    analyzer = CVAnalyzer()
    suggestions = analyzer.suggest_improvements(cv.to_dict())
    
    assert len(suggestions) > 0
    assert any("quantifiable" in s.lower() or "metrics" in s.lower() for s in suggestions)


def test_empty_cv_analysis():
    """Test analysis of empty CV."""
    cv = CV(
        personal_info=PersonalInfo(
            first_name="John",
            last_name="Doe",
            email="john@example.com"
        )
    )
    
    analyzer = CVAnalyzer()
    analysis = analyzer.get_overall_score(cv.to_dict())
    
    # Should have low score due to missing sections
    assert analysis['score'] < 100
    assert len(analysis['feedback']) > 0
