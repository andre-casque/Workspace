"""
CLI interface for the CV Generator using Rich.
"""
import json
import yaml
import sys
from pathlib import Path
from datetime import date
from typing import Optional, Dict, Any

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Prompt, Confirm, Select
from rich.text import Text
from rich import box

from core.models import CV, PersonalInfo, Experience, Education, Skill, Project, Section
from core.generator import CVGenerator
from core.analyzer import CVAnalyzer


console = Console()


def print_header():
    """Print the application header."""
    header = Text()
    header.append("\n")
    header.append("  CV Generator  ", style="bold white on blue")
    header.append("\n")
    header.append("  Un générateur de CV intelligent et personnalisable  ", style="dim")
    header.append("\n")
    console.print(Panel(header, box=box.DOUBLE))


def print_menu():
    """Print the main menu."""
    console.print("\n[bold]Menu Principal:[/bold]")
    console.print("1. [green]Créer un nouveau CV[/green]")
    console.print("2. [blue]Générer un CV à partir d'un fichier[/blue]")
    console.print("3. [cyan]Analyser un CV existant[/cyan]")
    console.print("4. [yellow]Voir un exemple[/yellow]")
    console.print("5. [red]Quitter[/red]")


def get_personal_info() -> PersonalInfo:
    """Collect personal information from user input."""
    console.print("\n[bold]Informations Personnelles[/bold]")
    
    first_name = Prompt.ask("Prénom")
    last_name = Prompt.ask("Nom de famille")
    email = Prompt.ask("Email", validate=lambda x: '@' in x or "Adresse email invalide")
    
    phone = Prompt.ask("Téléphone (optionnel)", default="")
    address = Prompt.ask("Adresse (optionnel)", default="")
    linkedin = Prompt.ask("LinkedIn URL (optionnel)", default="")
    github = Prompt.ask("GitHub URL (optionnel)", default="")
    portfolio = Prompt.ask("Portfolio URL (optionnel)", default="")
    summary = Prompt.ask("Résumé professionnel (optionnel)", default="")
    
    return PersonalInfo(
        first_name=first_name,
        last_name=last_name,
        email=email,
        phone=phone if phone else None,
        address=address if address else None,
        linkedin=linkedin if linkedin else None,
        github=github if github else None,
        portfolio=portfolio if portfolio else None,
        summary=summary if summary else None
    )


def get_experience() -> List[Experience]:
    """Collect work experiences from user input."""
    experiences = []
    
    while True:
        console.print("\n[bold]Expérience Professionnelle[/bold]")
        
        company = Prompt.ask("Nom de l'entreprise")
        position = Prompt.ask("Poste occupé")
        
        # Parse dates
        start_date_str = Prompt.ask("Date de début (AAAA-MM-JJ)")
        try:
            start_date = date.fromisoformat(start_date_str)
        except ValueError:
            console.print("[red]Format de date invalide. Utilisez AAAA-MM-JJ[/red]")
            continue
        
        end_date_str = Prompt.ask("Date de fin (AAAA-MM-JJ, laissez vide pour 'Présent')", default="")
        end_date = None
        if end_date_str:
            try:
                end_date = date.fromisoformat(end_date_str)
            except ValueError:
                console.print("[red]Format de date invalide. Utilisez AAAA-MM-JJ[/red]")
                continue
        
        location = Prompt.ask("Lieu (optionnel)", default="")
        description = Prompt.ask("Description (optionnel)", default="")
        
        # Achievements
        achievements = []
        if Confirm.ask("Ajouter des réalisations?"):
            while True:
                achievement = Prompt.ask("Réalisation (laissez vide pour terminer)")
                if not achievement:
                    break
                achievements.append(achievement)
        
        # Skills
        skills = []
        if Confirm.ask("Ajouter des compétences pour cette expérience?"):
            while True:
                skill = Prompt.ask("Compétence (laissez vide pour terminer)")
                if not skill:
                    break
                skills.append(skill)
        
        exp = Experience(
            company=company,
            position=position,
            start_date=start_date,
            end_date=end_date,
            location=location if location else None,
            description=description if description else None,
            achievements=achievements,
            skills=skills
        )
        
        experiences.append(exp)
        
        if not Confirm.ask("Ajouter une autre expérience?"):
            break
    
    return experiences


def get_education() -> List[Education]:
    """Collect education information from user input."""
    educations = []
    
    while True:
        console.print("\n[bold]Formation[/bold]")
        
        institution = Prompt.ask("Établissement")
        degree = Prompt.ask("Diplôme")
        field_of_study = Prompt.ask("Domaine d'étude")
        
        # Parse dates
        start_date_str = Prompt.ask("Date de début (AAAA-MM-JJ)")
        try:
            start_date = date.fromisoformat(start_date_str)
        except ValueError:
            console.print("[red]Format de date invalide. Utilisez AAAA-MM-JJ[/red]")
            continue
        
        end_date_str = Prompt.ask("Date de fin (AAAA-MM-JJ, laissez vide pour 'En cours')", default="")
        end_date = None
        if end_date_str:
            try:
                end_date = date.fromisoformat(end_date_str)
            except ValueError:
                console.print("[red]Format de date invalide. Utilisez AAAA-MM-JJ[/red]")
                continue
        
        gpa_str = Prompt.ask("Moyenne (optionnel)", default="")
        gpa = None
        if gpa_str:
            try:
                gpa = float(gpa_str)
            except ValueError:
                console.print("[red]Moyenne invalide. Utilisez un nombre[/red]")
                continue
        
        honors = Prompt.ask("Distinctions (optionnel)", default="")
        
        courses = []
        if Confirm.ask("Ajouter des cours pertinents?"):
            while True:
                course = Prompt.ask("Cours (laissez vide pour terminer)")
                if not course:
                    break
                courses.append(course)
        
        edu = Education(
            institution=institution,
            degree=degree,
            field_of_study=field_of_study,
            start_date=start_date,
            end_date=end_date,
            gpa=gpa,
            honors=honors if honors else None,
            courses=courses
        )
        
        educations.append(edu)
        
        if not Confirm.ask("Ajouter une autre formation?"):
            break
    
    return educations


def get_skills() -> List[Skill]:
    """Collect skills from user input."""
    skills = []
    
    while True:
        console.print("\n[bold]Compétences[/bold]")
        
        name = Prompt.ask("Nom de la compétence")
        category = Prompt.ask("Catégorie", default="Technical")
        level = Select.ask(
            "Niveau",
            choices=["Beginner", "Intermediate", "Advanced", "Expert"],
            default="Intermediate"
        )
        
        skill = Skill(
            name=name,
            category=category,
            level=level
        )
        
        skills.append(skill)
        
        if not Confirm.ask("Ajouter une autre compétence?"):
            break
    
    return skills


def get_projects() -> List[Project]:
    """Collect projects from user input."""
    projects = []
    
    while True:
        console.print("\n[bold]Projets[/bold]")
        
        name = Prompt.ask("Nom du projet")
        description = Prompt.ask("Description")
        url = Prompt.ask("URL (optionnel)", default="")
        
        technologies = []
        if Confirm.ask("Ajouter des technologies?"):
            while True:
                tech = Prompt.ask("Technologie (laissez vide pour terminer)")
                if not tech:
                    break
                technologies.append(tech)
        
        achievements = []
        if Confirm.ask("Ajouter des réalisations?"):
            while True:
                achievement = Prompt.ask("Réalisation (laissez vide pour terminer)")
                if not achievement:
                    break
                achievements.append(achievement)
        
        project = Project(
            name=name,
            description=description,
            url=url if url else None,
            technologies=technologies,
            achievements=achievements
        )
        
        projects.append(project)
        
        if not Confirm.ask("Ajouter un autre projet?"):
            break
    
    return projects


def get_custom_sections() -> List[Section]:
    """Collect custom sections from user input."""
    sections = []
    
    while True:
        console.print("\n[bold]Section Personnalisée[/bold]")
        
        title = Prompt.ask("Titre de la section")
        
        content = []
        while True:
            line = Prompt.ask("Contenu (laissez vide pour terminer)")
            if not line:
                break
            content.append(line)
        
        section = Section(
            title=title,
            content=content
        )
        
        sections.append(section)
        
        if not Confirm.ask("Ajouter une autre section?"):
            break
    
    return sections


def get_theme() -> str:
    """Select a theme for the CV."""
    return Select.ask(
        "Choisir un thème",
        choices=["modern", "classic"],
        default="modern"
    )


def get_language() -> str:
    """Select a language for the CV."""
    return Select.ask(
        "Choisir une langue",
        choices=["fr", "en"],
        default="fr"
    )


def create_cv_interactive() -> CV:
    """Create a CV through interactive prompts."""
    print_header()
    console.print("\n[bold green]Création d'un nouveau CV[/bold green]")
    
    # Collect all information
    personal_info = get_personal_info()
    experiences = get_experience()
    educations = get_education()
    skills = get_skills()
    projects = get_projects()
    sections = get_custom_sections()
    theme = get_theme()
    language = get_language()
    
    # Create CV object
    cv = CV(
        personal_info=personal_info,
        experiences=experiences,
        educations=educations,
        skills=skills,
        projects=projects,
        sections=sections,
        theme=theme,
        language=language
    )
    
    return cv


def load_cv_from_file(file_path: str) -> CV:
    """Load CV data from a JSON or YAML file."""
    file_path = Path(file_path)
    
    if not file_path.exists():
        console.print(f"[red]Fichier introuvable: {file_path}[/red]")
        sys.exit(1)
    
    # Read file content
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Try to parse as JSON
    try:
        data = json.loads(content)
        return CV(**data)
    except json.JSONDecodeError:
        pass
    
    # Try to parse as YAML
    try:
        data = yaml.safe_load(content)
        return CV(**data)
    except yaml.YAMLError:
        pass
    
    console.print("[red]Fichier invalide. Doit être au format JSON ou YAML[/red]")
    sys.exit(1)


def save_cv_to_file(cv: CV, file_path: str) -> None:
    """Save CV data to a JSON file."""
    file_path = Path(file_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(cv.model_dump(), f, indent=2, ensure_ascii=False)
    
    console.print(f"[green]CV enregistré dans {file_path}[/green]")


def generate_cv(cv: CV, output_format: str = "all", output_dir: str = "output") -> None:
    """Generate CV in specified formats."""
    generator = CVGenerator()
    
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        
        tasks = []
        
        if output_format in ["html", "all"]:
            task = progress.add_task("Génération HTML...", total=None)
            html_path = output_dir / f"cv_{cv.theme}.html"
            generator.generate_html(
                cv.to_dict(),
                theme=cv.theme,
                output_path=str(html_path)
            )
            tasks.append(("HTML", html_path))
        
        if output_format in ["pdf", "all"]:
            task = progress.add_task("Génération PDF...", total=None)
            pdf_path = output_dir / f"cv_{cv.theme}.pdf"
            generator.generate_pdf(
                cv.to_dict(),
                theme=cv.theme,
                output_path=str(pdf_path)
            )
            tasks.append(("PDF", pdf_path))
        
        if output_format in ["md", "markdown", "all"]:
            task = progress.add_task("Génération Markdown...", total=None)
            md_path = output_dir / f"cv_{cv.theme}.md"
            generator.generate_markdown(
                cv.to_dict(),
                output_path=str(md_path)
            )
            tasks.append(("Markdown", md_path))
    
    console.print("\n[bold green]CV généré avec succès![/bold green]")
    for format_name, path in tasks:
        console.print(f"  - [cyan]{format_name}:[/cyan] {path}")


def analyze_cv(cv: CV) -> None:
    """Analyze a CV and display insights."""
    analyzer = CVAnalyzer()
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Analyse du CV...", total=None)
        analysis = analyzer.get_overall_score(cv.to_dict())
    
    # Display overall score
    console.print("\n")
    score_color = "green" if analysis['score'] >= 80 else "yellow" if analysis['score'] >= 60 else "red"
    console.print(Panel(
        f"[bold]Score Global: {analysis['score']}/100[{score_color}]\n[/bold]"
        f"Note: {analysis['grade']}",
        title="Analyse du CV",
        border_style="blue"
    ))
    
    # Display feedback
    if analysis['feedback']:
        console.print("\n[bold]Retours:[/bold]")
        for feedback in analysis['feedback']:
            console.print(f"  - [yellow]{feedback}[/yellow]")
    
    # Display suggestions
    suggestions = analyzer.suggest_improvements(cv.to_dict())
    if suggestions:
        console.print("\n[bold]Suggestions d'amélioration:[/bold]")
        for i, suggestion in enumerate(suggestions, 1):
            console.print(f"  {i}. [cyan]{suggestion}[/cyan]")
    
    # Display detailed analysis
    console.print("\n[bold]Analyse détaillée:[/bold]")
    
    # Experience analysis
    exp_analysis = analysis['experience_analysis']
    console.print(f"\n[bold]Expérience:[/bold]")
    console.print(f"  - Années d'expérience: {exp_analysis['total_experience_years']}")
    console.print(f"  - Entreprises: {len(exp_analysis['companies'])}")
    console.print(f"  - Verbes d'action trouvés: {exp_analysis['action_verbs_found']}")
    console.print(f"  - Métriques trouvées: {exp_analysis['metrics_found']}")
    
    # Skills analysis
    skills_analysis = analysis['skills_analysis']
    console.print(f"\n[bold]Compétences:[/bold]")
    console.print(f"  - Compétences totales: {skills_analysis['total_skills']}")
    console.print(f"  - Compétences uniques: {skills_analysis['unique_skills']}")
    for category, count in skills_analysis['skill_distribution'].items():
        console.print(f"  - {category}: {count}")
    
    # Education analysis
    edu_analysis = analysis['education_analysis']
    if edu_analysis['has_education']:
        console.print(f"\n[bold]Formation:[/bold]")
        console.print(f"  - Diplômes: {len(edu_analysis['degrees'])}")
        if edu_analysis['gpas']:
            console.print(f"  - Moyennes: {', '.join(map(str, edu_analysis['gpas']))}")


def show_example() -> None:
    """Show an example CV."""
    # Create example data
    example_cv = CV(
        personal_info=PersonalInfo(
            first_name="Jean",
            last_name="Dupont",
            email="jean.dupont@example.com",
            phone="+33 1 23 45 67 89",
            linkedin="https://linkedin.com/in/jeandupont",
            github="https://github.com/jeandupont",
            summary="Développeur Full-Stack passionné avec plus de 5 ans d'expérience dans le développement web et mobile."
        ),
        experiences=[
            Experience(
                company="Tech Solutions",
                position="Développeur Full-Stack",
                start_date=date(2020, 1, 15),
                end_date=None,
                location="Paris, France",
                description="Développement d'applications web modernes en utilisant React, Node.js et MongoDB.",
                achievements=[
                    "Augmentation de 40% des performances de l'application",
                    "Réduction de 50% du temps de chargement",
                    "Mise en place d'une architecture microservices"
                ],
                skills=["React", "Node.js", "MongoDB", "TypeScript", "Docker"]
            ),
            Experience(
                company="Web Innovations",
                position="Développeur Frontend",
                start_date=date(2018, 6, 1),
                end_date=date(2019, 12, 31),
                location="Lyon, France",
                description="Création d'interfaces utilisateur réactives et accessibles.",
                achievements=[
                    "Amélioration de l'expérience utilisateur avec une augmentation de 30% du taux de conversion",
                    "Implémentation de tests automatisés réduisant les bugs de 60%"
                ],
                skills=["HTML", "CSS", "JavaScript", "Vue.js", "Bootstrap"]
            )
        ],
        educations=[
            Education(
                institution="Université Paris-Saclay",
                degree="Master",
                field_of_study="Informatique",
                start_date=date(2016, 9, 1),
                end_date=date(2018, 6, 30),
                gpa=3.8,
                honors="Mention Très Bien",
                courses=["Algorithmes Avancés", "Bases de Données", "Développement Web"]
            )
        ],
        skills=[
            Skill(name="Python", category="Programming", level="Advanced"),
            Skill(name="JavaScript", category="Programming", level="Expert"),
            Skill(name="React", category="Frontend", level="Expert"),
            Skill(name="Node.js", category="Backend", level="Advanced"),
            Skill(name="Docker", category="DevOps", level="Intermediate"),
            Skill(name="Git", category="Version Control", level="Advanced"),
            Skill(name="Project Management", category="Management", level="Intermediate"),
            Skill(name="Team Leadership", category="Soft Skills", level="Intermediate")
        ],
        projects=[
            Project(
                name="E-commerce Platform",
                description="Plateforme de commerce électronique complète avec panier, paiement et gestion des produits.",
                url="https://github.com/jeandupont/ecommerce-platform",
                technologies=["React", "Node.js", "MongoDB", "Stripe API"],
                achievements=[
                    "Plus de 10 000 utilisateurs actifs",
                    "Intégration réussie avec plusieurs passerelles de paiement"
                ]
            )
        ],
        sections=[
            Section(
                title="Certifications",
                content=[
                    "Certification AWS Certified Developer - Associate (2022)",
                    "Certification Scrum Master (2021)"
                ]
            ),
            Section(
                title="Langues",
                content=[
                    "Français: Natif",
                    "Anglais: Courant (TOEIC 900)",
                    "Espagnol: Intermédiaire"
                ]
            )
        ],
        theme="modern",
        language="fr"
    )
    
    # Display example CV info
    console.print("\n[bold]Exemple de CV[/bold]")
    console.print(f"Nom: {example_cv.personal_info.first_name} {example_cv.personal_info.last_name}")
    console.print(f"Email: {example_cv.personal_info.email}")
    console.print(f"Expérience totale: {example_cv.total_experience_years} ans")
    console.print(f"Compétences: {len(example_cv.all_skills)}")
    
    # Ask if user wants to generate this example
    if Confirm.ask("\nVoulez-vous générer cet exemple de CV?"):
        generate_cv(example_cv)
        
        # Also save to file
        save_cv_to_file(example_cv, "examples/example_cv.json")
        console.print("\n[green]Exemple enregistré dans examples/example_cv.json[/green]")


def main():
    """Main entry point for the CLI."""
    print_header()
    
    while True:
        print_menu()
        
        choice = Prompt.ask("\nChoisissez une option", default="1")
        
        if choice == "1":
            # Create new CV
            cv = create_cv_interactive()
            
            # Ask if user wants to save
            if Confirm.ask("Voulez-vous enregistrer ce CV?"):
                file_name = Prompt.ask("Nom du fichier (sans extension)", default="my_cv")
                save_cv_to_file(cv, f"{file_name}.json")
            
            # Ask if user wants to generate
            if Confirm.ask("Voulez-vous générer ce CV?"):
                output_format = Select.ask(
                    "Format de sortie",
                    choices=["all", "html", "pdf", "markdown"],
                    default="all"
                )
                generate_cv(cv, output_format=output_format)
            
            # Ask if user wants to analyze
            if Confirm.ask("Voulez-vous analyser ce CV?"):
                analyze_cv(cv)
        
        elif choice == "2":
            # Generate from file
            file_path = Prompt.ask("Chemin vers le fichier (JSON ou YAML)")
            cv = load_cv_from_file(file_path)
            
            # Ask if user wants to generate
            if Confirm.ask("Voulez-vous générer ce CV?"):
                output_format = Select.ask(
                    "Format de sortie",
                    choices=["all", "html", "pdf", "markdown"],
                    default="all"
                )
                generate_cv(cv, output_format=output_format)
            
            # Ask if user wants to analyze
            if Confirm.ask("Voulez-vous analyser ce CV?"):
                analyze_cv(cv)
        
        elif choice == "3":
            # Analyze existing CV
            file_path = Prompt.ask("Chemin vers le fichier CV (JSON ou YAML)")
            cv = load_cv_from_file(file_path)
            analyze_cv(cv)
        
        elif choice == "4":
            # Show example
            show_example()
        
        elif choice == "5":
            # Exit
            console.print("\n[bold yellow]Au revoir![/bold yellow]")
            break
        
        else:
            console.print("[red]Option invalide. Veuillez réessayer.[/red]")


if __name__ == "__main__":
    main()
