# Asana RL Environment Seed Data Generator

This project generates realistic, high-quality seed data for a reinforcement learning environment simulating Asana, an enterprise project management platform. The simulation represents a B2B SaaS company with 5,000-10,000 employees using Asana for product development, marketing, and operations workflows.

## Overview

The generator creates a comprehensive SQLite database containing:
- Organizations/Workspaces
- Teams and team memberships
- Projects (product development, marketing, operations)
- Sections within projects
- Tasks and subtasks with realistic hierarchies
- Comments and activity stories
- Custom fields and their values
- Tags and task-tag associations
- Attachments

## Features

- **Realistic Data Generation**: Uses LLM-generated content, real-world data sources, and evidence-based distributions
- **Temporal Consistency**: Ensures all time-based fields are logically consistent
- **Relational Integrity**: Maintains referential integrity and business logic constraints
- **Configurable**: Database size, date ranges, and other parameters are externalized
- **Well-Documented**: Comprehensive methodology and design decisions

## Setup

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd asana-seed-data-generator
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
```

Edit `.env` and add your API keys:
- `OPENAI_API_KEY`: Your OpenAI API key (for LLM content generation)
- Optional: Other API keys for data scraping if needed



## Usage

### Basic Usage

Run the generator with default settings:

```bash
python src/main.py
```

This will:
1. Create the database schema
2. Generate all seed data
3. Save the final database to `output/asana_simulation.sqlite`

### Configuration

You can configure the generation by modifying `src/config.py` or setting environment variables:

- `ORGANIZATION_SIZE`: Number of employees (default: 7500, range: 5000-10000)
- `DATE_RANGE_MONTHS`: Historical data range in months (default: 6)
- `TASK_COMPLETION_RATE`: Overall task completion rate (default: 0.65)
- `LLM_TEMPERATURE`: Temperature for LLM generation (default: 0.8)

Example:
```bash
ORGANIZATION_SIZE=6000 DATE_RANGE_MONTHS=12 python src/main.py
```

## Project Structure

```
├── README.md                    # This file
├── requirements.txt             # Python dependencies
├── schema.sql                   # Complete DDL for SQLite
├── .env.example                 # Environment variable template
├── src/
│   ├── main.py                  # Entry point / orchestration
│   ├── config.py                # Configuration settings
│   ├── scrapers/                # Modules for fetching external data
│   │   ├── __init__.py
│   │   ├── company_names.py     # Scrapes company names
│   │   └── project_templates.py # Fetches project templates
│   ├── generators/              # Data generation logic
│   │   ├── __init__.py
│   │   ├── organizations.py
│   │   ├── users.py
│   │   ├── teams.py
│   │   ├── projects.py
│   │   ├── tasks.py
│   │   ├── comments.py
│   │   ├── tags.py
│   │   └── custom_fields.py
│   ├── models/                  # Data models
│   │   ├── __init__.py
│   │   └── database.py          # Database connection and utilities
│   └── utils/                   # Helpers
│       ├── __init__.py
│       ├── llm.py               # LLM API calls
│       ├── dates.py             # Date generation utilities
│       ├── names.py             # Name generation utilities
│       └── distributions.py     # Statistical distributions
├── prompts/                     # LLM prompts
│   ├── task_names.txt
│   ├── task_descriptions.txt
│   └── project_names.txt
└── output/
    └── asana_simulation.sqlite  # Final database (generated)
```

## Output

The generator produces a SQLite database at `output/asana_simulation.sqlite` containing all generated seed data. You can inspect it using any SQLite client:

```bash
sqlite3 output/asana_simulation.sqlite
.tables
SELECT COUNT(*) FROM tasks;
```

## Methodology

See `DOCUMENTATION.md` for detailed methodology including:
- Database schema design decisions
- Column-by-column data generation strategies
- Real-world data sources and benchmarks
- LLM prompt templates
- Temporal and relational consistency rules

## Troubleshooting

### Common Issues

1. **API Key Error**: Make sure your `.env` file contains a valid `OPENAI_API_KEY`
2. **Database Locked**: Close any SQLite clients that have the database open
3. **Memory Issues**: For very large organizations, consider reducing `ORGANIZATION_SIZE`

### Logging

The generator logs to both console and `logs/generator.log`. Check the log file for detailed error messages.

## License

This project is created for the Scalar Research Scientist Internship assignment.

## Contact

For questions or issues, please refer to the assignment documentation.

