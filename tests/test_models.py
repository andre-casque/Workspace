"""
Tests for CV models.
"""
import pytest
from datetime import date
from core.models import PersonalInfo, Experience, Education, Skill, Project, Section, CV


def test_personal_info():
    """Test PersonalInfo model."""
    info = PersonalInfo(
        first_name="John",
        last_name="Doe",
        email="john.doe@example.com"
    )
    assert info.first_name == "John"
    assert info.last_name == "Doe"
    assert info.email == "john.doe@example.com"
    assert info.phone is None
    assert info.address is None


def test_personal_info_validation():
    """Test PersonalInfo email validation."""
    with pytest.raises(ValueError):
        PersonalInfo(
            first_name="John",
            last_name="Doe",
            email="invalid-email"
        )


def test_experience():
    """Test Experience model."""
    exp = Experience(
        company="Tech Corp",
        position="Developer",
        start_date=date(2020, 1, 1),
        end_date=date(2022, 1, 1)
    )
    assert exp.company == "Tech Corp"
    assert exp.position == "Developer"
    assert exp.start_date == date(2020, 1, 1)
    assert exp.end_date == date(2022, 1, 1)
    assert not exp.is_current


def test_experience_current():
    """Test current experience."""
    exp = Experience(
        company="Tech Corp",
        position="Developer",
        start_date=date(2020, 1, 1),
        end_date=None
    )
    assert exp.is_current


def test_experience_duration():
    """Test experience duration calculation."""
    exp = Experience(
        company="Tech Corp",
        position="Developer",
        start_date=date(2020, 1, 1),
        end_date=date(2022, 1, 1)
    )
    assert exp.duration == "2 ans"


def test_education():
    """Test Education model."""
    edu = Education(
        institution="University",
        degree="Master",
        field_of_study="Computer Science",
        start_date=date(2018, 9, 1),
        end_date=date(2020, 6, 1),
        gpa=3.8
    )
    assert edu.institution == "University"
    assert edu.degree == "Master"
    assert edu.gpa == 3.8


def test_skill():
    """Test Skill model."""
    skill = Skill(
        name="Python",
        category="Programming",
        level="Advanced"
    )
    assert skill.name == "Python"
    assert skill.category == "Programming"
    assert skill.level == "Advanced"


def test_skill_validation():
    """Test Skill level validation."""
    with pytest.raises(ValueError):
        Skill(name="Python", level="Invalid")


def test_project():
    """Test Project model."""
    project = Project(
        name="My Project",
        description="A great project",
        technologies=["Python", "Django"]
    )
    assert project.name == "My Project"
    assert project.technologies == ["Python", "Django"]


def test_section():
    """Test Section model."""
    section = Section(
        title="Certifications",
        content=["Cert 1", "Cert 2"]
    )
    assert section.title == "Certifications"
    assert section.content == ["Cert 1", "Cert 2"]


def test_cv():
    """Test CV model."""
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
                skills=["Python", "Django"]
            )
        ],
        skills=[
            Skill(name="Python", level="Advanced"),
            Skill(name="JavaScript", level="Intermediate")
        ]
    )
    assert cv.personal_info.first_name == "John"
    assert len(cv.experiences) == 1
    assert len(cv.skills) == 2
    assert "Python" in cv.all_skills
    assert "Django" in cv.all_skills


def test_cv_total_experience():
    """Test CV total experience calculation."""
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
                end_date=date(2022, 1, 1)
            ),
            Experience(
                company="Web Inc",
                position="Designer",
                start_date=date(2018, 1, 1),
                end_date=date(2020, 1, 1)
            )
        ]
    )
    assert cv.total_experience_years == 4.0
