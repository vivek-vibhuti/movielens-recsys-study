from huggingface_hub import HfApi

api = HfApi()
repo_id = "vivek-vibhuti/movielens-recsys-demo"
files = api.list_repo_files(repo_id, repo_type="space")
print(len(files), "files; root files:")
for f in files:
    if "/" not in f:
        print(" ", f)
print("data files:", sum(1 for f in files if f.startswith("data/")))
info = api.repo_info(repo_id, repo_type="space")
print("runtime:", info.runtime.raw)
