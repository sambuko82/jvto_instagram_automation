from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class Settings:
    project_root: Path
    output_dir: Path
    file_id: str
    local_json: Path | None = None
    drive_folder_id: str | None = None
    composio_api_key: str | None = None
    composio_user_id: str | None = None
    imgbb_api_key: str | None = None
    instagram_access_token: str | None = None
    instagram_user_id: str | None = None
    publish: bool = False
    agentic: bool = False
    agentic_provider: str | None = None
    review_priority_limit: int = 5
    google_maps_profile_url: str = 'https://g.page/r/Cf9pQvQqZvQZEBM/review'
    trip_photo_spreadsheet_id: str | None = None
    trip_photo_sheet_name: str = 'Sheet1'
    # The service account key itself, not a path: GitHub Actions hands secrets
    # over as environment values. Unset, the sheet is reached through Composio.
    google_sheets_credentials_json: str | None = None
    trip_post_interval_days: int = 4
    # Chosen by name, never by position: the connection administers five Pages
    # and the first one listed is not this business.
    facebook_page_name: str = 'Java Volcano Tour Operator'


def _load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding='utf-8').splitlines():
        if not line or line.strip().startswith('#') or '=' not in line:
            continue
        key, value = line.split('=', 1)
        os.environ.setdefault(key.strip(), value.strip())


def load_settings() -> Settings:
    project_root = Path(__file__).resolve().parents[2]
    _load_dotenv(project_root / '.env')

    output_dir = Path(os.getenv('OUTPUT_DIR', 'output')).resolve()
    if not output_dir.is_absolute():
        output_dir = (project_root / output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    return Settings(
        project_root=project_root,
        output_dir=output_dir,
        file_id=os.getenv('FILE_ID_GOOGLE_REVIEW_PAGE_1', '1ZlhSg1S1kEyfjA8AZIYL_fLOEFHJHVhn'),
        local_json=Path(os.getenv('LOCAL_JSON', '')).resolve() if os.getenv('LOCAL_JSON') else None,
        drive_folder_id=os.getenv('GOOGLE_DRIVE_FOLDER_ID') or os.getenv('GOOGLE_DRIVE_FOLDER') or None,
        composio_api_key=os.getenv('COMPOSIO_API_KEY') or None,
        composio_user_id=os.getenv('COMPOSIO_USER_ID') or None,
        imgbb_api_key=os.getenv('IMGBB_API_KEY') or None,
        instagram_access_token=os.getenv('INSTAGRAM_ACCESS_TOKEN') or None,
        instagram_user_id=os.getenv('INSTAGRAM_USER_ID') or None,
        publish=os.getenv('PUBLISH', '0').lower() in {'1', 'true', 'yes'},
        agentic=os.getenv('AGENTIC_EXTRACTION', '0').lower() in {'1', 'true', 'yes'},
        agentic_provider=os.getenv('AGENTIC_PROVIDER') or None,
        review_priority_limit=int(os.getenv('REVIEW_PRIORITY_LIMIT', '5')),
        google_maps_profile_url=os.getenv('JVTO_GOOGLE_MAPS_PROFILE_URL') or 'https://g.page/r/Cf9pQvQqZvQZEBM/review',
        trip_photo_spreadsheet_id=os.getenv('TRIP_PHOTO_SPREADSHEET_ID') or None,
        trip_photo_sheet_name=os.getenv('TRIP_PHOTO_SHEET_NAME', 'Sheet1'),
        google_sheets_credentials_json=os.getenv('GOOGLE_SHEETS_CREDENTIALS_JSON') or None,
        trip_post_interval_days=int(os.getenv('TRIP_POST_INTERVAL_DAYS') or '4'),
        facebook_page_name=os.getenv('FACEBOOK_PAGE_NAME') or 'Java Volcano Tour Operator',
    )
