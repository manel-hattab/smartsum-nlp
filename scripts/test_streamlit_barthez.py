"""
Test Streamlit with BARThez - verify it doesn't crash
"""
import subprocess
import time
import sys

print("=" * 80)
print("Testing Streamlit with BARThez")
print("=" * 80)

print("\nStarting Streamlit app...")
print("This will start the server for 15 seconds to verify no immediate crash.")
print()

process = subprocess.Popen(
    ["python", "-m", "streamlit", "run", "app/smartsum_app.py", "--server.headless", "true"],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
)

try:
    print("Waiting 15 seconds...")
    time.sleep(15)
    
    if process.poll() is None:
        print("✓ Streamlit app is running")
        print("✓ No immediate crash detected")
        print()
        print("MANUAL TEST REQUIRED:")
        print("  1. Run: streamlit run app/smartsum_app.py")
        print("  2. Upload test_document.txt or data/Plycopie.pdf")
        print("  3. Select 'BARThez (Abstractif)' from dropdown")
        print("  4. Click 'Générer le résumé'")
        print("  5. Verify:")
        print("     - No 'Connection error'")
        print("     - Summary is generated")
        print("     - Summary is readable French")
        print()
        sys.exit(0)
    else:
        returncode = process.poll()
        stdout, stderr = process.communicate()
        print(f"✗ Streamlit crashed with exit code {returncode}")
        print("\nSTDOUT:")
        print(stdout)
        print("\nSTDERR:")
        print(stderr)
        sys.exit(1)
        
finally:
    if process.poll() is None:
        process.terminate()
        time.sleep(1)
        if process.poll() is None:
            process.kill()
