#!/usr/bin/env python
"""
Example Python client for AutoCaptions API.
Demonstrates how to interact with the API programmatically.
"""

import requests
import json
import time
from pathlib import Path
from typing import Optional, Dict, Any
from dataclasses import dataclass


@dataclass
class APIClient:
    """Client for AutoCaptions API."""
    
    base_url: str = "http://localhost:8000"
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    
    def _headers(self) -> Dict[str, str]:
        """Get request headers with auth token."""
        headers = {"Content-Type": "application/json"}
        if self.access_token:
            headers["Authorization"] = f"Bearer {self.access_token}"
        return headers
    
    def _request(
        self,
        method: str,
        endpoint: str,
        **kwargs
    ) -> requests.Response:
        """Make HTTP request."""
        url = f"{self.base_url}{endpoint}"
        
        if "headers" not in kwargs:
            kwargs["headers"] = self._headers()
        else:
            # Merge headers
            kwargs["headers"].update(self._headers())
        
        response = requests.request(method, url, **kwargs)
        response.raise_for_status()
        return response
    
    # Auth Endpoints
    def register(
        self,
        username: str,
        email: str,
        password: str,
        first_name: str = "",
        last_name: str = ""
    ) -> Dict[str, Any]:
        """Register a new user."""
        response = self._request(
            "POST",
            "/api/v1/auth/register",
            json={
                "username": username,
                "email": email,
                "password": password,
                "first_name": first_name,
                "last_name": last_name
            }
        )
        return response.json()
    
    def login(self, email: str, password: str) -> Dict[str, Any]:
        """Login and get tokens."""
        response = self._request(
            "POST",
            "/api/v1/auth/login",
            json={"email": email, "password": password}
        )
        data = response.json()
        
        # Store tokens
        self.access_token = data.get("access_token")
        self.refresh_token = data.get("refresh_token")
        
        return data
    
    def get_profile(self) -> Dict[str, Any]:
        """Get current user profile."""
        response = self._request("GET", "/api/v1/auth/me")
        return response.json()
    
    def refresh(self) -> Dict[str, Any]:
        """Refresh access token."""
        response = self._request(
            "POST",
            "/api/v1/auth/refresh",
            json={"refresh_token": self.refresh_token}
        )
        data = response.json()
        self.access_token = data.get("access_token")
        return data
    
    # Video Endpoints
    def upload_video(self, video_path: str) -> Dict[str, Any]:
        """Upload a video file."""
        video_path = Path(video_path)
        if not video_path.exists():
            raise FileNotFoundError(f"Video file not found: {video_path}")
        
        with open(video_path, "rb") as f:
            files = {"file": f}
            response = requests.post(
                f"{self.base_url}/api/v1/videos/upload",
                files=files,
                headers={"Authorization": f"Bearer {self.access_token}"}
            )
        
        response.raise_for_status()
        return response.json()
    
    def get_videos(self, skip: int = 0, limit: int = 50) -> list:
        """List user videos."""
        response = self._request(
            "GET",
            f"/api/v1/videos?skip={skip}&limit={limit}"
        )
        return response.json()
    
    def get_video(self, video_id: int) -> Dict[str, Any]:
        """Get video metadata."""
        response = self._request("GET", f"/api/v1/videos/{video_id}")
        return response.json()
    
    def delete_video(self, video_id: int) -> bool:
        """Delete a video."""
        self._request("DELETE", f"/api/v1/videos/{video_id}")
        return True
    
    # Transcription Endpoints
    def get_transcription_status(self, transcription_id: int) -> Dict[str, Any]:
        """Get transcription status."""
        response = self._request(
            "GET",
            f"/api/v1/transcriptions/{transcription_id}/status"
        )
        return response.json()
    
    def get_transcription(self, transcription_id: int) -> Dict[str, Any]:
        """Get complete transcription with segments."""
        response = self._request(
            "GET",
            f"/api/v1/transcriptions/{transcription_id}"
        )
        return response.json()
    
    def export_transcription(
        self,
        transcription_id: int,
        format: str = "json",
        include_timestamps: bool = True,
        include_confidence: bool = True
    ) -> str:
        """Export transcription in specified format."""
        response = self._request(
            "POST",
            f"/api/v1/transcriptions/{transcription_id}/export",
            json={
                "format": format,
                "include_timestamps": include_timestamps,
                "include_confidence": include_confidence
            }
        )
        return response.text
    
    def process_transcription(self, transcription_id: int) -> Dict[str, Any]:
        """Process transcription synchronously (blocking)."""
        response = self._request(
            "POST",
            f"/api/v1/transcriptions/{transcription_id}/process"
        )
        return response.json()
    
    def poll_transcription(
        self,
        transcription_id: int,
        max_wait: int = 300,
        poll_interval: int = 2
    ) -> Dict[str, Any]:
        """
        Poll for transcription completion.
        
        Args:
            transcription_id: ID to poll
            max_wait: Maximum wait time in seconds
            poll_interval: Seconds between polls
            
        Returns:
            Completed transcription data
        """
        start_time = time.time()
        
        while (time.time() - start_time) < max_wait:
            status = self.get_transcription_status(transcription_id)
            
            if status["status"] == "completed":
                return self.get_transcription(transcription_id)
            
            if status["status"] == "failed":
                raise Exception(
                    f"Transcription failed: {status.get('error_message')}"
                )
            
            print(f"Status: {status['status']}... waiting {poll_interval}s")
            time.sleep(poll_interval)
        
        raise TimeoutError(
            f"Transcription did not complete within {max_wait} seconds"
        )


# Example usage
def main():
    """Demonstrate API usage."""
    
    # Initialize client
    client = APIClient(base_url="http://localhost:8000")
    
    print("=" * 60)
    print("AutoCaptions API Client Example")
    print("=" * 60)
    
    # 1. Register user
    print("\n1. Registering user...")
    try:
        user = client.register(
            username="demo_user",
            email="demo@example.com",
            password="DemoPassword123",
            first_name="Demo",
            last_name="User"
        )
        print(f"✓ Registered: {user['username']}")
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 409:
            print("  (User already exists, proceeding with login)")
        else:
            raise
    
    # 2. Login
    print("\n2. Logging in...")
    tokens = client.login("demo@example.com", "DemoPassword123")
    print(f"✓ Logged in")
    print(f"  Access token: {tokens['access_token'][:50]}...")
    print(f"  Expires in: {tokens['expires_in']} seconds")
    
    # 3. Get profile
    print("\n3. Getting user profile...")
    profile = client.get_profile()
    print(f"✓ Profile: {profile['first_name']} {profile['last_name']}")
    print(f"  Username: {profile['username']}")
    print(f"  Email: {profile['email']}")
    
    # 4. Upload video (example - create dummy file)
    print("\n4. Uploading video...")
    # Create a dummy video file for demonstration
    dummy_video = Path("demo_video.mp4")
    dummy_video.write_bytes(b"dummy video content" * 1000)  # Make it > 100KB
    
    try:
        upload_result = client.upload_video(str(dummy_video))
        video_id = upload_result["video_id"]
        transcription_id = upload_result["transcription_id"]
        
        print(f"✓ Video uploaded")
        print(f"  Video ID: {video_id}")
        print(f"  Transcription ID: {transcription_id}")
        print(f"  File size: {upload_result['file_size']} bytes")
        print(f"  Duration: {upload_result['duration']} seconds")
        
        # 5. List videos
        print("\n5. Listing videos...")
        videos = client.get_videos()
        print(f"✓ Found {len(videos)} video(s)")
        for video in videos:
            print(f"  - {video['original_filename']} ({video['format']})")
            print(f"    Status: {video['transcription_status']}")
        
        # 6. Get transcription status
        print("\n6. Checking transcription status...")
        status = client.get_transcription_status(transcription_id)
        print(f"✓ Status: {status['status']}")
        print(f"  Created at: {status['created_at']}")
        
        # 7. Process transcription (synchronously)
        print("\n7. Processing transcription...")
        print("  (This may take a while depending on video length)")
        
        try:
            result = client.process_transcription(transcription_id)
            print(f"✓ Transcription completed!")
            print(f"  Raw text: {result['raw_text'][:100]}...")
            print(f"  Language: {result['language']}")
            print(f"  Segments: {len(result['segments'])}")
            print(f"  Processing time: {result['processing_time']}s")
            print(f"  Average confidence: {result['average_confidence']:.2%}")
            
            # 8. Display segments
            print("\n8. Transcription segments:")
            for seg in result['segments'][:3]:  # Show first 3
                print(f"  [{seg['start']:.1f}s - {seg['end']:.1f}s]")
                print(f"    Text: {seg['text']}")
                print(f"    Confidence: {seg['confidence']:.1%}")
            
            if len(result['segments']) > 3:
                print(f"  ... and {len(result['segments']) - 3} more")
            
            # 9. Export captions
            print("\n9. Exporting captions...")
            
            # Export as JSON
            json_export = client.export_transcription(
                transcription_id,
                format="json"
            )
            print("✓ JSON export:")
            json_data = json.loads(json_export)
            print(f"  Segments in export: {len(json_data['segments'])}")
            
            # Export as SRT
            srt_export = client.export_transcription(
                transcription_id,
                format="srt"
            )
            print("\n✓ SRT export (first 200 chars):")
            print(srt_export[:200] + "...")
            
        except Exception as e:
            print(f"⚠ Note: {e}")
            print("  (Whisper transcription requires ffmpeg and model download)")
        
        # 10. Clean up (optional)
        print("\n10. Cleanup...")
        client.delete_video(video_id)
        print("✓ Video deleted")
        
    finally:
        # Remove dummy file
        if dummy_video.exists():
            dummy_video.unlink()
    
    print("\n" + "=" * 60)
    print("Example completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()
