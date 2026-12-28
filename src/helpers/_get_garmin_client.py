import os
from dataclasses import dataclass

from dotenv import load_dotenv
from garminconnect import Garmin


@dataclass(frozen=True)
class GarminConfiguration:
    activity_fetch_limit: int


def get_garmin_client() -> tuple[Garmin, GarminConfiguration]:
    load_dotenv()

    print("Initializing Garmin client...")

    garmin_client = _get_garmin_client()
    garmin_configuration = _get_garmin_configuration()

    print("Garmin client authenticated successfully.")

    return garmin_client, garmin_configuration


def _get_garmin_client() -> Garmin:
    email = os.getenv("GARMIN_EMAIL")
    password = os.getenv("GARMIN_PASSWORD")

    if email and password:
        # Each workflow script logs in separately. To keep it to one password
        # login per run (several in a row invite a 429), the first script saves
        # its session in GARMIN_SESSION_DIR and the others reuse it. In GitHub
        # Actions this is the runner's temp folder, which is wiped after every
        # job, so each run still starts with a fresh email + password login.
        print("Using GARMIN_EMAIL / GARMIN_PASSWORD...")
        garmin_client = Garmin(email, password)
        garmin_client.login(tokenstore=os.getenv("GARMIN_SESSION_DIR") or None)
        return garmin_client

    # Only used when no email/password is set. A failed password login is never
    # retried with the token: it should fail visibly instead.
    garmin_auth_token = os.getenv("GARMIN_AUTH_TOKEN")

    if garmin_auth_token:
        print("GARMIN_EMAIL / GARMIN_PASSWORD not set, using GARMIN_AUTH_TOKEN...")
        garmin_client = Garmin()
        garmin_client.login(tokenstore=garmin_auth_token)
        return garmin_client

    raise ValueError(
        "GARMIN_EMAIL and GARMIN_PASSWORD are required "
        "(or GARMIN_AUTH_TOKEN as a fallback, see README_AUTH_SETUP.md)."
    )


def _get_garmin_configuration():
    return GarminConfiguration(
        activity_fetch_limit=int(os.getenv("GARMIN_ACTIVITIES_FETCH_LIMIT", "10")),
    )
