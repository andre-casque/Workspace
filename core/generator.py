"""
CV Generator module for creating PDF and HTML outputs.
"""
import os
from typing import Optional, Dict, Any
from datetime import date
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, Template
from fpdf import FPDF
import html


class CVGenerator:
    """Generates CV in various formats (HTML, PDF)."""
    
    def __init__(self, templates_dir: str = "templates"):
        self.templates_dir = Path(templates_dir)
        self.env = Environment(loader=FileSystemLoader(self.templates_dir))
        
    def _get_template(self, theme: str = "modern") -> Template:
        """Load the appropriate template based on theme."""
        template_file = f"{theme}.html.j2"
        if not (self.templates_dir / template_file).exists():
            template_file = "modern.html.j2"  # Fallback to default
        return self.env.get_template(template_file)
    
    def generate_html(self, cv_data: Dict[str, Any], theme: str = "modern", output_path: str = "output/cv.html") -> str:
        """Generate HTML CV from template."""
        # Add computed properties to cv_data for template rendering
        cv_data_with_computed = dict(cv_data)
        
        # Calculate total experience years
        total_months = 0
        for exp in cv_data.get('experiences', []):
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
        
        cv_data_with_computed['total_experience_years'] = round(total_months / 12, 1)
        
        # Calculate all skills
        skill_set = set()
        for exp in cv_data.get('experiences', []):
            skill_set.update(exp.get('skills', []))
        for skill in cv_data.get('skills', []):
            skill_set.add(skill.get('name', ''))
        cv_data_with_computed['all_skills'] = sorted(list(skill_set))
        
        template = self._get_template(theme)
        html_content = template.render(cv=cv_data_with_computed)
        
        # Ensure output directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Save to file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return html_content
    
    def generate_pdf(self, cv_data: Dict[str, Any], theme: str = "modern", output_path: str = "output/cv.pdf") -> None:
        """Generate PDF CV using FPDF."""
        # For now, we'll use a simple PDF generation
        # In the future, we can use html2pdf or weasyprint for better rendering
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        
        # Title
        personal_info = cv_data.get('personal_info', {})
        full_name = f"{personal_info.get('first_name', '')} {personal_info.get('last_name', '')}"
        pdf.set_font("Arial", 'B', 20)
        pdf.cell(0, 10, txt=full_name, ln=True, align='C')
        pdf.ln(10)
        
        # Contact info
        pdf.set_font("Arial", size=12)
        contact_lines = []
        if personal_info.get('email'):
            contact_lines.append(f"Email: {personal_info['email']}")
        if personal_info.get('phone'):
            contact_lines.append(f"Phone: {personal_info['phone']}")
        if personal_info.get('linkedin'):
            contact_lines.append(f"LinkedIn: {personal_info['linkedin']}")
        
        for line in contact_lines:
            pdf.cell(0, 10, txt=line, ln=True)
        pdf.ln(5)
        
        # Summary
        if personal_info.get('summary'):
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(0, 10, txt="Summary", ln=True)
            pdf.set_font("Arial", size=12)
            pdf.multi_cell(0, 10, txt=personal_info['summary'])
            pdf.ln(5)
        
        # Experiences
        experiences = cv_data.get('experiences', [])
        if experiences:
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(0, 10, txt="Experiences", ln=True)
            pdf.set_font("Arial", size=12)
            
            for exp in experiences:
                pdf.set_font("Arial", 'B', 12)
                pdf.cell(0, 10, txt=f"{exp.get('position', '')} - {exp.get('company', '')}", ln=True)
                pdf.set_font("Arial", size=10)
                
                # Dates
                start_date = exp.get('start_date', '')
                end_date = exp.get('end_date', 'Present')
                pdf.cell(0, 10, txt=f"{start_date} - {end_date}", ln=True)
                
                # Description
                if exp.get('description'):
                    pdf.multi_cell(0, 10, txt=exp['description'])
                
                # Achievements
                if exp.get('achievements'):
                    for achievement in exp['achievements']:
                        pdf.cell(0, 10, txt=f"- {achievement}", ln=True)
                pdf.ln(5)
        
        # Education
        educations = cv_data.get('educations', [])
        if educations:
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(0, 10, txt="Education", ln=True)
            pdf.set_font("Arial", size=12)
            
            for edu in educations:
                pdf.set_font("Arial", 'B', 12)
                pdf.cell(0, 10, txt=f"{edu.get('degree', '')} - {edu.get('institution', '')}", ln=True)
                pdf.set_font("Arial", size=10)
                
                start_date = edu.get('start_date', '')
                end_date = edu.get('end_date', 'Present')
                pdf.cell(0, 10, txt=f"{start_date} - {end_date}", ln=True)
                
                if edu.get('field_of_study'):
                    pdf.cell(0, 10, txt=f"Field: {edu['field_of_study']}", ln=True)
                
                if edu.get('gpa'):
                    pdf.cell(0, 10, txt=f"GPA: {edu['gpa']}", ln=True)
                pdf.ln(5)
        
        # Skills
        skills = cv_data.get('skills', [])
        if skills:
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(0, 10, txt="Skills", ln=True)
            pdf.set_font("Arial", size=12)
            
            # Group by category
            categories = {}
            for skill in skills:
                category = skill.get('category', 'Other')
                if category not in categories:
                    categories[category] = []
                categories[category].append(skill.get('name', ''))
            
            for category, skill_list in categories.items():
                pdf.set_font("Arial", 'B', 12)
                pdf.cell(0, 10, txt=category, ln=True)
                pdf.set_font("Arial", size=10)
                pdf.cell(0, 10, txt=", ".join(skill_list), ln=True)
                pdf.ln(2)
        
        # Save PDF
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        pdf.output(output_path)
    
    def generate_markdown(self, cv_data: Dict[str, Any], output_path: str = "output/cv.md") -> str:
        """Generate Markdown CV."""
        lines = []
        
        # Header
        personal_info = cv_data.get('personal_info', {})
        lines.append(f"# {personal_info.get('first_name', '')} {personal_info.get('last_name', '')}")
        lines.append("")
        
        # Contact
        contact_lines = []
        if personal_info.get('email'):
            contact_lines.append(f"📧 {personal_info['email']}")
        if personal_info.get('phone'):
            contact_lines.append(f"📞 {personal_info['phone']}")
        if personal_info.get('linkedin'):
            contact_lines.append(f"🔗 [LinkedIn]({personal_info['linkedin']})")
        if personal_info.get('github'):
            contact_lines.append(f"🐙 [GitHub]({personal_info['github']})")
        if personal_info.get('portfolio'):
            contact_lines.append(f"🌐 [Portfolio]({personal_info['portfolio']})")
        
        if contact_lines:
            lines.append("## Contact")
            lines.append("")
            for line in contact_lines:
                lines.append(f"- {line}")
            lines.append("")
        
        # Summary
        if personal_info.get('summary'):
            lines.append("## Summary")
            lines.append("")
            lines.append(personal_info['summary'])
            lines.append("")
        
        # Experiences
        experiences = cv_data.get('experiences', [])
        if experiences:
            lines.append("## Experiences")
            lines.append("")
            for exp in experiences:
                lines.append(f"### {exp.get('position', '')} @ {exp.get('company', '')}")
                start_date = exp.get('start_date', '')
                end_date = exp.get('end_date', 'Present')
                lines.append(f"**{start_date} - {end_date}** | {exp.get('location', '')}")
                
                if exp.get('description'):
                    lines.append("")
                    lines.append(exp['description'])
                
                if exp.get('achievements'):
                    lines.append("")
                    lines.append("**Achievements:**")
                    for achievement in exp['achievements']:
                        lines.append(f"- {achievement}")
                
                if exp.get('skills'):
                    lines.append("")
                    lines.append(f"**Skills:** {', '.join(exp['skills'])}")
                lines.append("")
        
        # Education
        educations = cv_data.get('educations', [])
        if educations:
            lines.append("## Education")
            lines.append("")
            for edu in educations:
                lines.append(f"### {edu.get('degree', '')} - {edu.get('institution', '')}")
                start_date = edu.get('start_date', '')
                end_date = edu.get('end_date', 'Present')
                lines.append(f"**{start_date} - {end_date}** | {edu.get('field_of_study', '')}")
                
                if edu.get('gpa'):
                    lines.append(f"GPA: {edu['gpa']}")
                if edu.get('honors'):
                    lines.append(f"Honors: {edu['honors']}")
                if edu.get('courses'):
                    lines.append("")
                    lines.append("**Relevant Courses:**")
                    for course in edu['courses']:
                        lines.append(f"- {course}")
                lines.append("")
        
        # Skills
        skills = cv_data.get('skills', [])
        if skills:
            lines.append("## Skills")
            lines.append("")
            categories = {}
            for skill in skills:
                category = skill.get('category', 'Other')
                if category not in categories:
                    categories[category] = []
                categories[category].append(skill.get('name', ''))
            
            for category, skill_list in categories.items():
                lines.append(f"### {category}")
                lines.append("")
                for skill_name in skill_list:
                    lines.append(f"- {skill_name}")
                lines.append("")
        
        # Projects
        projects = cv_data.get('projects', [])
        if projects:
            lines.append("## Projects")
            lines.append("")
            for project in projects:
                lines.append(f"### {project.get('name', '')}")
                if project.get('url'):
                    lines.append(f"[Link]({project['url']}) | {project.get('technologies', [])}")
                else:
                    lines.append(f"Technologies: {', '.join(project.get('technologies', []))}")
                
                lines.append("")
                lines.append(project.get('description', ''))
                
                if project.get('achievements'):
                    lines.append("")
                    lines.append("**Achievements:**")
                    for achievement in project['achievements']:
                        lines.append(f"- {achievement}")
                lines.append("")
        
        # Custom sections
        sections = cv_data.get('sections', [])
        for section in sections:
            lines.append(f"## {section.get('title', '')}")
            lines.append("")
            for content in section.get('content', []):
                lines.append(f"- {content}")
            lines.append("")
        
        # Join all lines
        markdown_content = "\n".join(lines)
        
        # Save to file
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        return markdown_content
