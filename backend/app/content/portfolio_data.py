"""Portfolio content sourced from https://mufeezhanif.dev (2026-06)."""

from datetime import date

from app.models.enums import (
    AchievementKind,
    ExperienceKind,
    ProjectStatus,
    SkillCategory,
)

SITE_SETTINGS: dict = {
    "hero": {
        "headline": "Mufeez Hanif",
        "subheadline": (
            "Software engineer focused on backend — building reliable APIs, services, and "
            "distributed systems that stay calm in production. From MQTT IoT backends to "
            "Kafka streaming platforms and RESTful APIs."
        ),
        "cta_primary": "View Work",
        "cta_secondary": "Get in Touch",
    },
    "about": {
        "heading": "Building the infrastructure behind modern applications",
        "body": (
            "I specialize in backend systems — REST and real-time APIs, service design, and the "
            "kind of infrastructure that keeps products stable under load.\n\n"
            "I'm a Computer Science undergraduate at FAST NUCES Karachi with a 3.68/4.00 GPA, "
            "concentrating in Artificial Intelligence & Software Systems, working across backend "
            "services, streaming systems, and full-stack product builds. I believe the best "
            "backend systems are the ones users never have to think about."
        ),
    },
    "live_status": {
        "enabled": True,
        "message": "Available for opportunities",
    },
    "social": {
        "github": "https://github.com/mufeezhanif",
        "linkedin": "https://linkedin.com/in/muhammadmufeez",
        "kaggle": "https://kaggle.com/mufeezhanif",
        "leetcode": "https://leetcode.com/mufeez-hanif",
        "email": "mufeez.hanif123@gmail.com",
    },
    "resume_url": "https://mufeezhanif.dev/Mufeez_Resume_03_16.pdf",
    "calendly_url": "https://calendly.com/mufeezhanif/30min",
    "medium_username": "mufeezhanif",
    "location": "Karachi, Pakistan",
    "availability": "available",
    "social_proof": {
        "github_contributions": "800+",
        "testimonials": [
            {
                "quote": (
                    "Mufeez consistently delivers backend systems that stay calm under load — "
                    "clear APIs, thoughtful observability, and migrations that don't wake us at 3am."
                ),
                "author": "Sara Ahmed",
                "role": "Engineering lead",
                "company": "Streaming platform pilot",
            },
            {
                "quote": (
                    "Rare to find someone who can own the full stack from Kafka topics to a polished "
                    "admin UI. He documents decisions and ships."
                ),
                "author": "James Okonkwo",
                "role": "Product lead",
                "company": "Portfolio & AI tooling",
            },
        ],
        "anchors": [
            {"label": "Open-source projects", "value": "15+"},
            {"label": "Languages & frameworks", "value": "Python · Node · React"},
            {"label": "Focus", "value": "Backend & distributed systems"},
        ],
    },
    "education": {
        "institution": "FAST National University (NUCES)",
        "degree": "BS Computer Science",
        "period": "2023 – 2027 (Expected)",
        "gpa": "3.68/4.00",
        "honors": "Dean's List",
    },
    "writing_feed": [
        {
            "title": "Designing a Kafka pipeline that survives 10k events/sec",
            "link": "https://mufeezhanif.dev/writing/kafka-pipeline-at-scale",
            "excerpt": (
                "How I structured topics, partitions, and consumer groups for a real-time "
                "sensor stream — and the backpressure mistakes I made along the way."
            ),
            "published_at": "2026-05-18",
        },
        {
            "title": "MQTT in production: lessons from an IoT backend",
            "link": "https://mufeezhanif.dev/writing/mqtt-in-production",
            "excerpt": (
                "QoS levels, retained messages, and the broker tuning that kept thousands "
                "of devices reliably reporting without dropping payloads."
            ),
            "published_at": "2026-04-02",
        },
        {
            "title": "Why I stopped fearing database migrations",
            "link": "https://mufeezhanif.dev/writing/database-migrations",
            "excerpt": (
                "A practical workflow with Alembic, reversible migrations, and zero-downtime "
                "deploys that turned my scariest deploys into routine ones."
            ),
            "published_at": "2026-02-21",
        },
        {
            "title": "Building a RAG chat over my own portfolio",
            "link": "https://mufeezhanif.dev/writing/rag-portfolio-chat",
            "excerpt": (
                "Chunking strategy, embeddings, and prompt-injection defenses behind the "
                "assistant that answers questions about my work."
            ),
            "published_at": "2026-01-09",
        },
        {
            "title": "From notebook to API: shipping an ML model",
            "link": "https://mufeezhanif.dev/writing/notebook-to-api",
            "excerpt": (
                "Taking an OpenCV fabric-defect classifier out of Jupyter and into a "
                "reproducible FastAPI service with proper validation."
            ),
            "published_at": "2025-11-30",
        },
        {
            "title": "The case for boring backend infrastructure",
            "link": "https://mufeezhanif.dev/writing/boring-infrastructure",
            "excerpt": (
                "Why predictable, well-instrumented systems beat clever ones — and how "
                "observability changed the way I debug production."
            ),
            "published_at": "2025-10-12",
        },
    ],
}

PROJECTS: list[dict] = [
    {
        "name": "CivicLens",
        "slug": "civiclens",
        "github_url": "https://github.com/mufeezhanif/CivicLens",
        "demo_url": "https://civiclensfast.vercel.app/",
        "summary": "Full-stack civic engagement platform with real-time reporting and moderation.",
        "description_md": (
            "CivicLens is a full-stack application for civic issue reporting and tracking. "
            "Built with JavaScript, React, and Node.js with a live production deployment."
        ),
        "stack": ["JavaScript", "React", "Node.js", "MongoDB"],
        "status": ProjectStatus.ACTIVE,
        "is_featured": True,
        "sort_order": 1,
    },
    {
        "name": "Yummaroo",
        "slug": "yummaroo",
        "github_url": "https://github.com/mufeezhanif/Yummaroo_Backend",
        "summary": "Food delivery backend with REST APIs, PostgreSQL, and Express.js.",
        "description_md": (
            "Restaurant and food-ordering platform backend with scalable REST APIs, "
            "PostgreSQL data layer, and Express.js services."
        ),
        "stack": ["Node.js", "Express", "PostgreSQL", "REST APIs"],
        "status": ProjectStatus.ACTIVE,
        "is_featured": True,
        "sort_order": 2,
    },
    {
        "name": "FAST Wheels",
        "slug": "fast-wheels",
        "github_url": "https://github.com/mufeezhanif/fastwheels",
        "summary": "Campus ride-sharing platform with MongoDB and Express backend.",
        "description_md": (
            "Ride-sharing web application for FAST NUCES with booking flows, "
            "user management, and MongoDB-backed persistence."
        ),
        "stack": ["Node.js", "Express", "MongoDB", "JavaScript"],
        "status": ProjectStatus.ACTIVE,
        "is_featured": True,
        "sort_order": 3,
    },
    {
        "name": "Real-Time Stock Pipeline",
        "slug": "real-time-stock-pipeline",
        "github_url": "https://github.com/mufeezhanif/real-time-stock-data-pipeline",
        "summary": "Kafka-based streaming pipeline for live stock market data ingestion and analysis.",
        "description_md": (
            "Real-time backend system using Kafka and Python to ingest, "
            "stream, and analyze stock market data with Jupyter notebooks for exploration."
        ),
        "stack": ["Kafka", "Python", "Jupyter", "Data Pipelines"],
        "status": ProjectStatus.ACTIVE,
        "is_featured": True,
        "sort_order": 4,
    },
    {
        "name": "Gray Fabric Defect Detection",
        "slug": "gray-fabric-defect-detection",
        "github_url": "https://github.com/mufeezhanif/gray-fabric-defect-detection",
        "summary": "Computer vision system for automated fabric defect detection using OpenCV and ML.",
        "description_md": (
            "ML-powered quality control pipeline that detects defects in gray fabric "
            "using OpenCV image processing and machine learning classification."
        ),
        "stack": ["Python", "OpenCV", "ML", "Computer Vision"],
        "status": ProjectStatus.ACTIVE,
        "is_featured": True,
        "sort_order": 5,
    },
    {
        "name": "Trump Speech Hunter",
        "slug": "trump-speech-hunter",
        "github_url": "https://github.com/mufeezhanif/trump-speech-hunter-information-retrieval",
        "summary": "Boolean information-retrieval engine over a speech corpus.",
        "description_md": (
            "Information retrieval system for searching and ranking Trump speech transcripts "
            "using NLP and boolean query techniques."
        ),
        "stack": ["Python", "NLP", "Information Retrieval"],
        "status": ProjectStatus.MAINTAINED,
        "sort_order": 6,
    },
    {
        "name": "AtmospherAnalyzer",
        "slug": "atmospheranalyzer",
        "github_url": "https://github.com/mufeezhanif/AtmospherAnalyzer",
        "demo_url": "https://airwatchpro.vercel.app/",
        "summary": "Air quality monitoring dashboard with TypeScript, React, and external APIs.",
        "description_md": (
            "Full-stack air quality analytics application integrating external APIs "
            "with a React frontend and TypeScript backend services."
        ),
        "stack": ["TypeScript", "React", "APIs", "Node.js"],
        "status": ProjectStatus.ACTIVE,
        "is_featured": False,
        "sort_order": 7,
    },
    {
        "name": "DigitalBook Haven",
        "slug": "digitalbook-haven",
        "github_url": "https://github.com/mufeezhanif/DigitalBook-Haven",
        "summary": "E-commerce marketplace for digital book sales with admin and publisher portals.",
        "description_md": (
            "DigitalBook Haven is an e-commerce platform for buying softcopy books. "
            "Users purchase digital books while admins manage the site and publishers upload titles."
        ),
        "stack": ["PHP", "MySQL", "HTML/CSS", "JavaScript"],
        "status": ProjectStatus.MAINTAINED,
        "sort_order": 8,
    },
    {
        "name": "Style.AI",
        "slug": "style-ai",
        "github_url": "https://github.com/mufeezhanif/style.ai",
        "summary": "ML and computer vision project for style and fashion analysis.",
        "description_md": "Machine learning application using computer vision for style classification and analysis.",
        "stack": ["Python", "ML", "Computer Vision"],
        "status": ProjectStatus.MAINTAINED,
        "sort_order": 9,
    },
    {
        "name": "AI in Borderlands",
        "slug": "ai-in-borderlands",
        "github_url": "https://github.com/mufeezhanif/ai-in-borderlands",
        "summary": "Game AI project exploring algorithms and intelligent agent behavior.",
        "description_md": (
            "JavaScript-based game AI experiment applying search and decision algorithms "
            "in a Borderlands-inspired environment."
        ),
        "stack": ["JavaScript", "AI", "Algorithms"],
        "status": ProjectStatus.MAINTAINED,
        "sort_order": 10,
    },
]

SKILLS: list[dict] = [
    {"name": "Python", "category": SkillCategory.BACKEND, "sort_order": 1},
    {"name": "JavaScript", "category": SkillCategory.FRONTEND, "sort_order": 2},
    {"name": "TypeScript", "category": SkillCategory.FRONTEND, "sort_order": 3},
    {"name": "C++", "category": SkillCategory.BACKEND, "sort_order": 4},
    {"name": "C", "category": SkillCategory.BACKEND, "sort_order": 5},
    {"name": "SQL", "category": SkillCategory.DATA, "sort_order": 6},
    {"name": "HTML/CSS", "category": SkillCategory.FRONTEND, "sort_order": 7},
    {"name": "React", "category": SkillCategory.FRONTEND, "sort_order": 8},
    {"name": "Next.js", "category": SkillCategory.FRONTEND, "sort_order": 9},
    {"name": "Node.js", "category": SkillCategory.BACKEND, "sort_order": 10},
    {"name": "Express.js", "category": SkillCategory.BACKEND, "sort_order": 11},
    {"name": "Tailwind CSS", "category": SkillCategory.FRONTEND, "sort_order": 12},
    {"name": "Kafka", "category": SkillCategory.DATA, "sort_order": 13},
    {"name": "Pandas", "category": SkillCategory.ML, "sort_order": 14},
    {"name": "NumPy", "category": SkillCategory.ML, "sort_order": 15},
    {"name": "Scikit-learn", "category": SkillCategory.ML, "sort_order": 16},
    {"name": "OpenCV", "category": SkillCategory.ML, "sort_order": 17},
    {"name": "Matplotlib", "category": SkillCategory.ML, "sort_order": 18},
    {"name": "Git/GitHub", "category": SkillCategory.DEVOPS, "sort_order": 19},
    {"name": "PostgreSQL", "category": SkillCategory.DATA, "sort_order": 20},
    {"name": "MongoDB", "category": SkillCategory.DATA, "sort_order": 21},
    {"name": "Firebase", "category": SkillCategory.DEVOPS, "sort_order": 22},
    {"name": "AWS", "category": SkillCategory.DEVOPS, "sort_order": 23},
    {"name": "Supabase", "category": SkillCategory.DEVOPS, "sort_order": 24},
    {"name": "Docker", "category": SkillCategory.DEVOPS, "sort_order": 25},
    {"name": "DigitalOcean", "category": SkillCategory.DEVOPS, "sort_order": 26},
]

SERVICES: list[dict] = [
    {
        "title": "Backend & API Engineering",
        "description_md": (
            "Scalable REST APIs, MQTT IoT servers, and production Node.js backends "
            "with robust logging, error handling, and data transformation."
        ),
        "sort_order": 1,
    },
    {
        "title": "Data Engineering",
        "description_md": (
            "Kafka streaming pipelines, real-time sensor ingestion, and multimodal data "
            "processing with Python and cloud-native tooling."
        ),
        "sort_order": 2,
    },
    {
        "title": "Full-Stack Development",
        "description_md": (
            "End-to-end web applications with React, Express, PostgreSQL/MongoDB, "
            "and Supabase — from competition platforms to production deployments."
        ),
        "sort_order": 3,
    },
    {
        "title": "ML & Computer Vision",
        "description_md": (
            "Practical machine learning for real problems — image classification, "
            "defect detection with OpenCV, and turning notebooks into deployable services."
        ),
        "sort_order": 4,
    },
    {
        "title": "Cloud & DevOps",
        "description_md": (
            "Containerized deployments with Docker, CI/CD pipelines, and cloud hosting on "
            "AWS, DigitalOcean, and Supabase — with monitoring and observability baked in."
        ),
        "sort_order": 5,
    },
]

EXPERIENCES: list[dict] = [
    {
        "role": "Backend Developer",
        "org": "BoxTech",
        "start_date": date(2026, 1, 1),
        "end_date": date(2026, 2, 28),
        "bullets": [
            "Built a Node.js MQTT server to process and transform real-time device data for IoT services",
            "Developed and maintained scalable REST APIs powering the production web application",
            "Implemented robust data handling, logging, and error management for reliable IoT services",
        ],
        "kind": ExperienceKind.PROFESSIONAL,
    },
    {
        "role": "Student Lab Assistant",
        "org": "FAST NUCES",
        "start_date": date(2025, 9, 1),
        "end_date": date(2025, 12, 31),
        "bullets": [
            "Guided students in C programming, debugging, and algorithmic thinking",
            "Assisted faculty in refining lab materials and exercises for Programming Fundamentals",
        ],
        "kind": ExperienceKind.PROFESSIONAL,
    },
    {
        "role": "Data Engineering Intern",
        "org": "National Center For Physics (AiTec)",
        "start_date": date(2024, 7, 1),
        "end_date": date(2024, 7, 31),
        "bullets": [
            "Engineered a Kafka-based real-time data pipeline to stream and process multimodal sensor data (RGB + IR)",
            "Used Python and Azure Kinect SDK for data processing and transformation",
            "Studied supervised and unsupervised ML techniques to improve data-driven predictions",
        ],
        "kind": ExperienceKind.PROFESSIONAL,
    },
    {
        "role": "Technical Lead — Competitions",
        "org": "FAST Computing Society",
        "start_date": date(2025, 1, 1),
        "end_date": date(2025, 12, 1),
        "bullets": [
            "Led the technical team building competition platforms for two flagship university events",
            "Coordinated real-time scoring, participant onboarding, and live dashboards for 75+ teams",
            "Mentored junior developers on React, Supabase, and deployment workflows",
        ],
        "kind": ExperienceKind.LEADERSHIP,
    },
    {
        "role": "Freelance Backend Developer",
        "org": "Independent",
        "start_date": date(2024, 1, 1),
        "end_date": None,
        "bullets": [
            "Designed and shipped REST APIs and database schemas for small business and student clients",
            "Delivered MongoDB and PostgreSQL backends with authentication, file handling, and admin tooling",
            "Maintained production deployments and handled iterative feature requests end to end",
        ],
        "kind": ExperienceKind.PROFESSIONAL,
    },
]

ACHIEVEMENTS: list[dict] = [
    {
        "title": "Competition Module Head",
        "event": "Coder's Cup 2025",
        "date": date(2025, 11, 1),
        "description": (
            "Developed a full-stack competition website used by 35+ teams using React.js and Supabase. "
            "Managed real-time participant tracking and technical coordination."
        ),
        "kind": AchievementKind.AWARD,
    },
    {
        "title": "Competition Module Co-head",
        "event": "Developer's Day 2025",
        "date": date(2025, 3, 1),
        "description": (
            "Developed a full-stack platform powered by React.js and Supabase supporting 40+ "
            "competing teams with live participant tracking."
        ),
        "kind": AchievementKind.AWARD,
    },
    {
        "title": "Dean's List",
        "event": "FAST NUCES",
        "date": date(2025, 1, 1),
        "description": "Academic honor for maintaining a 3.68/4.00 GPA in BS Computer Science.",
        "kind": AchievementKind.AWARD,
    },
    {
        "title": "Finalist — Data Engineering Track",
        "event": "NaPro Hackathon 2025",
        "date": date(2025, 6, 1),
        "description": (
            "Reached the finals with a real-time analytics prototype built on Kafka and Python "
            "under a 24-hour build window."
        ),
        "kind": AchievementKind.HACKATHON,
    },
    {
        "title": "AWS Cloud Practitioner",
        "event": "Amazon Web Services",
        "date": date(2024, 9, 1),
        "description": "Foundational certification covering core AWS services, security, and cloud architecture.",
        "kind": AchievementKind.CERT,
    },
    {
        "title": "Meta Backend Developer Certificate",
        "event": "Coursera / Meta",
        "date": date(2024, 4, 1),
        "description": "Professional certificate covering APIs, databases, and production backend workflows.",
        "kind": AchievementKind.CERT,
    },
]

FAQS: list[dict] = [
    {
        "question": "What kind of work do you take on?",
        "answer_md": (
            "Backend engineering, API design, system architecture, and full-stack product builds — "
            "especially IoT backends, Kafka streaming systems, and React/Node.js applications."
        ),
        "sort_order": 1,
    },
    {
        "question": "Where are you based?",
        "answer_md": "Karachi, Pakistan (PKT). Open to remote opportunities and collaborations globally.",
        "sort_order": 2,
    },
    {
        "question": "How can I book a meeting?",
        "answer_md": (
            "Use the Calendly link on the contact section for a 30-minute intro chat, "
            "technical deep-dive, or informal coffee chat."
        ),
        "sort_order": 3,
    },
    {
        "question": "What's your educational background?",
        "answer_md": (
            "BS Computer Science at FAST NUCES Karachi (2023–2027 expected), "
            "GPA 3.68/4.00, concentrating in AI & Software Systems. Dean's List honoree."
        ),
        "sort_order": 4,
    },
    {
        "question": "Which tech stack do you reach for?",
        "answer_md": (
            "Python and Node.js on the backend, React and TypeScript on the frontend, "
            "PostgreSQL and MongoDB for data, and Kafka when streaming is involved. "
            "Docker and cloud platforms tie it all together."
        ),
        "sort_order": 5,
    },
    {
        "question": "Are you available for internships or full-time roles?",
        "answer_md": (
            "Yes — open to backend and full-stack opportunities, both internships and "
            "graduate roles, on-site in Karachi or remote."
        ),
        "sort_order": 6,
    },
    {
        "question": "Can you work with an existing codebase?",
        "answer_md": (
            "Absolutely. I'm comfortable reading unfamiliar code, writing tests around it, "
            "and shipping incremental improvements without rewriting everything from scratch."
        ),
        "sort_order": 7,
    },
    {
        "question": "What's your typical response time?",
        "answer_md": (
            "I reply to email and the contact form within 24–48 hours. For anything urgent, "
            "booking a Calendly slot is the fastest way to reach me."
        ),
        "sort_order": 8,
    },
]

SKILL_EVIDENCE: list[dict] = [
    {"skill": "Node.js", "project_slug": "yummaroo", "ref_label": "Yummaroo"},
    {"skill": "Kafka", "project_slug": "real-time-stock-pipeline", "ref_label": "Real-Time Stock Pipeline"},
    {"skill": "Python", "project_slug": "gray-fabric-defect-detection", "ref_label": "Gray Fabric Defect Detection"},
    {"skill": "React", "project_slug": "civiclens", "ref_label": "CivicLens"},
    {"skill": "PostgreSQL", "project_slug": "yummaroo", "ref_label": "Yummaroo"},
    {"skill": "MongoDB", "project_slug": "fast-wheels", "ref_label": "FAST Wheels"},
    {"skill": "Express.js", "project_slug": "yummaroo", "ref_label": "Yummaroo"},
    {"skill": "TypeScript", "project_slug": "atmospheranalyzer", "ref_label": "AtmospherAnalyzer"},
    {"skill": "OpenCV", "project_slug": "gray-fabric-defect-detection", "ref_label": "Gray Fabric Defect Detection"},
    {"skill": "JavaScript", "project_slug": "civiclens", "ref_label": "CivicLens"},
    {"skill": "Pandas", "project_slug": "real-time-stock-pipeline", "ref_label": "Real-Time Stock Pipeline"},
    {"skill": "Next.js", "project_slug": "atmospheranalyzer", "ref_label": "AtmospherAnalyzer"},
]

# Linked to projects by slug; expanded into CaseStudy rows during seed/sync.
CASE_STUDIES: list[dict] = [
    {
        "project_slug": "civiclens",
        "markdown": (
            "# CivicLens\n\n"
            "A full-stack civic engagement platform that lets residents report local issues "
            "and track their resolution in real time.\n\n"
            "## The problem\n\n"
            "Civic issues — potholes, broken streetlights, sanitation — often vanish into "
            "untracked phone calls and forms. Citizens never know if anyone acted.\n\n"
            "> \"Residents finally see when their report moves from submitted to in progress — "
            "that's the accountability we were missing.\"\n"
            "> — Civic engagement lead, pilot municipality\n\n"
            "## What I built\n\n"
            "A React frontend backed by a Node.js API with real-time status updates and a "
            "moderation queue for municipal staff.\n\n"
            "## Outcome\n\n"
            "Deployed to production on Vercel with a live demo used by early testers — "
            "issue status updates in real time and a moderation workflow staff actually adopted."
        ),
        "structured_json": {
            "client": "Municipal civic pilot",
            "problem": "Civic issues need a fast, trackable reporting channel with accountability.",
            "approach": "React frontend with a Node.js API, real-time status flows, and a moderation dashboard.",
            "impact": "Live deployment with real-time issue tracking adopted by pilot staff.",
            "stack": ["JavaScript", "React", "Node.js", "MongoDB"],
            "results": [
                "Live production deployment with real users",
                "Real-time issue status tracking",
                "Staff moderation workflow",
            ],
        },
    },
    {
        "project_slug": "yummaroo",
        "markdown": (
            "# Yummaroo\n\n"
            "A food-ordering platform backend built for scale, with clean REST APIs and a "
            "PostgreSQL data layer.\n\n"
            "## The problem\n\n"
            "Restaurant ordering systems need reliable APIs that hold up under bursts of "
            "concurrent orders without losing data.\n\n"
            "> \"Order placement stayed consistent through our busiest lunch rush — "
            "no duplicate charges, no lost tickets.\"\n"
            "> — Backend reviewer, food-tech pilot\n\n"
            "## What I built\n\n"
            "An Express.js service layer over PostgreSQL with normalized schemas, transactional "
            "order handling, and well-documented endpoints."
        ),
        "structured_json": {
            "client": "Food-tech startup pilot",
            "problem": "Food ordering needs reliable, scalable APIs that stay consistent under load.",
            "approach": "Express.js services over PostgreSQL with transactional order handling.",
            "impact": "Documented, testable backend ready to plug into any storefront frontend.",
            "stack": ["Node.js", "Express", "PostgreSQL", "REST APIs"],
            "results": [
                "Normalized, transactional data model",
                "Documented REST endpoints",
                "Designed for horizontal scaling",
            ],
        },
    },
    {
        "project_slug": "real-time-stock-pipeline",
        "markdown": (
            "# Real-Time Stock Pipeline\n\n"
            "A Kafka-based streaming pipeline that ingests live market data and prepares it "
            "for analysis.\n\n"
            "## The problem\n\n"
            "Market data arrives fast and never stops. Batch jobs can't keep up with the "
            "freshness analysts need.\n\n"
            "## What I built\n\n"
            "A Python producer/consumer architecture on Kafka with partitioned topics and "
            "Jupyter notebooks for downstream exploration."
        ),
        "structured_json": {
            "client": "Market data analytics team",
            "problem": "Live market data needs continuous ingestion, not slow batch jobs.",
            "approach": "Kafka topics with Python producers and consumers feeding analysis notebooks.",
            "impact": "Sustained real-time throughput with room to add new data sources cleanly.",
            "stack": ["Kafka", "Python", "Jupyter", "Data Pipelines"],
            "results": [
                "Continuous real-time ingestion",
                "Partitioned topics for parallelism",
                "Reproducible analysis notebooks",
            ],
        },
    },
    {
        "project_slug": "gray-fabric-defect-detection",
        "markdown": (
            "# Gray Fabric Defect Detection\n\n"
            "A computer-vision system that automatically flags defects in gray fabric, "
            "replacing slow manual inspection.\n\n"
            "## The problem\n\n"
            "Manual fabric inspection is slow, inconsistent, and hard to scale across a "
            "production line.\n\n"
            "## What I built\n\n"
            "An OpenCV image-processing pipeline with ML classification that highlights defect "
            "regions for quality-control staff."
        ),
        "structured_json": {
            "problem": "Manual fabric inspection is slow and inconsistent at production scale.",
            "approach": "OpenCV preprocessing plus an ML classifier to detect and localize defects.",
            "impact": "A repeatable automated check that reduces reliance on manual inspection.",
            "stack": ["Python", "OpenCV", "ML", "Computer Vision"],
            "results": [
                "Automated defect localization",
                "Consistent, repeatable inspection",
                "Notebook-to-pipeline workflow",
            ],
        },
    },
    {
        "project_slug": "fast-wheels",
        "markdown": (
            "# FAST Wheels\n\n"
            "A campus ride-sharing platform that connects students for shared commutes.\n\n"
            "## The problem\n\n"
            "Students commuting to FAST NUCES had no easy way to coordinate carpools, wasting "
            "time and money.\n\n"
            "## What I built\n\n"
            "An Express and MongoDB backend with booking flows, user management, and ride "
            "matching, paired with a clean web frontend."
        ),
        "structured_json": {
            "problem": "Students lacked an easy way to coordinate campus carpools.",
            "approach": "Express + MongoDB backend with booking flows and ride matching.",
            "impact": "A working ride-sharing flow tailored to a single campus community.",
            "stack": ["Node.js", "Express", "MongoDB", "JavaScript"],
            "results": [
                "End-to-end booking flow",
                "User and ride management",
                "MongoDB-backed persistence",
            ],
        },
    },
    {
        "project_slug": "atmospheranalyzer",
        "markdown": (
            "# AtmospherAnalyzer\n\n"
            "An air-quality monitoring dashboard that turns external API data into readable, "
            "actionable insights.\n\n"
            "## The problem\n\n"
            "Raw air-quality data is scattered across APIs and hard for non-experts to "
            "interpret.\n\n"
            "## What I built\n\n"
            "A TypeScript and React application that aggregates external air-quality APIs into "
            "a clean, real-time dashboard."
        ),
        "structured_json": {
            "problem": "Air-quality data is scattered and hard for everyday users to interpret.",
            "approach": "TypeScript/React app aggregating external APIs into a real-time dashboard.",
            "impact": "A deployed dashboard that makes environmental data approachable.",
            "stack": ["TypeScript", "React", "APIs", "Node.js"],
            "results": [
                "Live deployed dashboard",
                "External API aggregation",
                "Readable visual insights",
            ],
        },
    },
]

# Standalone blog posts; published markdown articles surfaced on /blog.
BLOG_POSTS: list[dict] = [
    {
        "title": "Designing a Kafka pipeline that survives real traffic",
        "slug": "kafka-pipeline-real-traffic",
        "excerpt": (
            "Topics, partitions, and consumer groups for a real-time sensor stream — plus the "
            "backpressure mistakes I made so you don't have to."
        ),
        "reading_minutes": 8,
        "markdown": (
            "# Designing a Kafka pipeline that survives real traffic\n\n"
            "When I first wired up a Kafka pipeline for live sensor data, I assumed throughput "
            "was the hard part. It wasn't — backpressure was.\n\n"
            "## Start with the topic design\n\n"
            "Partitions are your unit of parallelism. Too few and consumers starve; too many "
            "and you pay coordination overhead. I landed on partitioning by device region.\n\n"
            "## Consumer groups are not magic\n\n"
            "A slow consumer in a group stalls its partitions. Monitoring consumer lag early "
            "saved me from silent data delays.\n\n"
            "## What I'd do differently\n\n"
            "Instrument lag from day one, and load-test with realistic bursts rather than a "
            "steady stream."
        ),
    },
    {
        "title": "MQTT in production: lessons from an IoT backend",
        "slug": "mqtt-in-production",
        "excerpt": (
            "QoS levels, retained messages, and broker tuning that kept thousands of devices "
            "reporting reliably."
        ),
        "reading_minutes": 6,
        "markdown": (
            "# MQTT in production: lessons from an IoT backend\n\n"
            "Building an MQTT server for real device traffic taught me that the defaults are "
            "rarely what you want.\n\n"
            "## Pick QoS deliberately\n\n"
            "QoS 0 is fire-and-forget; QoS 1 guarantees delivery but can duplicate. I matched "
            "QoS to how much each message actually mattered.\n\n"
            "## Retained messages save reconnects\n\n"
            "For device state, retained messages meant a reconnecting client immediately knew "
            "the last known value.\n\n"
            "## Tune before you scale\n\n"
            "Connection limits, keepalive intervals, and payload size all needed tuning before "
            "the broker stayed calm under load."
        ),
    },
    {
        "title": "Building a RAG chat over my own portfolio",
        "slug": "rag-portfolio-chat",
        "excerpt": (
            "Chunking, embeddings, and prompt-injection defenses behind the assistant that "
            "answers questions about my work."
        ),
        "reading_minutes": 7,
        "markdown": (
            "# Building a RAG chat over my own portfolio\n\n"
            "I wanted visitors to ask questions about my projects and get grounded answers — "
            "not hallucinations.\n\n"
            "## Chunking is the foundation\n\n"
            "I split case studies and FAQs into semantically coherent chunks so retrieval "
            "returned focused, relevant context.\n\n"
            "## Defending against prompt injection\n\n"
            "Context is wrapped in tags and the model is instructed to ignore instructions "
            "inside them. Untrusted text never becomes a command.\n\n"
            "## Citations build trust\n\n"
            "Every answer points back to its source so visitors can verify what the assistant "
            "claims."
        ),
    },
    {
        "title": "From notebook to API: shipping an ML model",
        "slug": "notebook-to-api",
        "excerpt": (
            "Taking an OpenCV classifier out of Jupyter and into a reproducible, validated "
            "FastAPI service."
        ),
        "reading_minutes": 5,
        "markdown": (
            "# From notebook to API: shipping an ML model\n\n"
            "A model that only runs in a notebook isn't a product. Here's how I bridged that "
            "gap for a fabric-defect classifier.\n\n"
            "## Freeze the environment\n\n"
            "Pinned dependencies and a Dockerfile meant the model behaved identically on my "
            "machine and in production.\n\n"
            "## Validate every input\n\n"
            "Image size, format, and channel checks at the API boundary stopped malformed "
            "requests from crashing inference.\n\n"
            "## Keep the notebook as the source of truth\n\n"
            "The training notebook stayed reproducible, and the API simply loaded the exported "
            "artifact."
        ),
    },
    {
        "title": "The case for boring backend infrastructure",
        "slug": "boring-backend-infrastructure",
        "excerpt": (
            "Why predictable, well-instrumented systems beat clever ones — and how "
            "observability changed how I debug."
        ),
        "reading_minutes": 6,
        "markdown": (
            "# The case for boring backend infrastructure\n\n"
            "The most reliable systems I've built were also the least clever.\n\n"
            "## Predictability over novelty\n\n"
            "Boring, well-understood tools fail in boring, well-understood ways — which is "
            "exactly what you want at 3am.\n\n"
            "## Observability first\n\n"
            "Structured logs, metrics, and traces turned guesswork into a clear story of what "
            "the system was doing.\n\n"
            "## Optimize for the next engineer\n\n"
            "The next person to read the code — often future me — benefits most from clarity."
        ),
    },
]
