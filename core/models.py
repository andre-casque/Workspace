"""
Pydantic models for CV data structure.
"""
from typing import List, Optional, Dict, Any
from datetime import date
from pydantic import BaseModel, Field, validator


class PersonalInfo(BaseModel):
    """Personal information section of the CV."""
    first_name: str = Field(..., description="First name")
    last_name: str = Field(..., description="Last name")
    email: str = Field(..., description="Email address")
    phone: Optional[str] = Field(None, description="Phone number")
    address: Optional[str] = Field(None, description="Physical address")
    linkedin: Optional[str] = Field(None, description="LinkedIn profile URL")
    github: Optional[str] = Field(None, description="GitHub profile URL")
    portfolio: Optional[str] = Field(None, description="Portfolio website URL")
    summary: Optional[str] = Field(None, description="Professional summary")

    @validator('email')
    def validate_email(cls, v):
        if '@' not in v:
            raise ValueError("Invalid email address")
        return v


class Experience(BaseModel):
    """Work experience entry."""
    company: str = Field(..., description="Company name")
    position: str = Field(..., description="Job position")
    start_date: date = Field(..., description="Start date")
    end_date: Optional[date] = Field(None, description="End date (None for current)")
    location: Optional[str] = Field(None, description="Location")
    description: Optional[str] = Field(None, description="Job description")
    achievements: List[str] = Field(default_factory=list, description="List of achievements")
    skills: List[str] = Field(default_factory=list, description="Skills used in this role")

    @property
    def is_current(self) -> bool:
        return self.end_date is None

    @property
    def duration(self) -> str:
        """Calculate duration of the experience."""
        end = self.end_date or date.today()
        years = end.year - self.start_date.year
        months = end.month - self.start_date.month
        if months < 0:
            years -= 1
            months += 12
        
        if years == 0:
            return f"{months} mois"
        elif months == 0:
            return f"{years} an{'s' if years > 1 else ''}"
        else:
            return f"{years} an{'s' if years > 1 else ''} {months} mois"


class Education(BaseModel):
    """Education entry."""
    institution: str = Field(..., description="Institution name")
    degree: str = Field(..., description="Degree obtained")
    field_of_study: str = Field(..., description="Field of study")
    start_date: date = Field(..., description="Start date")
    end_date: Optional[date] = Field(None, description="End date (None for ongoing)")
    gpa: Optional[float] = Field(None, description="GPA (if applicable)")
    honors: Optional[str] = Field(None, description="Honors or awards")
    courses: List[str] = Field(default_factory=list, description="Relevant courses")


class Skill(BaseModel):
    """Skill entry."""
    name: str = Field(..., description="Skill name")
    category: str = Field(default="Technical", description="Skill category")
    level: str = Field(default="Intermediate", description="Proficiency level")
    
    @validator('level')
    def validate_level(cls, v):
        valid_levels = ["Beginner", "Intermediate", "Advanced", "Expert"]
        if v not in valid_levels:
            raise ValueError(f"Level must be one of {valid_levels}")
        return v


class Project(BaseModel):
    """Project entry."""
    name: str = Field(..., description="Project name")
    description: str = Field(..., description="Project description")
    start_date: Optional[date] = Field(None, description="Start date")
    end_date: Optional[date] = Field(None, description="End date")
    url: Optional[str] = Field(None, description="Project URL")
    technologies: List[str] = Field(default_factory=list, description="Technologies used")
    achievements: List[str] = Field(default_factory=list, description="Project achievements")


class Section(BaseModel):
    """Generic section for custom content."""
    title: str = Field(..., description="Section title")
    content: List[str] = Field(default_factory=list, description="Section content lines")


class CV(BaseModel):
    """Main CV model containing all sections."""
    personal_info: PersonalInfo = Field(..., description="Personal information")
    experiences: List[Experience] = Field(default_factory=list, description="Work experiences")
    educations: List[Education] = Field(default_factory=list, description="Education entries")
    skills: List[Skill] = Field(default_factory=list, description="Skills")
    projects: List[Project] = Field(default_factory=list, description="Projects")
    sections: List[Section] = Field(default_factory=list, description="Custom sections")
    theme: str = Field(default="modern", description="CV theme")
    language: str = Field(default="fr", description="CV language")

    @property
    def all_skills(self) -> List[str]:
        """Get all unique skills from experiences and skills section."""
        skill_set = set()
        for exp in self.experiences:
            skill_set.update(exp.skills)
        for skill in self.skills:
            skill_set.add(skill.name)
        return sorted(list(skill_set))

    @property
    def total_experience_years(self) -> float:
        """Calculate total years of experience."""
        total_months = 0
        for exp in self.experiences:
            end = exp.end_date or date.today()
            months = (end.year - exp.start_date.year) * 12 + (end.month - exp.start_date.month)
            total_months += max(0, months)
        return round(total_months / 12, 1)

    def to_dict(self) -> Dict[str, Any]:
        """Convert CV to dictionary for template rendering."""
        return self.model_dump()
