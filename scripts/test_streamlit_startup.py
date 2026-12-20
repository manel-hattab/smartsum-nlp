"""
Test that Streamlit app can start without immediate crashes
"""
import subprocess
import time
import sys

def test_streamlit_startup():
    """Test that the Streamlit app starts without crashing"""
    print("Testing Streamlit app startup...")
    print("=" * 60)
    
    # Start Streamlit process
    process = subprocess.Popen(
        ["streamlit", "run", "app/smartsum_app.py", "--server.headless", "true"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    try:
        # Wait for startup (10 seconds)
        print("Waiting for app to start (10 seconds)...")
        time.sleep(10)
        
        # Check if process is still running
        if process.poll() is None:
            print("✓ Streamlit app started successfully and is running")
            print("✓ No immediate crash detected")
            print("\nTo test the mT5 button manually:")
            print("1. Run: streamlit run app/smartsum_app.py")
            print("2. Upload a French text file or PDF")
            print("3. Select 'Résumé Abstractif (mT5)' in the dropdown")
            print("4. Click 'Générer le résumé'")
            print("5. Verify no 'Connection error' appears")
            return True
        else:
            returncode = process.poll()
            stdout, stderr = process.communicate()
            print(f"✗ Streamlit app crashed with exit code {returncode}")
            print("\nSTDOUT:")
            print(stdout)
            print("\nSTDERR:")
            print(stderr)
            return False
            
    finally:
        # Cleanup
        if process.poll() is None:
            process.terminate()
            time.sleep(1)
            if process.poll() is None:
                process.kill()

if __name__ == "__main__":
    success = test_streamlit_startup()
    sys.exit(0 if success else 1)
