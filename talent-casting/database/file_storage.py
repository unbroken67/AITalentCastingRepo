"""
File-based Storage System
Replaces PostgreSQL with JSON file storage for simpler deployment
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
import uuid

class FileStorage:
    """Simple file-based storage using JSON files"""

    def __init__(self, storage_dir: str = "./data/storage"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)

        # Create subdirectories for each data type
        self.projects_dir = self.storage_dir / "projects"
        self.scripts_dir = self.storage_dir / "scripts"
        self.roles_dir = self.storage_dir / "roles"
        self.candidates_dir = self.storage_dir / "candidates"
        self.videos_dir = self.storage_dir / "videos"
        self.reports_dir = self.storage_dir / "reports"

        for dir_path in [self.projects_dir, self.scripts_dir, self.roles_dir,
                         self.candidates_dir, self.videos_dir, self.reports_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)

    def _save_json(self, file_path: Path, data: dict):
        """Save data to JSON file"""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=str)

    def _load_json(self, file_path: Path) -> Optional[dict]:
        """Load data from JSON file"""
        if not file_path.exists():
            return None
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _list_files(self, directory: Path) -> List[Path]:
        """List all JSON files in directory"""
        return sorted(directory.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)

    # Project operations
    def create_project(self, project_data: dict) -> str:
        """Create a new project"""
        project_id = project_data.get("id", str(uuid.uuid4()))
        project_data["id"] = project_id
        project_data["created_at"] = project_data.get("created_at", datetime.utcnow().isoformat())
        project_data["updated_at"] = datetime.utcnow().isoformat()

        file_path = self.projects_dir / f"{project_id}.json"
        self._save_json(file_path, project_data)
        return project_id

    def get_project(self, project_id: str) -> Optional[dict]:
        """Get project by ID"""
        file_path = self.projects_dir / f"{project_id}.json"
        return self._load_json(file_path)

    def get_project_by_name(self, name: str) -> Optional[dict]:
        """Get project by name"""
        for file_path in self._list_files(self.projects_dir):
            project = self._load_json(file_path)
            if project and project.get("name") == name:
                return project
        return None

    def list_projects(self) -> List[dict]:
        """List all projects"""
        projects = []
        for file_path in self._list_files(self.projects_dir):
            project = self._load_json(file_path)
            if project:
                projects.append(project)
        return projects

    # Script operations
    def create_script(self, script_data: dict) -> str:
        """Create a new script"""
        script_id = script_data.get("id", str(uuid.uuid4()))
        script_data["id"] = script_id
        script_data["created_at"] = script_data.get("created_at", datetime.utcnow().isoformat())

        file_path = self.scripts_dir / f"{script_id}.json"
        self._save_json(file_path, script_data)
        return script_id

    def get_script(self, script_id: str) -> Optional[dict]:
        """Get script by ID"""
        file_path = self.scripts_dir / f"{script_id}.json"
        return self._load_json(file_path)

    def list_scripts(self, skip: int = 0, limit: int = 100) -> tuple[List[dict], int]:
        """List scripts with pagination"""
        all_files = self._list_files(self.scripts_dir)
        total = len(all_files)

        scripts = []
        for file_path in all_files[skip:skip+limit]:
            script = self._load_json(file_path)
            if script:
                scripts.append(script)

        return scripts, total

    def get_scripts_by_project(self, project_id: str) -> List[dict]:
        """Get all scripts for a specific project"""
        scripts = []
        for file_path in self._list_files(self.scripts_dir):
            script = self._load_json(file_path)
            if script and script.get("project_id") == project_id:
                scripts.append(script)
        # Sort by created_at descending (most recent first)
        scripts.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return scripts

    # Role operations
    def create_role(self, role_data: dict) -> str:
        """Create a new role"""
        role_id = role_data.get("id", str(uuid.uuid4()))
        role_data["id"] = role_id
        role_data["created_at"] = role_data.get("created_at", datetime.utcnow().isoformat())

        file_path = self.roles_dir / f"{role_id}.json"
        self._save_json(file_path, role_data)
        return role_id

    def get_role(self, role_id: str) -> Optional[dict]:
        """Get role by ID"""
        file_path = self.roles_dir / f"{role_id}.json"
        return self._load_json(file_path)

    def get_roles_by_script(self, script_id: str) -> List[dict]:
        """Get all roles for a script"""
        roles = []
        for file_path in self._list_files(self.roles_dir):
            role = self._load_json(file_path)
            if role and role.get("script_id") == script_id:
                roles.append(role)
        return roles

    # Candidate operations
    def create_candidate(self, candidate_data: dict) -> str:
        """Create a new candidate"""
        candidate_id = candidate_data.get("id", str(uuid.uuid4()))
        candidate_data["id"] = candidate_id
        candidate_data["created_at"] = candidate_data.get("created_at", datetime.utcnow().isoformat())

        file_path = self.candidates_dir / f"{candidate_id}.json"
        self._save_json(file_path, candidate_data)
        return candidate_id

    def get_candidate(self, candidate_id: str) -> Optional[dict]:
        """Get candidate by ID"""
        file_path = self.candidates_dir / f"{candidate_id}.json"
        return self._load_json(file_path)

    def get_candidates_by_role(self, role_id: str) -> List[dict]:
        """Get all candidates for a role"""
        candidates = []
        for file_path in self._list_files(self.candidates_dir):
            candidate = self._load_json(file_path)
            if candidate and candidate.get("role_id") == role_id:
                candidates.append(candidate)
        return candidates

    # Video operations
    def create_video(self, video_data: dict) -> str:
        """Create a new video record"""
        video_id = video_data.get("id", str(uuid.uuid4()))
        video_data["id"] = video_id
        video_data["created_at"] = video_data.get("created_at", datetime.utcnow().isoformat())

        file_path = self.videos_dir / f"{video_id}.json"
        self._save_json(file_path, video_data)
        return video_id

    def get_video(self, video_id: str) -> Optional[dict]:
        """Get video by ID"""
        file_path = self.videos_dir / f"{video_id}.json"
        return self._load_json(file_path)

    def get_videos_by_candidate(self, candidate_id: str) -> List[dict]:
        """Get all videos for a candidate"""
        videos = []
        for file_path in self._list_files(self.videos_dir):
            video = self._load_json(file_path)
            if video and video.get("candidate_id") == candidate_id:
                videos.append(video)
        return videos

    def get_video_by_candidate(self, candidate_id: str) -> Optional[dict]:
        """Get the most recent video for a candidate"""
        videos = self.get_videos_by_candidate(candidate_id)
        return videos[0] if videos else None

    def get_videos_by_task(self, task_id: str) -> List[dict]:
        """Get all videos for a specific analysis task"""
        videos = []
        for file_path in self._list_files(self.videos_dir):
            video = self._load_json(file_path)
            if video and video.get("task_id") == task_id:
                videos.append(video)
        # Sort by updated_at descending
        videos.sort(key=lambda x: x.get("updated_at", ""), reverse=True)
        return videos

    # Report operations
    def create_report(self, report_data: dict) -> str:
        """Create a new report"""
        report_id = report_data.get("id", str(uuid.uuid4()))
        report_data["id"] = report_id
        report_data["generated_at"] = report_data.get("generated_at", datetime.utcnow().isoformat())

        file_path = self.reports_dir / f"{report_id}.json"
        self._save_json(file_path, report_data)
        return report_id

    def get_report(self, report_id: str) -> Optional[dict]:
        """Get report by ID"""
        file_path = self.reports_dir / f"{report_id}.json"
        return self._load_json(file_path)

    def get_reports_by_project(self, project_id: str) -> List[dict]:
        """Get all reports for a project"""
        reports = []
        for file_path in self._list_files(self.reports_dir):
            report = self._load_json(file_path)
            if report and report.get("project_id") == project_id:
                reports.append(report)
        return reports

# Global instance
file_storage = FileStorage()
