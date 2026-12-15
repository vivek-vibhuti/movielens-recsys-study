from huggingface_hub import HfApi

api = HfApi()
repo_id = "vivek-vibhuti/movielens-recsys-demo"
url = api.create_repo(repo_id, repo_type="space", space_sdk="docker",
                      exist_ok=True, private=False)
print("repo:", url)
api.upload_folder(folder_path="webapp_demo/hf_space", repo_id=repo_id,
                  repo_type="space")
print("uploaded")
info = api.repo_info(repo_id, repo_type="space")
print("runtime:", getattr(info, "runtime", None))
