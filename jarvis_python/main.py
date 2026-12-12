"""
Jarvis Android AI Assistant - Main Entry Point

Android (APK): Kivy app launch hoti hai.
Desktop test: default Kivy window; terminal menu ke liye `--cli` flag.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def cli_main():
    """Terminal menu (desktop testing / --cli)"""
    from core.jarvis import jarvis
    from utils.logger import logger
    from utils.permissions import permission_handler

    print("=" * 60)
    print("JARVIS - Android AI Assistant (CLI mode)")
    print("=" * 60)
    print()

    print("Initializing Jarvis...")
    if not jarvis.initialize():
        print("❌ Failed to initialize Jarvis")
        return 1

    print("✅ Jarvis initialized successfully")
    print()

    print("Checking permissions...")
    missing = permission_handler.get_missing_permissions_simple()

    if missing:
        print(f"⚠️  Missing permissions: {', '.join(missing)}")
        print("\nJarvis ko in permissions chahiye:")
        for perm in permission_handler.required_permissions:
            status = "✅" if permission_handler.check_permission(perm) else "❌"
            print(f"{status} {perm}")
        print("\nPermissions dena jaruri hai.")
    else:
        print("✅ All required permissions granted")

    print()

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
            else:
                print("❌ Failed to start Jarvis")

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


def main():
    """Entry point: Android/desktop par Kivy app, --cli par terminal menu"""
    if "--cli" in sys.argv:
        return cli_main()

    try:
        from ui.kivy_app import JarvisApp
        JarvisApp().run()
        return 0
    except Exception as e:
        print(f"Kivy UI start nahi hui: {e}")
        if sys.stdin.isatty():
            print("CLI mode me ja raha hoon...")
            return cli_main()
        raise


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nInterrupted by user. Stopping Jarvis...")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nJarvis crashed. Please restart the app.")
        sys.exit(1)
