


import json
import os
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import boto3
from datetime import datetime

def lambda_handler(event, context):
    # --- 1. Load credentials from environment variables ---
    client_id = os.environ.get('client_id')
    client_secret = os.environ.get('client_secret')

    client_credentials_manager = SpotifyClientCredentials(
        client_id=client_id,
        client_secret=client_secret
    )
    sp = spotipy.Spotify(client_credentials_manager=client_credentials_manager)

    # --- 2. Specify playlist URI (can be ID or full URL) ---
    # Your playlist
    playlist_URI = '6VOedaf3eNWDOVpa9Qdlvg'

    # --- 3. Pagination logic to fetch ALL tracks ---
    all_tracks = []
    limit = 100
    offset = 0

    while True:
        response = sp.playlist_tracks(playlist_URI, limit=limit, offset=offset)
        items = response.get('items', [])
        all_tracks.extend(items)

        print(f"Fetched {len(items)} tracks in this page (offset={offset})")

        # If there is no next page, exit loop
        if response.get('next') is None:
            break

        # Increment offset for next batch
        offset += limit

    # Create a final Spotify object with all items consolidated
    spotify_data = response
    spotify_data['items'] = all_tracks

    total_tracks = len(all_tracks)
    print(f" Total tracks fetched: {total_tracks}")

    # --- 4. Prepare S3 filename ---
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"spotify_raw_{timestamp}.json"
    s3_key = f"raw_data/to_processed/{filename}"

    # --- 5. Upload to S3 ---
    s3 = boto3.client('s3')
    s3.put_object(
        Bucket='spotify-etl-project-smit',
        Key=s3_key,
        Body=json.dumps(spotify_data)
    )

    print(f" Raw data stored at s3://spotify-etl-project-smit/{s3_key}")

    # --- 6. Return response ---
    return {
        "status": "success",
        "playlist_id": playlist_URI,
        "tracks_fetched": total_tracks,
        "s3_key": s3_key
    }

