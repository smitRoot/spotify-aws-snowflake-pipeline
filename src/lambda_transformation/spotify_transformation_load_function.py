import json
import boto3
from io import StringIO
import pandas as pd
from datetime import datetime
import os

def album(data):
    album_list = []
    for row in data['items']:
        album_data = row.get('track', {}).get('album', {})
        album_list.append({
            'album_id': album_data.get('id'),
            'name': album_data.get('name'),
            'release_date': album_data.get('release_date'),
            'total_tracks': album_data.get('total_tracks'),
            'url': album_data.get('external_urls', {}).get('spotify')
        })
    return album_list

def artist(data):
    artist_list = []
    for row in data['items']:
        track = row.get('track', {})
        for artist_data in track.get('artists', []):
            artist_list.append({
                'artist_id': artist_data.get('id'),
                'artist_name': artist_data.get('name'),
                'external_url': artist_data.get('href')
            })
    return artist_list

def songs(data):
    song_list = []
    for row in data['items']:
        track = row.get('track', {})
        album_data = track.get('album', {})
        song_list.append({
            'song_id': track.get('id'),
            'song_name': track.get('name'),
            'duration_ms': track.get('duration_ms'),
            'url': track.get('external_urls', {}).get('spotify'),
            'popularity': track.get('popularity'),
            'song_added': row.get('added_at'),
            'album_id': album_data.get('id'),
            'artist_id': album_data.get('artists', [{}])[0].get('id')
        })
    return song_list

def lambda_handler(event, context):
    s3 = boto3.client('s3')
    s3_resource = boto3.resource('s3')
    
    Bucket = os.environ.get('RAW_BUCKET', 'spotify-etl-project-smit')
    raw_prefix = os.environ.get('RAW_PREFIX', 'raw_data/to_processed')
    date_str = datetime.now().strftime("%Y-%m-%d")

    spotify_data = []
    spotify_keys = []

    # --- 1. Read raw files ---
    response = s3.list_objects(Bucket=Bucket, Prefix=raw_prefix)
    contents = response.get('Contents', [])

    if not contents:
        print("No files found in raw_data/to_processed/")
        return {"status": "no_files"}

    for file in contents:
        file_key = file['Key']
        if file_key.endswith('.json') or file_key.endswith('.json.gz'):
            obj = s3.get_object(Bucket=Bucket, Key=file_key)
            file_body = obj['Body'].read()
            try:
                # If gzipped JSON
                import gzip
                file_body = gzip.decompress(file_body)
            except:
                pass  # if not gzip, ignore

            json_data = json.loads(file_body)
            spotify_data.append(json_data)
            spotify_keys.append(file_key)

    # --- 2. Transform & Upload ---
    for data in spotify_data:
        album_list = album(data)
        artist_list = artist(data)
        song_list = songs(data)

        album_df = pd.DataFrame(album_list).drop_duplicates(subset=['album_id'])
        artist_df = pd.DataFrame(artist_list).drop_duplicates(subset=['artist_id'])
        song_df = pd.DataFrame(song_list)

        # Convert date fields
        album_df['release_date'] = pd.to_datetime(album_df['release_date'], errors='coerce')
        song_df['song_added'] = pd.to_datetime(song_df['song_added'], errors='coerce')

        # --- Build partitioned file paths ---
        songs_key = f"transformed_data/songs_data/dt={date_str}/songs.csv"
        album_key = f"transformed_data/album_data/dt={date_str}/albums.csv"
        artist_key = f"transformed_data/artist_data/dt={date_str}/artists.csv"

        def write_csv_to_s3(df, key):
            csv_buffer = StringIO()
            df.to_csv(csv_buffer, index=False)
            s3.put_object(Bucket=Bucket, Key=key, Body=csv_buffer.getvalue())
            print(f"✅ Uploaded: s3://{Bucket}/{key}")

        write_csv_to_s3(song_df, songs_key)
        write_csv_to_s3(album_df, album_key)
        write_csv_to_s3(artist_df, artist_key)

    # --- 3. Move raw files to processed folder ---
    for key in spotify_keys:
        filename = key.split("/")[-1]
        dest_key = f"raw_data/processed/{filename}"
        s3_resource.meta.client.copy(
            {'Bucket': Bucket, 'Key': key}, Bucket, dest_key
        )
        s3_resource.Object(Bucket, key).delete()
        print(f"📦 Moved raw file to processed: {dest_key}")

    return {
        "status": "success",
        "files_transformed": len(spotify_keys),
        "target_date_partition": date_str
    }
