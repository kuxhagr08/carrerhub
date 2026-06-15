#!/usr/bin/env python3
"""
CareerHub Demo Data Seeder
Run with: python3 seed_data.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'careerhub.settings')
django.setup()

from django.utils import timezone
from datetime import date, timedelta
from accounts.models import User, CandidateProfile, RecruiterProfile
from jobs.models import Job, Category, Application

print("🌱 Seeding CareerHub demo data...")

# ─── Superuser ───────────────────────────────────────
if not User.objects.filter(username='admin').exists():
    admin = User.objects.create_superuser('admin', 'admin@careerhub.com', 'admin123')
    admin.first_name = 'Admin'
    admin.last_name = 'User'
    admin.role = 'candidate'
    admin.save()
    print("✅ Admin created (username: admin, password: admin123)")

# ─── Categories ──────────────────────────────────────
categories_data = [
    ('Software Development', '💻'),
    ('Data Science & AI', '🤖'),
    ('UI/UX Design', '🎨'),
    ('Digital Marketing', '📱'),
    ('Finance & Accounting', '💰'),
    ('Human Resources', '👥'),
    ('Sales & Business Dev', '📈'),
    ('Cloud & DevOps', '☁️'),
]

categories = {}
for name, icon in categories_data:
    cat, _ = Category.objects.get_or_create(name=name, defaults={'icon': icon})
    categories[name] = cat
    print(f"  📂 Category: {icon} {name}")

# ─── Recruiters ──────────────────────────────────────
recruiters_data = [
    ('techcorp_hr', 'techcorp@hr.com', 'pass1234', 'TechCorp Solutions', 'Technology', 'Bengaluru'),
    ('innovate_hr', 'innovate@hr.com', 'pass1234', 'InnovateSoft Pvt Ltd', 'Software', 'Hyderabad'),
    ('datawise_hr', 'datawise@hr.com', 'pass1234', 'DataWise Analytics', 'Data Science', 'Pune'),
    ('cloudnine_hr', 'cloud@hr.com', 'pass1234', 'CloudNine Systems', 'Cloud Computing', 'Mumbai'),
]

recruiters = {}
for username, email, password, company, industry, loc in recruiters_data:
    if not User.objects.filter(username=username).exists():
        r = User.objects.create_user(username, email, password)
        r.role = 'recruiter'
        r.first_name = company.split()[0]
        r.last_name = 'HR'
        r.save()
        RecruiterProfile.objects.create(
            user=r,
            company_name=company,
            industry=industry,
            location=loc,
            company_description=f"{company} is a leading {industry} company based in {loc}.",
            company_size='100-500'
        )
        recruiters[company] = r
        print(f"  🏢 Recruiter: {company} ({username})")
    else:
        recruiters[company] = User.objects.get(username=username)

# ─── Jobs ─────────────────────────────────────────────
jobs_data = [
    {
        'title': 'Senior Python Django Developer',
        'company': 'TechCorp Solutions',
        'location': 'Bengaluru, Karnataka',
        'job_type': 'full-time',
        'experience': '3-5',
        'salary_min': 80000,
        'salary_max': 120000,
        'category': 'Software Development',
        'skills': 'Python, Django, REST API, PostgreSQL, Redis, Docker',
        'vacancies': 3,
        'description': 'We are looking for a skilled Python Django Developer to join our backend team.\n\nYou will be responsible for building scalable web applications, REST APIs, and microservices.\n\nThe ideal candidate has strong problem-solving skills and experience with modern web frameworks.',
        'requirements': '• 3-5 years of Python development experience\n• Strong Django and DRF knowledge\n• Experience with PostgreSQL and Redis\n• Understanding of Docker and CI/CD\n• Good communication skills',
        'benefits': '• Health insurance for family\n• Remote work flexibility\n• Annual bonus up to 15%\n• Professional development budget\n• 5-day work week',
    },
    {
        'title': 'Frontend React Developer',
        'company': 'InnovateSoft Pvt Ltd',
        'location': 'Hyderabad, Telangana',
        'job_type': 'full-time',
        'experience': '1-2',
        'salary_min': 50000,
        'salary_max': 75000,
        'category': 'Software Development',
        'skills': 'React, JavaScript, TypeScript, CSS, HTML, Git',
        'vacancies': 2,
        'description': 'Join our dynamic frontend team building next-generation web applications.\n\nYou will work closely with our UI/UX designers and backend developers to create pixel-perfect, performant user interfaces.',
        'requirements': '• 1-2 years of React development experience\n• Proficiency in JavaScript/TypeScript\n• Knowledge of modern CSS and responsive design\n• Experience with Git version control\n• Portfolio of previous projects',
        'benefits': '• Flexible work hours\n• Learning budget ₹20,000/year\n• Collaborative team environment\n• Annual increment based on performance',
    },
    {
        'title': 'Data Scientist — ML Engineer',
        'company': 'DataWise Analytics',
        'location': 'Pune, Maharashtra',
        'job_type': 'full-time',
        'experience': '3-5',
        'salary_min': 90000,
        'salary_max': 140000,
        'category': 'Data Science & AI',
        'skills': 'Python, Machine Learning, TensorFlow, Pandas, SQL, AWS',
        'vacancies': 2,
        'description': 'DataWise Analytics is seeking a talented Data Scientist to build ML models that drive business insights.\n\nYou will work on predictive modeling, NLP projects, and computer vision solutions for our enterprise clients.',
        'requirements': '• 3+ years of data science experience\n• Strong Python and ML framework knowledge\n• Experience with cloud platforms (AWS/GCP)\n• Strong statistics background\n• Excellent problem-solving ability',
        'benefits': '• Cutting-edge projects\n• Conference sponsorships\n• Stock options\n• Gym reimbursement\n• Health + dental insurance',
    },
    {
        'title': 'Cloud DevOps Engineer',
        'company': 'CloudNine Systems',
        'location': 'Mumbai, Maharashtra',
        'job_type': 'full-time',
        'experience': '5-8',
        'salary_min': 110000,
        'salary_max': 160000,
        'category': 'Cloud & DevOps',
        'skills': 'AWS, Kubernetes, Docker, Terraform, Jenkins, Linux',
        'vacancies': 1,
        'description': 'We are looking for an experienced DevOps Engineer to manage our cloud infrastructure and CI/CD pipelines.\n\nYou will be instrumental in scaling our platform and ensuring 99.9% uptime for our clients.',
        'requirements': '• 5+ years of DevOps experience\n• Expert knowledge of AWS services\n• Kubernetes and Docker proficiency\n• Infrastructure as Code (Terraform)\n• Strong scripting skills',
        'benefits': '• Top-tier salary\n• AWS certification sponsorship\n• Work from anywhere policy\n• Quarterly team retreats',
    },
    {
        'title': 'UI/UX Designer',
        'company': 'TechCorp Solutions',
        'location': 'Remote',
        'job_type': 'remote',
        'experience': '1-2',
        'salary_min': 45000,
        'salary_max': 70000,
        'category': 'UI/UX Design',
        'skills': 'Figma, Adobe XD, Sketch, Prototyping, User Research',
        'vacancies': 2,
        'description': 'Create stunning, user-centric designs for our web and mobile applications.\n\nYou will conduct user research, create wireframes, prototypes, and collaborate with the development team to ensure seamless implementation.',
        'requirements': '• 1-2 years design experience\n• Proficiency in Figma\n• Strong portfolio required\n• Knowledge of design systems\n• Understanding of accessibility',
        'benefits': '• 100% remote position\n• Creative freedom\n• Design tool subscriptions paid\n• Flexible hours',
    },
    {
        'title': 'Python Developer Internship',
        'company': 'InnovateSoft Pvt Ltd',
        'location': 'Hyderabad, Telangana',
        'job_type': 'internship',
        'experience': 'fresher',
        'salary_min': 15000,
        'salary_max': 20000,
        'category': 'Software Development',
        'skills': 'Python, Django, HTML, CSS, JavaScript, MySQL',
        'vacancies': 5,
        'description': 'An excellent opportunity for fresh graduates and final year students to get hands-on experience with real-world Python and Django projects.\n\nYou will work alongside senior developers and learn industry best practices.',
        'requirements': '• BCA/B.Tech final year or graduate\n• Basic knowledge of Python\n• Familiarity with web concepts\n• Eager to learn attitude\n• Good communication',
        'benefits': '• Letter of Recommendation\n• Pre-placement offer opportunity\n• Mentorship program\n• Certificate of completion',
    },
    {
        'title': 'Digital Marketing Manager',
        'company': 'DataWise Analytics',
        'location': 'Pune, Maharashtra',
        'job_type': 'full-time',
        'experience': '3-5',
        'salary_min': 60000,
        'salary_max': 90000,
        'category': 'Digital Marketing',
        'skills': 'SEO, Google Ads, Social Media Marketing, Content Strategy, Analytics',
        'vacancies': 1,
        'description': 'Lead our digital marketing efforts to drive user acquisition and brand awareness.\n\nYou will manage multi-channel campaigns, analyze performance data, and develop strategies to scale our online presence.',
        'requirements': '• 3-5 years in digital marketing\n• Google Ads & Analytics certified\n• Strong SEO knowledge\n• Data-driven mindset\n• Team leadership experience',
        'benefits': '• Performance bonus up to 20%\n• Marketing tool budget\n• Regular team offsites\n• Health insurance',
    },
    {
        'title': 'Full Stack Developer (MERN)',
        'company': 'CloudNine Systems',
        'location': 'Mumbai, Maharashtra',
        'job_type': 'full-time',
        'experience': '1-2',
        'salary_min': 55000,
        'salary_max': 80000,
        'category': 'Software Development',
        'skills': 'MongoDB, Express.js, React, Node.js, JavaScript, REST API',
        'vacancies': 3,
        'description': 'Build full-stack web applications using the MERN stack.\n\nYou will work on both frontend and backend development, delivering features end-to-end for our SaaS product.',
        'requirements': '• 1-2 years MERN stack experience\n• Strong JavaScript fundamentals\n• Understanding of REST APIs\n• Database design knowledge\n• Experience with Git',
        'benefits': '• Fast career growth\n• Mentorship by senior engineers\n• Flexible work arrangement\n• Annual hackathons',
    },
]

deadline = date.today() + timedelta(days=45)
for jd in jobs_data:
    company_name = jd['company']
    if company_name in recruiters:
        recruiter = recruiters[company_name]
        job, created = Job.objects.get_or_create(
            title=jd['title'],
            company_name=jd['company'],
            defaults={
                'posted_by': recruiter,
                'location': jd['location'],
                'job_type': jd['job_type'],
                'experience': jd['experience'],
                'salary_min': jd['salary_min'],
                'salary_max': jd['salary_max'],
                'category': categories.get(jd['category']),
                'skills_required': jd['skills'],
                'vacancies': jd['vacancies'],
                'description': jd['description'],
                'requirements': jd['requirements'],
                'benefits': jd.get('benefits', ''),
                'deadline': deadline,
                'is_active': True,
            }
        )
        if created:
            print(f"  💼 Job: {jd['title']} @ {company_name}")

# ─── Candidates ───────────────────────────────────────
candidates_data = [
    ('rahul_dev', 'rahul@candidate.com', 'pass1234', 'Rahul', 'Sharma', 'Python, Django, REST API, PostgreSQL', 'Bengaluru'),
    ('priya_design', 'priya@candidate.com', 'pass1234', 'Priya', 'Patel', 'Figma, Adobe XD, UI/UX, Prototyping', 'Mumbai'),
    ('amit_fullstack', 'amit@candidate.com', 'pass1234', 'Amit', 'Kumar', 'React, Node.js, MongoDB, JavaScript', 'Hyderabad'),
]

for username, email, password, fname, lname, skills, loc in candidates_data:
    if not User.objects.filter(username=username).exists():
        c = User.objects.create_user(username, email, password)
        c.role = 'candidate'
        c.first_name = fname
        c.last_name = lname
        c.save()
        CandidateProfile.objects.create(
            user=c,
            skills=skills,
            location=loc,
            education='Bachelor of Computer Applications (BCA)',
            experience='1 year of project experience',
        )
        print(f"  👤 Candidate: {fname} {lname} ({username})")

print("\n✅ Demo data seeded successfully!")
print("\n📋 Demo Accounts:")
print("  Admin:      username=admin, password=admin123")
print("  Recruiter:  username=techcorp_hr, password=pass1234")
print("  Recruiter:  username=innovate_hr, password=pass1234")
print("  Candidate:  username=rahul_dev, password=pass1234")
print("  Candidate:  username=priya_design, password=pass1234")
print("\n🌐 Run: python3 manage.py runserver")
print("   Then open: http://127.0.0.1:8000")
