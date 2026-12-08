"""This case reuses goal-report's fixture, so it uses goal-report's grader."""
import os
import runpy

runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "goal-report", "grade.py"),
               run_name="__main__")
