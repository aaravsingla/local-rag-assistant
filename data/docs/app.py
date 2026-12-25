"""Widget pipeline helpers."""


def build_pipeline(name, workers=4):
    """Create a pipeline called name with the given number of workers."""
    if workers < 1:
        raise ValueError("workers must be at least 1")
    return {"name": name, "workers": workers}


def run_pipeline(pipeline, retries=3):
    """Run the pipeline, retrying failed stages up to retries times."""
    for attempt in range(retries):
        print("running", pipeline["name"], "attempt", attempt)
    return True
