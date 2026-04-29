import click
import os
import json
from pathlib import Path

CREDENTIALS_DIR = Path.home() / ".insighta"
CREDENTIALS_FILE = CREDENTIALS_DIR / "credentials.json"

BASE_URL = os.getenv("INSIGHTA_BASE_URL", "https://4mlncfwr-8000.uks1.devtunnels.ms")


def get_credentials():
    if not CREDENTIALS_FILE.exists():
        return None

    with open(CREDENTIALS_FILE, "r") as f:
        return json.load(f)


def save_credentials(data: dict):
    CREDENTIALS_DIR.mkdir(parents=True, exist_ok=True)
    with open(CREDENTIALS_FILE, "w") as f:
        json.dump(data, f, indent=2)


def clear_credentials():
    if CREDENTIALS_FILE.exists():
        CREDENTIALS_FILE.unlink()


@click.group()
def cli():
    """Insighta Labs+ CLI - Profile Intelligence Tool"""
    pass


@cli.command()
@click.option("--dev", is_flag=True, help="Use dev login with PIN")
@click.option("--pin", default="123456", help="PIN code for dev login")
def login(dev, pin):
    """Login to Insighta Labs+"""
    credentials = get_credentials()

    if credentials:
        click.echo(f"Already logged in as {credentials.get('username')}")
        click.echo("Use 'insighta logout' to log out first")
        return

    if dev:
        import requests

        username = click.prompt("Username")

        response = requests.post(
            f"{BASE_URL}/auth/dev", json={"code": pin, "username": username}
        )

        if response.status_code == 200:
            data = response.json()
            save_credentials(
                {
                    "access_token": data["access_token"],
                    "refresh_token": data["refresh_token"],
                    "username": data["user"]["username"],
                    "role": data["user"]["role"],
                }
            )
            click.echo(
                f"Logged in as {data['user']['username']} ({data['user']['role']})"
            )
        else:
            click.echo(f"Login failed: {response.text}")
    else:
        click.echo("GitHub OAuth login:")
        click.echo(f"1. Open: {BASE_URL}/auth/login")
        click.echo("2. Complete authentication in browser")
        code = click.prompt("Enter authorization code (from URL)")

        import requests

        response = requests.get(
            f"{BASE_URL}/auth/callback", params={"code": code, "state": "cli"}
        )

        if response.status_code == 200:
            data = response.json()
            save_credentials(
                {
                    "access_token": data["access_token"],
                    "refresh_token": data["refresh_token"],
                    "username": data["user"]["username"],
                    "role": data["user"]["role"],
                }
            )
            click.echo(
                f"Logged in as {data['user']['username']} ({data['user']['role']})"
            )
        else:
            click.echo(f"Login failed: {response.text}")


@cli.command()
def logout():
    """Logout from Insighta Labs+"""
    clear_credentials()
    click.echo("Logged out")


@cli.group()
def profiles():
    """Manage profiles"""
    pass


@profiles.command("list")
@click.option("--page", default=1, help="Page number")
@click.option("--limit", default=10, help="Items per page")
@click.option("--gender", help="Filter by gender")
@click.option("--country", help="Filter by country")
@click.option("--age-group", help="Filter by age group")
@click.option("--search", help="Search by name")
def list_profiles(page, limit, gender, country, age_group, search):
    """List profiles"""
    import requests

    credentials = get_credentials()
    if not credentials:
        click.echo("Not logged in. Use 'insighta login' first")
        return

    params = {"page": page, "limit": limit}
    if gender:
        params["gender"] = gender
    if country:
        params["country_id"] = country
    if age_group:
        params["age_group"] = age_group
    if search:
        params["search"] = search

    headers = {"Authorization": f"Bearer {credentials['access_token']}"}

    response = requests.get(
        f"{BASE_URL}/api/v1/profiles", params=params, headers=headers
    )

    if response.status_code == 200:
        data = response.json()
        click.echo(
            f"\nShowing {data['count']} of {data['total']} profiles (page {data['page']}/{data['pages']})\n"
        )

        for p in data["data"]:
            click.echo(
                f"  {p['name']} - {p.get('gender', 'N/A')} | {p.get('age_group', 'N/A')} | {p.get('country_id', 'N/A')}"
            )

        click.echo(f"\nPage {data['page']} of {data['pages']}")
    else:
        click.echo(f"Error: {response.text}")


@profiles.command("create")
@click.argument("name")
def create_profile(name):
    """Create a new profile"""
    import requests

    credentials = get_credentials()
    if not credentials:
        click.echo("Not logged in. Use 'insighta login' first")
        return

    if credentials.get("role") != "admin":
        click.echo("Admin access required to create profiles")
        return

    headers = {"Authorization": f"Bearer {credentials['access_token']}"}

    response = requests.post(
        f"{BASE_URL}/api/v1/profiles", json={"name": name}, headers=headers
    )

    if response.status_code == 201:
        data = response.json()
        click.echo(f"Profile created: {data['data']['name']}")
    else:
        click.echo(f"Error: {response.text}")


@profiles.command("export")
@click.option("--gender", help="Filter by gender")
@click.option("--country", help="Filter by country")
@click.option("--age-group", help="Filter by age group")
@click.option("--search", help="Search by name")
@click.option("--output", default="profiles.csv", help="Output file")
def export_profiles(gender, country, age_group, search, output):
    """Export profiles to CSV"""
    import requests

    credentials = get_credentials()
    if not credentials:
        click.echo("Not logged in. Use 'insighta login' first")
        return

    params = {}
    if gender:
        params["gender"] = gender
    if country:
        params["country_id"] = country
    if age_group:
        params["age_group"] = age_group
    if search:
        params["search"] = search

    headers = {"Authorization": f"Bearer {credentials['access_token']}"}

    response = requests.get(
        f"{BASE_URL}/api/v1/profiles/export/csv", params=params, headers=headers
    )

    if response.status_code == 200:
        with open(output, "w") as f:
            f.write(response.text)
        click.echo(f"Exported to {output}")
    else:
        click.echo(f"Error: {response.text}")


@cli.command()
def whoami():
    """Show current user"""
    credentials = get_credentials()
    if not credentials:
        click.echo("Not logged in")
        return

    click.echo(f"Username: {credentials.get('username')}")
    click.echo(f"Role: {credentials.get('role')}")


if __name__ == "__main__":
    cli()
