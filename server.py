"""Windows and local launch compatibility."""
from pathlib import Path

from study_workbench.app import main


if __name__ == "__main__":
    main(default_workspace=Path(__file__).resolve().parent)
