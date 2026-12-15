from huggingface_hub import HfApi

api = HfApi()
repo_id = "vivek-vibhuti/movielens-recsys-demo"
url = api.create_repo(repo_id, repo_type="space", space_sdk="static",
                      exist_ok=True, private=False)
print("repo:", url)
info = api.repo_info(repo_id, repo_type="space")
print("sdk:", info.sdk)
