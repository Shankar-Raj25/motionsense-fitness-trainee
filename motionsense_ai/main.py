"""Entry point for MotionSense AI desktop application."""

from motionsense.ui.app import MotionSenseApp


def main() -> None:
    app = MotionSenseApp()
    app.mainloop()


if __name__ == "__main__":
    main()
