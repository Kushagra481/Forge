import pytest
from httpx import AsyncClient, ASGITransport
from forge.api.main import app

@pytest.mark.asyncio
async def test_health_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        res = await client.get("/health")
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "healthy"
        assert "providers" in data

@pytest.mark.asyncio
async def test_repository_and_issue_workflow():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        # Create Repo
        repo_res = await client.post("/api/v1/repositories", json={
            "name": "forge-sample-repo",
            "git_url": "https://github.com/forge/sample.git",
            "default_branch": "main",
            "storage_path": "./storage_data/sample"
        })
        assert repo_res.status_code == 201
        repo_id = repo_res.json()["id"]

        # Create Issue
        issue_res = await client.post("/api/v1/issues", json={
            "repository_id": repo_id,
            "title": "Fix division by zero",
            "description": "divide(10, 0) raises unhandled ZeroDivisionError"
        })
        assert issue_res.status_code == 201
        issue_id = issue_res.json()["id"]

        # Create Run
        run_res = await client.post("/api/v1/runs", json={
            "issue_id": issue_id,
            "max_allowed_cost": 2.00
        })
        assert run_res.status_code == 201
        run_data = run_res.json()
        assert run_data["issue_id"] == issue_id
        assert run_data["status"] in ["awaiting_approval", "completed"]

        # Approve Run
        approve_res = await client.post(f"/api/v1/runs/{run_data['id']}/approve", json={
            "approved": True,
            "comments": "Patch verified cleanly"
        })
        assert approve_res.status_code == 200
        assert approve_res.json()["approved"] is True

        # Get Run Steps
        steps_res = await client.get(f"/api/v1/runs/{run_data['id']}/steps")
        assert steps_res.status_code == 200
        assert isinstance(steps_res.json(), list)

        # Delete Repo
        del_res = await client.delete(f"/api/v1/repositories/{repo_id}")
        assert del_res.status_code == 204

        # Confirm deleted
        get_del_res = await client.get(f"/api/v1/repositories/{repo_id}")
        assert get_del_res.status_code == 404
