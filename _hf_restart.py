from huggingface_hub import HfApi

api = HfApi()
repo_id = "vivek-vibhuti/movielens-recsys-demo"
info = api.repo_info(repo_id, repo_type="space")
for attr in ("subdomain", "sdk", "id", "private", "cardData"):
    print(attr, "=", getattr(info, attr, None))
print("restarting...")
api.restart_space(repo_id)
print("restart requested")
