# Insighta Labs+ CLI

Command-line interface for the Insighta Labs+ platform - Profile Intelligence System with authentication.

## Installation

```bash
# From source
cd insighta-cli
pip install -e .

# Or install directly
pip install insighta-cli
```

## Configuration

The CLI stores credentials at `~/.insighta/credentials.json`.

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `INSIGHTA_BASE_URL` | https://4mlncfwr-8000.uks1.devtunnels.ms | Backend API URL |

## Usage

### Authentication

#### Dev Login (PIN-based)
```bash
insighta login --dev
# Enter username and PIN (default: 123456)
```

#### GitHub OAuth
```bash
insighta login
# Opens browser for GitHub auth
# Enter authorization code from URL
```

#### Logout
```bash
insighta logout
```

#### Check Current User
```bash
insighta whoami
# Output: Username: john, Role: admin
```

### Profile Management

#### List Profiles
```bash
# Basic list (10 per page)
insighta profiles list

# With pagination
insighta profiles list --page 2 --limit 20

# With filters
insighta profiles list --gender male --country US --age-group young

# Search
insighta profiles list --search "john"
```

#### Create Profile (Admin only)
```bash
insighta profiles create "John Doe"
```

#### Export to CSV
```bash
# Basic export
insighta profiles export

# With filters
insighta profiles export --gender female --output my_profiles.csv

# Specific search
insighta profiles export --search "test" --output results.csv
```

## CLI Usage Reference

```
Usage: insighta [OPTIONS] COMMAND [ARGS]...

  Insighta Labs+ CLI - Profile Intelligence Tool

Options:
  --help  Show this message and exit.

Commands:
  login       Login to Insighta Labs+
  logout      Logout from Insighta Labs+
  profiles    Manage profiles
  whoami      Show current user
```

### Profiles Subcommands

```
Usage: insighta profiles [OPTIONS] COMMAND [ARGS]...

  Manage profiles

Commands:
  list     List profiles
  create   Create a new profile
  export   Export profiles to CSV
```

### List Options

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--page` | -p | 1 | Page number |
| `--limit` | -l | 10 | Items per page |
| `--gender` | -g | - | Filter by gender |
| `--country` | -c | - | Filter by country |
| `--age-group` | -a | - | Filter by age group |
| `--search` | -s | - | Search by name |

### Export Options

| Option | Default | Description |
|--------|---------|-------------|
| `--gender` | - | Filter by gender |
| `--country` | - | Filter by country |
| `--age-group` | - | Filter by age group |
| `--search` | - | Search by name |
| `--output` | profiles.csv | Output filename |

## Authentication Flow

### Dev Login
```
1. User runs: insighta login --dev
2. Enter username and PIN
3. CLI calls: POST /auth/dev {code: "123456", username: "user"}
4. Backend returns: {access_token, refresh_token, user: {...}}
5. CLI saves to: ~/.insighta/credentials.json
```

### GitHub OAuth
```
1. User runs: insighta login
2. CLI calls: GET /auth/login → gets GitHub URL
3. User opens URL in browser, authorizes
4. GitHub redirects to backend /auth/callback
5. Backend returns tokens
6. CLI saves to: ~/.insighta/credentials.json
```

### Token Handling
- **Storage**: `~/.insighta/credentials.json`
- **Format**:
  ```json
  {
    "access_token": "eyJ...",
    "refresh_token": "eyJ...",
    "username": "john",
    "role": "admin"
  }
  ```
- **Usage**: Included in Authorization header for API calls

## Role-Based Access

| Role | Permissions |
|------|-------------|
| **admin** | All operations: list, create, delete, export |
| **analyst** | Read-only: list, export (no create/delete) |

If a non-admin tries to create/delete profiles, the CLI shows:
```
Error: 403 - Admin access required
```

## Error Handling

Common errors and solutions:

| Error | Cause | Solution |
|-------|-------|----------|
| `Not logged in` | No credentials | Run `insighta login` first |
| `401 Unauthorized` | Token expired | Run `insighta login` again |
| `403 Forbidden` | Not admin | Use admin account |
| `Rate limit exceeded` | Too many requests | Wait 1 minute |

## Uninstallation

```bash
pip uninstall insighta-cli
rm -rf ~/.insighta
```

## Development

### Requirements
- Python 3.8+
- click
- requests

### Run from Source
```bash
cd insighta-cli
python -m insighta_cli.main login
```