"""Test job: fails on purpose, to check that errors come back clearly."""
print("about to fail on purpose")
raise ValueError("intentional test error - this job is supposed to fail")
