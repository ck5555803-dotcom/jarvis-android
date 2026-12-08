"""
Jarvis Android AI Assistant - Main Entry Point
"""

import sys
import os
from jarvis_python.core.jarvis import jarvis
from jarvis_python.utils.logger import logger
from jarvis_python.utils.permissions import permission_handler


def main():
    """Main function"""
    print("=" * 60)
    print("JARVIS - Android AI Assistant")
    print("=" * 60)
    print()

    # Initialize Jarvis
    print("Initializing Jarvis...")
    if not jarvis.initialize():
        print("❌ Failed to initialize Jarvis")
        return 1

    print("✅ Jarvis initialized successfully")
    print()

    # Check permissions
    print("Checking permissions...")
    missing = permission_handler.get_missing_permissions_simple()

    if missing:
        print(f"⚠️  Missing permissions: {', '.join(missing)}")
        print("\nJarvis ko in permissions chahiye:")
        for perm in permission_handler.required_permissions:
            status = "✅" if permission_handler.check_permission(perm) else "❌"
            print(f"{status} {perm}")

        print("\nPermissions dena jaruri hai.")
        print("Jarvis ko 'Start' karne se pehle permissions request karein.")
    else:
        print("✅ All required permissions granted")

    print()

    # Main menu
    while True:
        print("=" * 60)
        print("JARVIS MENU")
        print("=" * 60)
        print("1. Start Jarvis")
        print("2. Stop Jarvis")
        print("3. Check Status")
        print("4. Health Report")
        print("5. Self Heal")
        print("6. Data Limit Status")
        print("7. Memory Status")
        print("8. Pending Features")
        print("9. Restart Jarvis")
        print("0. Exit")
        print("=" * 60)
        print()

        choice = input("Enter your choice: ").strip()

        print()

        if choice == "1":
            print("Starting Jarvis...")
            if jarvis.start():
                print("✅ Jarvis started successfully")
                print("\nJarvis is now running in background.")
                print("Use 'Jarvis Kholu' to open Jarvis.")
            else:
                print("❌ Failed to start Jarvis")
                print("\nPlease check permissions and try again.")

        elif choice == "2":
            print("Stopping Jarvis...")
            if jarvis.stop():
                print("✅ Jarvis stopped successfully")
            else:
                print("❌ Failed to stop Jarvis")

        elif choice == "3":
            status = jarvis.get_status()
            print("\nJARVIS STATUS")
            print("-" * 40)
            print(f"Running: {'✅ Yes' if status['running'] else '❌ No'}")
            print(f"Voice Mode: {'✅ ON' if status['voice_mode'] else '❌ OFF'}")
            print(f"Chat Mode: {'✅ ON' if status['chat_mode'] else '❌ OFF'}")
            print(f"Background: {'✅ Running' if status['background_running'] else '❌ Stopped'}")
            print(f"Overlay: {'✅ Enabled' if status['overlay_enabled'] else '❌ Disabled'}")
            print(f"Model Loaded: {'✅ Yes' if status['model_loaded'] else '❌ No'}")
            print(f"Version: {status['version']}")
            print(f"Name: {status['name']}")
            print("-" * 40)

        elif choice == "4":
            print("\nGenerating health report...")
            health = jarvis.get_health_report()
            print("\nHEALTH REPORT")
            print("-" * 40)
            print(f"Working Features: {health['working_count']}")
            print(f"Failed Features: {health['failed_count']}")
            print(f"Skipped Features: {health['skipped_count']}")
            print(f"Total Features: {health['total_features']}")
            print("-" * 40)

            if health['failed_count'] > 0:
                print("\nFailed Features:")
                for feat in health['categories']['failed'][:5]:
                    print(f"  - {feat['feature']} (Attempts: {feat['attempts']})")

            if health['skipped_count'] > 0:
                print("\nSkipped Features (3-fail rule):")
                for feat in health['categories']['skipped'][:5]:
                    print(f"  - {feat['feature']} ({feat['permanent_reason']})")

        elif choice == "5":
            print("\nRunning self-heal...")
            fix = jarvis.self_heal()
            print(f"\n{fix['summary']}")
            if fix['applied']:
                print("Applied fixes:")
                for f in fix['applied']:
                    print(f"  - {f['feature']}")

        elif choice == "6":
            print("\nData Limit Status:")
            print("-" * 40)
            limit_status = jarvis.get_data_limit_status()
            print(f"Used: {limit_status['used_mb']}MB")
            print(f"Limit: {limit_status['limit_mb']}MB")
            print(f"Remaining: {limit_status['remaining_mb']}MB")
            print(f"Percentage: {limit_status['percentage']}%")
            print(f"Status: {'⚠️  Warning (80% used)' if limit_status['percentage'] >= 80 else '✅ OK'}")
            print("-" * 40)

        elif choice == "7":
            print("\nMemory Status:")
            print("-" * 40)
            summary = jarvis.get_memory_status()
            print(f"Total Entries: {summary['total_entries']}")
            print(f"Mistakes: {summary['total_mistakes']}")
            print(f"Learnings: {summary['total_learnings']}")
            print("-" * 40)

        elif choice == "8":
            print("\nPending Features:")
            print("-" * 40)
            pending = jarvis.get_pending_features()
            if pending:
                for feat in pending:
                    print(f"  - {feat['feature']} (Attempts: {feat['attempts']}, Status: {feat['status']})")
            else:
                print("  No pending features")
            print("-" * 40)

        elif choice == "9":
            print("\nRestarting Jarvis...")
            jarvis.stop()
            jarvis.start()
            print("✅ Jarvis restarted successfully")

        elif choice == "0":
            print("\nStopping Jarvis...")
            jarvis.stop()
            print("✅ Jarvis stopped. Goodbye!")
            break

        else:
            print("❌ Invalid choice. Please try again.")

        print()
        input("Press Enter to continue...")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nInterrupted by user. Stopping Jarvis...")
        jarvis.stop()
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nJarvis crashed. Please restart the app.")
        sys.exit(1)