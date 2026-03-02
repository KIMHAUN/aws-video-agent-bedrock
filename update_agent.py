#!/usr/bin/env python3
"""
Update existing video agent without changing ARN
"""

from bedrock_agentcore_starter_toolkit import Runtime
import time

def main():
    agentcore_runtime = Runtime()
    
    print("[UPDATE] Updating existing Video Agent...")
    
    # Configure with same settings
    agentcore_runtime.configure(
        entrypoint="video_agentcore.py",
        auto_create_execution_role=True,
        auto_create_ecr=True,
        requirements_file="requirements.txt",
        region="us-east-1",
        agent_name="ameowzon_pegasus_agent"  # 기존 이름 사용
    )
    
    # Launch will update existing agent
    print("[LAUNCH] Updating agent...")
    launch_result = agentcore_runtime.launch()
    
    print(f"[OK] Agent updated: {launch_result.agent_arn}")
    
    # Wait for ready
    print("[WAIT] Waiting for update...")
    status_response = agentcore_runtime.status()
    status = status_response.endpoint['status']
    
    while status not in ['READY', 'CREATE_FAILED', 'UPDATE_FAILED']:
        time.sleep(10)
        status_response = agentcore_runtime.status()
        status = status_response.endpoint['status']
        print(f"   Status: {status}")
    
    if status == 'READY':
        print("[OK] Update complete!")
        print(f"[INFO] Agent ARN (unchanged): {launch_result.agent_arn}")
    else:
        print(f"[ERROR] Update failed: {status}")

if __name__ == "__main__":
    main()
