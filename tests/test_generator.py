"""
Tests for CV generator.
"""
import os
import tempfile
from datetime import date
from pathlib import Path
from core.models import CV, PersonalInfo, Experience, Education, Skill
from core.generator import CVGenerator


def test_html_generation():
    """Test HTML generation."""
    cv = CV(
        personal_info=PersonalInfo(
            first_name="John",
            last_name="Doe",
            email="john@example.com",
            summary="A software developer"
        ),
        experiences=[
            Experience(
                company="Tech Corp",
                position="Developer",
                start_date=date(2020, 1, 1),
                end_date=date(2022, 1, 1),
                description="Developed software",
                achievements=["Built a great app"]
            )
        ],
        skills=[
            Skill(name="Python", category="Programming", level="Advanced")
        ]
    )
    
    generator = CVGenerator()
    
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / "cv.html"
        html_content = generator.generate_html(
            cv.to_dict(),
            theme="modern",
            output_path=str(output_path)
        )
        
        assert output_path.exists()
        assert "John Doe" in html_content
        assert "Tech Corp" in html_content


def test_pdf_generation():
    """Test PDF generation."""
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
            )
        ]
    )
    
    generator = CVGenerator()
    
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / "cv.pdf"
        generator.generate_pdf(
            cv.to_dict(),
            theme="modern",
            output_path=str(output_path)
        )
        
        assert output_path.exists()


def test_markdown_generation():
    """Test Markdown generation."""
    cv = CV(
        personal_info=PersonalInfo(
            first_name="John",
            last_name="Doe",
            email="john@example.com",
            summary="A software developer"
        ),
        experiences=[
            Experience(
                company="Tech Corp",
                position="Developer",
                start_date=date(2020, 1, 1),
                end_date=date(2022, 1, 1),
                description="Developed software",
                achievements=["Built a great app"]
            )
        ],
        skills=[
            Skill(name="Python", category="Programming", level="Advanced")
        ]
    )
    
    generator = CVGenerator()
    
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / "cv.md"
        md_content = generator.generate_markdown(
            cv.to_dict(),
            output_path=str(output_path)
        )
        
        assert output_path.exists()
        assert "# John Doe" in md_content
        assert "## Experiences" in md_content
        assert "Tech Corp" in md_content


def test_template_fallback():
    """Test template fallback to default."""
    cv = CV(
        personal_info=PersonalInfo(
            first_name="John",
            last_name="Doe",
            email="john@example.com"
        )
    )
    
    generator = CVGenerator()
    
    with tempfile.TemporaryDirectory() as tmpdir:
        # Use a non-existent theme
        output_path = Path(tmpdir) / "cv.html"
        html_content = generator.generate_html(
            cv.to_dict(),
            theme="nonexistent",
            output_path=str(output_path)
        )
        
        assert output_path.exists()
        # Should fall back to modern theme
        assert "John Doe" in html_content
