export const DOMAINS = [
  {
    id: 'Data Analyst',
    name: 'Data Analyst',
    tagline: 'SQL, Excel, BI Dashboards, Statistics & Storytelling',
    coreStack: ['SQL', 'Python/Pandas', 'Power BI / Tableau', 'Excel', 'Statistics'],
  },
  {
    id: 'Data Scientist',
    name: 'Data Scientist',
    tagline: 'Statistical Modeling, Feature Engineering, ML & Experimentation',
    coreStack: ['Python', 'Scikit-Learn', 'Statistics & A/B Testing', 'SQL', 'NLP/Modeling'],
  },
  {
    id: 'Machine Learning Engineer',
    name: 'Machine Learning Engineer',
    tagline: 'Production ML, Deep Learning, MLOps & Model Serving',
    coreStack: ['PyTorch', 'Scikit-Learn', 'MLflow', 'FastAPI', 'Docker'],
  },
  {
    id: 'AI Engineer',
    name: 'AI Engineer',
    tagline: 'LLMs, RAG Systems, Agents, Prompt Engineering & Evaluation',
    coreStack: ['LLMs & APIs', 'LangChain / LlamaIndex', 'Vector DBs', 'Python', 'Eval & Guardrails'],
  },
  {
    id: 'Python Developer',
    name: 'Python Developer',
    tagline: 'Core Python, OOP, DSA, FastAPI/Django & Async Systems',
    coreStack: ['Python 3.12', 'DSA', 'FastAPI / Django', 'PostgreSQL', 'Pytest'],
  },
  {
    id: 'Java Developer',
    name: 'Java Developer',
    tagline: 'Core Java, Collections, DSA, Spring Boot & Microservices',
    coreStack: ['Java 17+', 'DSA', 'Spring Boot', 'Hibernate/JPA', 'PostgreSQL'],
  },
  {
    id: 'Full Stack Developer',
    name: 'Full Stack Developer',
    tagline: 'React, TypeScript, Node/FastAPI, SQL & Cloud Deployment',
    coreStack: ['React', 'Tailwind CSS', 'Node.js / FastAPI', 'PostgreSQL', 'System Design'],
  },
  {
    id: 'Frontend Developer',
    name: 'Frontend Developer',
    tagline: 'Modern JavaScript, React, Performance, Accessibility & State',
    coreStack: ['HTML/CSS', 'JavaScript/TS', 'React', 'Next.js', 'Web Performance'],
  },
  {
    id: 'Backend Developer',
    name: 'Backend Developer',
    tagline: 'APIs, Distributed Systems, Databases, Caching & Security',
    coreStack: ['REST & GraphQL', 'PostgreSQL', 'Redis', 'Docker', 'System Design'],
  },
  {
    id: 'Software Engineer',
    name: 'Software Engineer',
    tagline: 'DSA, Problem Solving, OS/DBMS/CN, OOP & System Design',
    coreStack: ['DSA & Algorithms', 'OOP & Design Patterns', 'OS / DBMS / CN', 'SQL', 'LLD & HLD'],
  },
  {
    id: 'Data Engineer',
    name: 'Data Engineer',
    tagline: 'ETL/ELT Pipelines, Spark, Airflow, Warehousing & Streaming',
    coreStack: ['SQL', 'Python', 'Apache Spark', 'Airflow / dbt', 'Cloud Data Warehouses'],
  },
  {
    id: 'Cybersecurity',
    name: 'Cybersecurity',
    tagline: 'Network Security, OWASP, Pentesting, SIEM & AppSec',
    coreStack: ['Linux & Networking', 'OWASP Top 10', 'Burp Suite / Nmap', 'SIEM / SOC', 'Cryptography'],
  },
  {
    id: 'Cloud Engineer',
    name: 'Cloud Engineer',
    tagline: 'AWS/GCP Architecture, IAM, Networking, Serverless & IaC',
    coreStack: ['AWS / GCP', 'Linux & Networking', 'Terraform', 'IAM & Security', 'Serverless'],
  },
  {
    id: 'DevOps Engineer',
    name: 'DevOps Engineer',
    tagline: 'CI/CD, Docker, Kubernetes, Terraform, Monitoring & SRE',
    coreStack: ['Linux & Bash', 'Docker', 'Kubernetes', 'GitHub Actions', 'Prometheus/Grafana'],
  },
  {
    id: 'AI/Prompt Engineer',
    name: 'AI/Prompt Engineer',
    tagline: 'Prompt Design, Structured Outputs, Evals, RAG & AI Workflows',
    coreStack: ['Prompt Engineering', 'LLM APIs', 'Eval Benchmarks', 'RAG Workflows', 'Guardrails'],
  },
  {
    id: 'Game Developer',
    name: 'Game Developer',
    tagline: 'C#/C++, Unity/Unreal, 3D Math, Physics, Shaders & Optimization',
    coreStack: ['C# / C++', 'Unity / Unreal', 'Linear Algebra', 'Physics & AI', 'Frame Profiling'],
  },
  {
    id: 'Site Reliability Engineer',
    name: 'Site Reliability Engineer',
    tagline: 'SLOs/SLIs, Observability, Incident Response, Chaos & Automation',
    coreStack: ['Linux Internals', 'Prometheus / OpenTelemetry', 'Kubernetes', 'Terraform', 'Incident Ops'],
  },
  {
    id: 'Database Administrator',
    name: 'Database Administrator',
    tagline: 'PostgreSQL/MySQL Internals, Indexing, Replication, Backup & Tuning',
    coreStack: ['PostgreSQL / MySQL', 'Query Tuning', 'Replication & HA', 'Backup & PITR', 'DB Security'],
  },
  {
    id: 'Mobile App Developer (Android and iOS)',
    name: 'Mobile App Developer (Android and iOS)',
    tagline: 'Kotlin, Swift, React Native/Flutter, Offline Sync & Store Release',
    coreStack: ['Kotlin / Swift', 'Flutter / React Native', 'Local Storage', 'REST & Auth', 'App Profiling'],
  },
  {
    id: 'UI/UX Designer',
    name: 'UI/UX Designer',
    tagline: 'User Research, Wireframing, Figma Systems, Prototyping & Accessibility',
    coreStack: ['Figma', 'Design Systems', 'User Research', 'Usability Testing', 'WCAG Accessibility'],
  },
  {
    id: 'QA / Test Automation Engineer',
    name: 'QA / Test Automation Engineer',
    tagline: 'Playwright/Selenium, API Testing, Pytest, CI Gates & Performance QA',
    coreStack: ['Playwright / Selenium', 'Pytest / JUnit', 'API Testing', 'CI/CD Gates', 'k6 Load Testing'],
  },
  {
    id: 'Blockchain Developer',
    name: 'Blockchain Developer',
    tagline: 'Solidity, EVM, Smart Contract Security, Testing & Web3 Integration',
    coreStack: ['Solidity', 'Foundry / Hardhat', 'EVM & Gas', 'Smart Contract Audits', 'ethers.js / wagmi'],
  },
  {
    id: 'Embedded Systems / IoT Engineer',
    name: 'Embedded Systems / IoT Engineer',
    tagline: 'Embedded C/C++, RTOS, SPI/I2C/UART, Microcontrollers & MQTT',
    coreStack: ['Embedded C/C++', 'FreeRTOS', 'SPI / I2C / UART', 'ARM Cortex-M', 'MQTT & Edge IoT'],
  },
];

export const DURATION_PRESETS = [
  { label: '30 Days', value: 30, desc: 'Intensive sprint' },
  { label: '60 Days', value: 60, desc: 'Balanced prep' },
  { label: '90 Days', value: 90, desc: 'Recommended standard' },
  { label: '120 Days', value: 120, desc: 'Deep mastery track' },
];

export const DEGREES = [
  'B.E / B.Tech',
  'B.Sc',
  'BCA',
  'M.E / M.Tech',
  'M.Sc',
  'MCA',
  'MBA',
  'Diploma',
  'Other',
];

export const SKILL_LEVELS = [
  { id: 'Beginner', label: 'Beginner', desc: 'Starting from fundamentals' },
  { id: 'Intermediate', label: 'Intermediate', desc: 'Know basics, need structure' },
  { id: 'Advanced', label: 'Advanced', desc: 'Targeting top product offers' },
];

export const DAILY_HOURS = [
  { id: '1 Hour', label: '1 Hour', desc: 'Focused daily habit' },
  { id: '2 Hours', label: '2 Hours', desc: 'Consistent campus pace' },
  { id: '3 Hours', label: '3 Hours', desc: 'Accelerated mastery' },
  { id: '4+ Hours', label: '4+ Hours', desc: 'Full immersion mode' },
];

export const PHASE_META = [
  {
    phaseNumber: 1,
    code: 'PHASE 01',
    title: 'FOUNDATION',
    rangeLabel: 'Day 1–15',
    description: 'Core fundamentals, syntax fluency, CS essentials, and daily problem-solving habits.',
  },
  {
    phaseNumber: 2,
    code: 'PHASE 02',
    title: 'SKILL DEVELOPMENT',
    rangeLabel: 'Day 16–40',
    description: 'Deep specialization in domain frameworks, tooling, architecture, and core patterns.',
  },
  {
    phaseNumber: 3,
    code: 'PHASE 03',
    title: 'PRACTICAL PROJECTS',
    rangeLabel: 'Day 41–65',
    description: 'End-to-end production-grade builds, testing, deployment, and portfolio storytelling.',
  },
  {
    phaseNumber: 4,
    code: 'PHASE 04',
    title: 'PLACEMENT PREPARATION',
    rangeLabel: 'Day 66–90',
    description: 'Mock interviews, resume refinement, aptitude speed drills, HR STAR stories, and final readiness.',
  },
];
